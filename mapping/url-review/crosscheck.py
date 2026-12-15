#!/usr/bin/env python3
"""Second-model cross-check of the automated URL review (#21, track Q). A fixed random sample of reviewed URLs
(seed 21) is read again by another model from the SAME cached material (no new requests to the sites);
both answers pass the same code checks; we compare the supported open-source software found (by repository
key, else by normalised name) and the reuse links. Result: mapping/data/url-review-crosscheck.json.
Run: URLREVIEW_MODEL=claude-opus-5-5 python3 mapping/url-review/crosscheck.py [--n 60]"""
import argparse, hashlib, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import review as R

def keyset(sws):
    out = set()
    for s in sws:
        if not s.get("supported") or s.get("is_open_source") != "yes": continue
        k = R.common.norm_repo(s["repo_url"]) if s.get("repo_url") else None
        out.add(k or re.sub(r"[^a-z0-9]", "", s["name"].lower()))
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=60); a = ap.parse_args()
    rows = {}
    for l in open(R.OUT, encoding="utf-8"):
        r = json.loads(l); rows[r["url"]] = r
    cand = sorted(u for u, r in rows.items() if r["status"] == "reviewed")
    random.Random(21).shuffle(cand)
    cands = {json.loads(l)["url"]: json.loads(l) for l in open(R.CAND, encoding="utf-8")}
    res, cost = [], 0.0
    for u in cand:
        if len(res) >= a.n: break
        p = os.path.join(R.RAW, hashlib.sha1(u.encode()).hexdigest()[:16] + ".json")
        if not os.path.exists(p) or u not in cands: continue
        g = json.load(open(p, encoding="utf-8"))
        ans, c = R.ask(R.SYSTEM + "\n\n────────\n\n" + R.material(cands[u], g)); cost += c or 0
        second = R.check(ans, g); first = rows[u]
        A, B = keyset(first.get("software", [])), keyset(second.get("software", []))
        ra = sum(len([x for x in s.get("reusers", []) if x.get("evidence_ok")]) for s in first.get("software", []) if s.get("supported"))
        rb = sum(len([x for x in s.get("reusers", []) if x.get("evidence_ok")]) for s in second.get("software", []) if s.get("supported"))
        res.append({"url": u, "leads_first": first["leads_to_open_source"], "leads_second": second["leads_to_open_source"],
                    "first": len(A), "second": len(B), "both": len(A & B), "reusers_first": ra, "reusers_second": rb})
        print(len(res), u, len(A), len(B), len(A & B), flush=True)
    n = len(res); A = sum(r["first"] for r in res); B = sum(r["second"] for r in res); both = sum(r["both"] for r in res)
    out = {"date": R.TODAY, "first_model": "claude-sonnet-5-5", "second_model": R.MODEL, "sample_urls": n, "seed": 21,
           "leads_verdict_agree": sum(r["leads_first"] == r["leads_second"] for r in res),
           "software_first": A, "software_second": B, "software_both": both,
           "share_of_first_confirmed_by_second": round(both / A, 3) if A else None,
           "share_of_second_found_by_first": round(both / B, 3) if B else None,
           "reuse_links_first": sum(r["reusers_first"] for r in res), "reuse_links_second": sum(r["reusers_second"] for r in res),
           "cost_usd": round(cost, 2), "per_url": res}
    json.dump(out, open(os.path.join(R.ROOT, "mapping", "data", "url-review-crosscheck.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in out.items() if k != "per_url"}, indent=1))

if __name__ == "__main__":
    main()
