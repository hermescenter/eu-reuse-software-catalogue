"""Build entities-C.jsonl from raw LLM answers + URL verification.
Usage: python3 C-build.py <dir-with-raw-answers: <llm>/<CC>.txt ...>
Verification: GitHub/GitLab/Codeberg owners via API; other URLs by HTTP GET. Confidence: medium = URL opens and the owner name/description matches the entity; low = otherwise/unreachable. High is reserved for human check (official site links to the forge)."""
import json, re, subprocess, sys, os, datetime, unicodedata, concurrent.futures as cf, urllib.request, urllib.error
sys.path.insert(0, os.path.dirname(__file__))
from seedC import S
RAW = sys.argv[1]; TODAY = datetime.date.today().isoformat()
def norm(s): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode())
def http(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0 (research link check)"}), timeout=15)
        return r.status
    except urllib.error.HTTPError as e: return e.code
    except Exception: return 0
cache = {}
def verify(u, ent):
    if u in cache: return cache[u]
    m = re.match(r"https?://github\.com/([^/]+)(/([^/#?]+))?/?$", u)
    res = {"url": u, "ok": False, "match": False}
    if m:
        owner = m.group(1)
        p = subprocess.run(["gh", "api", f"users/{owner}"], capture_output=True, text=True)
        if p.returncode == 0:
            d = json.loads(p.stdout); res["ok"] = True
            blob = norm(" ".join(str(d.get(k) or "") for k in ("login", "name", "description", "blog", "bio")))
            toks = [norm(t) for t in re.split(r"[ ,()/;-]+", ent) if len(t) > 3]
            res["match"] = any(t and t in blob for t in toks); res["repos"] = d.get("public_repos")
            if m.group(3):
                q = subprocess.run(["gh", "api", f"repos/{owner}/{m.group(3)}"], capture_output=True, text=True)
                res["ok"] = q.returncode == 0
    else:
        s = http(u); res["ok"] = 200 <= s < 400; res["status"] = s
        toks = [norm(t) for t in re.split(r"[ ,()/;-]+", ent) if len(t) > 3]
        res["match"] = any(t and t in norm(u) for t in toks)
    cache[u] = res; return res
recs, stats = {}, {}
for llm in sorted(os.listdir(RAW)):
    d = os.path.join(RAW, llm)
    if not os.path.isdir(d): continue
    for f in sorted(os.listdir(d)):
        if not f.endswith(".txt"): continue
        cc = f[:-4]; t = re.sub(r"^```(?:json)?|```$", "", open(os.path.join(d, f)).read().strip(), flags=re.M)
        try: arr = json.loads(t[t.find("["):t.rfind("]") + 1])
        except Exception: stats.setdefault(llm, {})["parse_fail_" + cc] = 1; continue
        for o in arr:
            recs.setdefault((cc, o.get("entity", "")), []).append((llm, o))
jobs = {(cc, ent, llm, u): None for (cc, ent), lst in recs.items() for llm, o in lst
        for u in list(o.get("oss_urls") or []) + [x for h in o.get("inhouse") or [] for x in [h.get("url")] + list(h.get("oss_urls") or []) if x]}
with cf.ThreadPoolExecutor(8) as ex:
    futs = {k: ex.submit(verify, k[3], k[1]) for k in jobs}
    for k, f in futs.items(): jobs[k] = f.result()
out = []
def level(cc, ent):
    v = S[cc]
    return "national" if ent == v["nat"] else "region" if any(norm(r) in norm(ent) for r in v["regions"].split(",") if r) else "city"
for (cc, ent), lst in sorted(recs.items()):
    ev, runs, inh, urls = [], [], {}, set()
    for llm, o in lst:
        ok = bad = 0
        for u in o.get("oss_urls") or []:
            r = jobs[(cc, ent, llm, u)]; ok += r["ok"]; bad += not r["ok"]
            if r["ok"] and u not in urls:
                urls.add(u); ev.append({"url": u, "type": "forge-or-page", "date": TODAY, "confidence": "medium" if r["match"] else "low", "found_by": llm})
        for h in o.get("inhouse") or []:
            e = inh.setdefault(h.get("name", ""), {"name": h.get("name"), "legal_form": h.get("legal_form"), "term_local": S[cc]["term"], "url": h.get("url"), "oss_urls": [], "found_by": []})
            e["found_by"].append(llm)
            for u in h.get("oss_urls") or []:
                r = jobs[(cc, ent, llm, u)]; ok += r["ok"]; bad += not r["ok"]
                if r["ok"] and u not in e["oss_urls"]: e["oss_urls"].append(u)
            if h.get("url"):
                r = jobs[(cc, ent, llm, h["url"])]; ok += r["ok"]; bad += not r["ok"]
        runs.append({"model": llm, "date": TODAY, "urls_ok": ok, "urls_dead": bad, "agreed": None})
    med = any(e["confidence"] == "medium" for e in ev)
    out.append({"id": f"{cc}-{norm(ent)[:30]}", "country": cc, "level": level(cc, ent), "name": ent, "oss_status": "publishes" if med else ("unknown" if not ev else "unverified-claim"),
                "forge_urls": sorted(urls), "inhouse_operator": list(inh.values()), "evidence": ev, "llm_runs": runs,
                "notes": "URL existence verified by tool; ownership/licence not checked; none-found/unknown = research gap"})
with open(os.path.join(os.path.dirname(__file__), "entities-C.jsonl"), "w") as f:
    for r in out: f.write(json.dumps(r, ensure_ascii=False) + "\n")
agg = {}
for r in out:
    for run in r["llm_runs"]:
        a = agg.setdefault(run["model"], {"urls_ok": 0, "urls_dead": 0}); a["urls_ok"] += run["urls_ok"]; a["urls_dead"] += run["urls_dead"]
for m, a in agg.items(): a["dead_rate"] = round(a["urls_dead"] / max(1, a["urls_ok"] + a["urls_dead"]), 3)
json.dump({"date": TODAY, "per_model": agg, "parse": stats}, open(os.path.join(os.path.dirname(__file__), "llm-log", "C-summary.json"), "w"), indent=1)
print(len(out), "entities", agg)
