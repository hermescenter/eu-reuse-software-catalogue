#!/usr/bin/env python3
"""Second-model cross-check of the LLM classification (#25, track Q): a fixed random sample is classified again
by another model; agreement on kind and categories is written to llm-classification-crosscheck.json.
Run: CLASSIFY_MODEL=claude-opus-5-5 python3 mapping/taxonomy/crosscheck.py [--n 400]"""
import argparse, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import classify as C

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=400); a = ap.parse_args()
    first = {}
    for l in open(C.OUT, encoding="utf-8"):
        r = json.loads(l); first[r["sw_id"]] = r
    sw = {json.loads(l)["sw_id"]: json.loads(l) for l in open(os.path.join(C.SW, "software.jsonl"), encoding="utf-8")}
    ids = sorted(i for i in first if i in sw); random.Random(25).shuffle(ids); ids = ids[:a.n]
    cats, desc = C.taxonomy(), C.descriptions(); os.makedirs(C.CWD, exist_ok=True)
    rows = []
    for i in range(0, len(ids), 40):
        chunk = [sw[x] for x in ids[i:i + 40]]
        batch = [{"id": str(j), "name": s["canonical_name"], "repo": s.get("upstream_repo"), "homepage": s.get("homepage"),
                  "description": next((desc[x] for x in s.get("listing_ids", []) if x in desc), ""),
                  "publisher": next((m.get("name") for m in s.get("maintainers") or [] if m.get("name")), None)} for j, s in enumerate(chunk)]
        ans = {x["id"]: x for x in C.ask(cats, batch)}
        for j, s in enumerate(chunk):
            x = ans.get(str(j))
            if x: rows.append((first[s["sw_id"]], x["kind"], [c for c in x["categories"] if c in cats]))
        print(f"{i + len(chunk)}/{len(ids)}", flush=True)
    n = len(rows)
    kind = sum(f["kind"] == k for f, k, _ in rows)
    both_empty = sum(not f["categories"] and not c for f, _, c in rows)
    overlap = sum(bool(set(f["categories"]) & set(c)) for f, _, c in rows)
    exact = sum(set(f["categories"]) == set(c) for f, _, c in rows)
    first_only = sum(bool(f["categories"]) and not c for f, _, c in rows)
    second_only = sum(not f["categories"] and bool(c) for f, _, c in rows)
    domain = sum(bool({x.split(".")[0] for x in f["categories"]} & {x.split(".")[0] for x in c}) for f, _, c in rows)
    out = {"date": C.TODAY, "first_model": rows[0][0]["model"] if rows else None, "second_model": C.MODEL, "sample": n, "seed": 25,
           "kind_agree": kind, "categories_exact": exact, "categories_overlap": overlap, "domain_overlap": domain, "both_empty": both_empty,
           "first_only_has_categories": first_only, "second_only_has_categories": second_only,
           "agree_rate_exact_or_both_empty": round(exact / n, 3) if n else None,
           "agree_rate_overlap_or_both_empty": round((overlap + both_empty) / n, 3) if n else None}
    json.dump(out, open(os.path.join(C.HERE, "llm-classification-crosscheck.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main()
