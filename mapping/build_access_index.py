"""Index every resource the mapping could NOT read, so a later pass (human or another tool) can retry it.
Scans mapping/data/*.json[l] and catalogues/*.json for evidence/URLs flagged as blocked, failed, client-side only
or unverified, merges the access checks in mapping/data/access-checks/*.json, and writes
mapping/data/access-failures.jsonl (one row per URL) + mapping/ACCESS-FAILURES.md (summary).
Re-run after every pass: python3 mapping/build_access_index.py"""
import collections, glob, json, re, urllib.parse
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
D = ROOT / "mapping" / "data"
FAIL = re.compile(r"\b(403|429|451|503|000)\b|block|refus|did not resolve|forbidden|anti-?bot|cloudflare|captcha|no response|failed to connect|ERR_|time[d ]?out|unreachable|client-side|rendered in (a )?browser|javascript|login|not retrievable|could not (open|check|verify|fetch)|not verified|n/v|WAF", re.I)
URL = re.compile(r"https?://[^\s\"'<>()\],;]+")

def load(f):
    t = Path(f).read_text("utf-8")
    if f.endswith(".jsonl"):
        return [json.loads(l) for l in t.splitlines() if l.strip()]
    d = json.loads(t)
    return d.get("catalogues", d.get("entities", [])) if isinstance(d, dict) else d

rows = {}
def add(url, src, rid, name, country, reason, want):
    url = url.rstrip(".")
    r = rows.setdefault(url, {"url": url, "host": urllib.parse.urlparse(url).netloc, "country": country, "records": [], "reasons": [], "wanted": [], "checks": []})
    if (src, rid) not in [tuple(x[:2]) for x in r["records"]]:
        r["records"].append([src, rid, name])
    if reason and reason not in r["reasons"]:
        r["reasons"].append(reason[:300])
    if want and want not in r["wanted"]:
        r["wanted"].append(want)

files = sorted(glob.glob(str(D / "*.json*"))) + [str(ROOT / "catalogues" / "catalogues.json")]
for f in files:
    if "access-failures" in f or "summary" in f or "candidates" in f:
        continue
    try:
        recs = load(f)
    except Exception:
        continue
    src = Path(f).name
    for r in recs if isinstance(recs, list) else []:
        if not isinstance(r, dict):
            continue
        rid, name, cc = r.get("id"), r.get("name"), r.get("country")
        for ev in r.get("evidence") or []:
            if not isinstance(ev, dict) or not ev.get("url"):
                continue
            h, note = str(ev.get("http", "")), " ".join(str(ev.get(k, "")) for k in ("note", "type", "confidence"))
            if h in ("0", "000", "403", "429", "451", "503") or ev.get("exists") is False and h not in ("404",) or FAIL.search(note):
                add(ev["url"], src, rid, name, cc, f"evidence http={h} {note}".strip(), "confirm evidence for this record")
        txt = " ".join(str(r.get(k, "")) for k in ("notes", "count_basis", "status"))
        if FAIL.search(txt):
            urls = URL.findall(txt) or [u for u in [r.get("url"), r.get("website")] if u]
            for u in urls:
                add(u, src, rid, name, cc, txt.strip()[:300], "count/verify catalogue" if src.startswith(("catalogues", "deep-catalogues")) else "verify facts in notes")
        if r.get("count") == "n/v" and r.get("url"):
            add(r["url"], src, rid, name, cc, "entry count not verified (n/v)", "count entries")

for f in glob.glob(str(ROOT / "mapping" / "*" / "unreadable.json")):
    for u in json.loads(Path(f).read_text("utf-8")):
        add(u["url"], Path(f).parent.name + "/unreadable.json", None, None, u.get("country"), u.get("reason", ""), u.get("wanted", "read source"))

cand = D / "llm-sweep-candidates.jsonl"
if cand.exists():
    for l in cand.read_text("utf-8").splitlines():
        c = json.loads(l) if l.strip() else None
        if c and c.get("url") and c.get("access_scope") in ("blocked_everywhere", "datacenter_blocked"):
            add(c["url"], "llm-sweep-candidates.jsonl", None, c.get("name"), c.get("country"), f"LLM-proposed ({', '.join(c.get('proposed_by', []))}); dc={c.get('http_dc')} res={c.get('http_res')}", "verify LLM-proposed " + str(c.get("kind")))
            rows[c["url"].rstrip(".")]["checks"].append({"method": "sweep_verify", "access_scope": c["access_scope"], "http_dc": c.get("http_dc"), "http_res": c.get("http_res"), "checked": c.get("checked")})

for f in sorted(glob.glob(str(D / "access-checks" / "*.json"))):
    for c in json.loads(Path(f).read_text("utf-8")):
        u = c["url"].rstrip(".")
        r = rows.setdefault(u, {"url": u, "host": urllib.parse.urlparse(u).netloc, "country": None, "records": [], "reasons": [], "wanted": ["retry access"], "checks": []})
        r["checks"].append({k: v for k, v in c.items() if k != "url"} | {"file": Path(f).name})

for r in rows.values():
    last = r["checks"][-1] if r["checks"] else None
    r["access_scope"] = last["access_scope"] if last else "not_rechecked"
    lim = [c for c in r["checks"] if c.get("limit")]
    r["limit"] = lim[-1]["limit"] if lim else None
    r["limit_history"] = [f"{c.get('checked')}:{c['limit']}" for c in lim]
    r["status"] = "resolved" if r["access_scope"] in ("ok", "datacenter_blocked") else "dead-check-successor" if r["access_scope"] == "dead" else "open"

out = sorted(rows.values(), key=lambda r: (r["status"] != "open", str(r["country"]), r["host"]))
(D / "access-failures.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out), "utf-8")
by = collections.Counter((r["status"], r["access_scope"]) for r in out)
cc = collections.Counter(str(r["country"]) for r in out if r["status"] == "open")
md = ["# Resources the mapping could not read (retry list)", "",
      "Generated by `mapping/build_access_index.py`; data: `mapping/data/access-failures.jsonl` (one row per URL: records that depend on it, why it failed, what we wanted from it, every access check).",
      "Access scopes: `ok` (readable now), `datacenter_blocked` (readable from a residential IP only; this is itself a finding), `blocked_everywhere`, `not_rechecked`.", "",
      f"Total URLs: {len(out)}. Open: {sum(1 for r in out if r['status']=='open')}.", "", "| status | access scope | URLs |", "|---|---|---|"]
md += [f"| {s} | {a} | {n} |" for (s, a), n in sorted(by.items())]
lims = collections.Counter(r["limit"] or "not-probed" for r in out if r["status"] != "resolved")
md += ["", "What limits access (latest multi-route probe; routes: plain HTTP datacenter/residential, headless Chrome datacenter/residential, real Chrome, Internet Archive):", "", "| limit | URLs |", "|---|---|"] + [f"| {k} | {v} |" for k, v in lims.most_common()]
md += ["", "Open by country: " + ", ".join(f"{k} {v}" for k, v in sorted(cc.items())), "", "## Open items", "", "| Country | Host | URL | Limit | Wanted | Records |", "|---|---|---|---|---|---|"]
md += [f"| {r['country']} | {r['host']} | {r['url']} | {r['limit'] or 'not-probed'} | {'; '.join(r['wanted'])} | {len(r['records'])} |" for r in out if r["status"] == "open"]
(ROOT / "mapping" / "ACCESS-FAILURES.md").write_text("\n".join(md) + "\n", "utf-8")
print(len(out), dict(by))
