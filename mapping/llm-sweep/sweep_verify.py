"""Parse sweep raw answers -> candidates; verify URLs (datacenter, then residential); summary."""
import json, glob, re, os, subprocess, time, urllib.parse, collections, unicodedata
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repository root
D = os.path.join(ROOT, "mapping", "data")
UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36'
TODAY = time.strftime("%Y-%m-%d")
known = json.load(open(os.path.join(ROOT, "mapping", "llm-sweep", "known_by_cc.json")))
def norm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s or '').encode('ascii', 'ignore').decode().lower())
def parse(raw):
    s = re.sub(r"```(?:json)?", "", raw)
    a, b = s.find("["), s.rfind("]")
    if a < 0: return []
    try: return json.loads(s[a:b+1])
    except Exception:
        out = []
        for m in re.finditer(r'\{[^{}]*\}', s[a:b+1]):
            try: out.append(json.loads(m.group(0)))
            except Exception: pass
        return out
def ukey(u):
    p = urllib.parse.urlparse(u.strip().lower()); h = p.netloc.removeprefix("www.")
    parts = [x for x in p.path.split("/") if x]
    if h in ("github.com", "gitlab.com", "gitlab.opencode.de", "codeberg.org", "code.europa.eu") and parts: return h + "/" + parts[0]
    return h
KNOWN_URLS = set()
def _walk(o):
    if isinstance(o, dict):
        for v in o.values(): _walk(v)
    elif isinstance(o, list):
        for v in o: _walk(v)
    elif isinstance(o, str) and o.startswith("http"): KNOWN_URLS.add(ukey(o))
for f in glob.glob(f"{D}/deep-*.json*") + glob.glob(f"{D}/entities-*.jsonl") + glob.glob(f"{D}/associations-*.jsonl") + [ROOT + "/catalogues/catalogues.json"]:
    txt = open(f).read()
    if f.endswith("l"):
        for l in txt.splitlines():
            if l.strip(): _walk(json.loads(l))
    else: _walk(json.loads(txt))
EMAIL = re.compile(r'[\w.+-]+@[\w-]+\.[\w.]+')
cands = {}
for f in sorted(glob.glob(f"{D}/llm-log/sweep-*.json")):
    r = json.load(open(f)); llm, cc = r["llm"], r["country"]
    kn = {norm(n) for v in known.get(cc, {}).values() for n in v}
    for it in parse(r["raw"]):
        if not isinstance(it, dict): continue
        url = (it.get("url") or "").strip().rstrip(".,)")
        name = EMAIL.sub("", str(it.get("name") or "")).strip()[:160]
        if not url.startswith("http"): continue
        key = (cc, url.lower().rstrip("/"))
        c = cands.setdefault(key, {"country": cc, "kind": it.get("kind"), "name": name, "url": url, "level": it.get("level"),
              "term_local": it.get("term_local"), "note": EMAIL.sub("", str(it.get("note") or ""))[:160], "proposed_by": [], "first_seen": r.get("date", TODAY),
              "known": norm(name) in kn or ukey(url) in KNOWN_URLS})
        if llm not in c["proposed_by"]: c["proposed_by"].append(llm)
cands = list(cands.values())
# verification
cache_f = "sweep_verify_cache.json"
cache = json.load(open(cache_f)) if os.path.exists(cache_f) else {}
last = collections.defaultdict(float); lock_hosts = {}
import threading; L = threading.Lock()
def fetch(u, casa):
    cmd = (['via-casa', 'curl'] if casa else ['curl']) + ['-sL', '-m', '25', '-A', UA, '-H', 'Accept-Language: en;q=0.8', '-o', '-', '-w', '\n__HTTP__%{http_code}', u]
    r = subprocess.run(cmd, capture_output=True)
    out = r.stdout.decode('utf-8', 'ignore'); m = re.search(r'__HTTP__(\d+)$', out)
    return (m.group(1) if m else '000'), out[:200000], r.returncode
def pace(host):
    while True:
        with L:
            w = 5 - (time.time() - last[host])
            if w <= 0: last[host] = time.time(); return
        time.sleep(w)
def forge(u):
    p = urllib.parse.urlparse(u); parts = [x for x in p.path.split('/') if x]
    if p.netloc in ('github.com', 'www.github.com') and parts:
        api = f"repos/{parts[0]}/{parts[1]}" if len(parts) > 1 else f"users/{parts[0]}"
        r = subprocess.run(['gh', 'api', api, '--jq', '.html_url + " " + ((.name // .login // "")|tostring) + " " + ((.blog // .description // "")|tostring)'], capture_output=True, text=True)
        return ('200' if r.returncode == 0 else '404'), r.stdout
    return None
def check(c):
    u = c["url"]
    if u in cache: return cache[u]
    res = {}
    f = forge(u)
    if f: res = {"http_dc": f[0], "http_res": None, "text": f[1][:500]}
    else:
        host = urllib.parse.urlparse(u).netloc
        pace(host); code, body, _ = fetch(u, False)
        res = {"http_dc": code, "http_res": None}
        if not code.startswith(('2', '3')):
            pace(host); code2, body2, rc = fetch(u, True)
            res["http_res"] = code2 if rc != 3 else "tunnel_down"
            if code2.startswith(('2', '3')): body = body2
        t = re.search(r'<title[^>]*>(.*?)</title>', body, re.S | re.I)
        res["title"] = (t.group(1).strip()[:200] if t else "")
        res["text"] = re.sub(r'<[^>]+>', ' ', body)[:20000]
    ok_dc = str(res["http_dc"]).startswith(('2', '3')); ok_res = str(res.get("http_res") or '').startswith(('2', '3'))
    res["access_scope"] = "ok" if ok_dc else ("datacenter_blocked" if ok_res else ("dead" if str(res["http_dc"]) in ("404", "410") or (str(res["http_dc"]) == "000" and str(res.get("http_res")) == "000") else "blocked_everywhere"))
    with L: cache[u] = res
    return res
with ThreadPoolExecutor(3) as ex:
    results = list(ex.map(check, cands))
json.dump(cache, open(cache_f, "w"))
STOP = {'the','of','and','de','la','le','des','du','der','die','und','di','del','for','city','public','open','source','software','national','agency'}
for c, r in zip(cands, results):
    hay = norm((r.get("title") or "") + " " + (r.get("text") or ""))
    words = [w for w in re.findall(r'\w{4,}', (c["name"] or "").lower()) if w not in STOP]
    host = urllib.parse.urlparse(c["url"]).netloc.lower()
    match = any(norm(w) in hay or norm(w)[:6] in norm(host) for w in words) if words else False
    c.update({"http_dc": r["http_dc"], "http_res": r.get("http_res"), "access_scope": r["access_scope"], "page_title": EMAIL.sub("[handle]", (r.get("title") or ""))[:160],
              "name_match": match, "verified": r["access_scope"] in ("ok", "datacenter_blocked") and match, "checked": TODAY})
with open(f"{D}/llm-sweep-candidates.jsonl", "w") as fo:
    for c in sorted(cands, key=lambda x: (x["country"], str(x["kind"]), x["name"])):
        fo.write(json.dumps(c, ensure_ascii=False) + "\n")
per = collections.defaultdict(lambda: collections.Counter())
for c in cands:
    for l in c["proposed_by"]:
        p = per[l]; p["proposed"] += 1; p["verified"] += c["verified"]; p["dead"] += c["access_scope"] == "dead"
        p["new_verified"] += c["verified"] and not c["known"]; p["known"] += c["known"]; p["unmatched_reachable"] += (c["access_scope"] in ("ok","datacenter_blocked")) and not c["name_match"]
        p["blocked"] += c["access_scope"] == "blocked_everywhere"
summ = {"date": TODAY, "candidates": len(cands), "verified": sum(c["verified"] for c in cands),
        "verified_new": sum(c["verified"] and not c["known"] for c in cands),
        "by_kind": collections.Counter(str(c["kind"]) for c in cands), "verified_by_kind": collections.Counter(str(c["kind"]) for c in cands if c["verified"]),
        "by_country": collections.Counter(c["country"] for c in cands), "verified_by_country": collections.Counter(c["country"] for c in cands if c["verified"]),
        "access_scope": collections.Counter(c["access_scope"] for c in cands),
        "multi_llm_agreement": sum(len(c["proposed_by"]) > 1 for c in cands),
        "per_llm": {l: dict(p, dead_rate=round(p["dead"] / p["proposed"], 3) if p["proposed"] else None) for l, p in per.items()},
        "files": sorted(os.path.basename(f) for f in glob.glob(f"{D}/llm-log/sweep-*.json"))}
json.dump(summ, open(f"{D}/llm-sweep-summary.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps({k: v for k, v in summ.items() if k != "files"}, indent=1))
