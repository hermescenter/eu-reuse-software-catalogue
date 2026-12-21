#!/usr/bin/env python3
"""Second-model check of the cost-sharing reading (#30, track Q) on a fixed random sample.

Re-asks a different model the same question on the same cached material (mapping/cost-sharing/raw/), applies the same
quote checks, and measures agreement on: accepted or not, type (cost_sharing_body / in_house_it_company /
public_it_agency), subtype, shared by several bodies, and scope areas (Jaccard). Disagreements are recorded, not hidden.
Output: mapping/cost-sharing/crosscheck.json. Run: python3 mapping/cost-sharing/crosscheck.py [--n 40] [--seed 30]
Env: COSTSHARING_CHECK_MODEL (default claude-haiku-5-5).
"""
import argparse, hashlib, json, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bodies  # noqa: E402
from export import COST_SHARING, OUT_OF_SCOPE, TYPE  # noqa: E402

MODEL = os.environ.get("COSTSHARING_CHECK_MODEL", "claude-haiku-5-5")
CACHE = os.path.join(HERE, "crosscheck-answers.jsonl")   # second-model answers, so verdicts can be recomputed offline


def verdict(a, ck, mef):
    public = (a.get("is_public") and ck.get("is_public")) or mef \
            or (a.get("shared_by_several_public_bodies") and ck.get("shared_by_several_public_bodies"))   # jointly owned/governed by public bodies
    ok = bool(public and a.get("does_it_for_pa") and ck.get("does_it_for_pa") and a.get("subtype") not in OUT_OF_SCOPE)
    shared = bool(a.get("shared_by_several_public_bodies") and ck.get("shared_by_several_public_bodies"))
    scope = {s["area"] for s, k in zip(a.get("scope") or [], ck.get("scope") or []) if k}
    return {"accepted": ok, "type": TYPE(a.get("subtype"), shared) if ok else None, "subtype": a.get("subtype"), "shared": shared, "scope": scope}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=40); ap.add_argument("--seed", type=int, default=30)
    a = ap.parse_args()
    leads = {x["lead_id"]: x for x in bodies.load_leads()}
    rows = [r for r in bodies.load_done().values() if r["status"] == "reviewed" and r["lead_id"] in leads]
    rows.sort(key=lambda r: r["lead_id"])
    sample = random.Random(a.seed).sample(rows, min(a.n, len(rows)))
    res, cost = [], 0.0
    cache = {}
    if os.path.exists(CACHE):
        for l in open(CACHE, encoding="utf-8"):
            x = json.loads(l)
            if x["model"] == MODEL: cache[x["lead_id"]] = x["answer"]
    for r in sample:
        lead = leads[r["lead_id"]]
        raw = os.path.join(bodies.RAW, hashlib.sha1(r["lead_id"].encode()).hexdigest()[:16] + ".json")
        if not os.path.exists(raw): continue
        pages = json.load(open(raw, encoding="utf-8"))
        if r["lead_id"] in cache:
            ans = cache[r["lead_id"]]
        else:
            ans, c = bodies.claude(bodies.SYSTEM + "\n\n────────\n\n" + bodies.material(lead, pages), bodies.READ_SCHEMA, MODEL); cost += c
            with open(CACHE, "a", encoding="utf-8") as f: f.write(json.dumps({"lead_id": r["lead_id"], "model": MODEL, "answer": ans}, ensure_ascii=False) + "\n")
        ck2 = bodies.check(ans, pages)["checks"]
        mef = r["lead_id"].startswith("it-mef-")
        v1, v2 = verdict(r["answer"], r["checks"], mef), verdict(ans, ck2, mef)
        j = len(v1["scope"] & v2["scope"]) / len(v1["scope"] | v2["scope"]) if v1["scope"] | v2["scope"] else 1.0
        res.append({"lead_id": r["lead_id"], "name": lead["name"], "first": {**v1, "scope": sorted(v1["scope"])}, "second": {**v2, "scope": sorted(v2["scope"])}, "scope_jaccard": round(j, 2)})
        print(r["lead_id"], v1["accepted"], v2["accepted"], v1["subtype"], v2["subtype"], flush=True)
    n = len(res)
    agree = lambda k: round(100 * sum(1 for x in res if x["first"][k] == x["second"][k]) / n, 1) if n else None
    both = [x for x in res if x["first"]["accepted"] and x["second"]["accepted"]]
    out = {"issue": 30, "first_model": rows[0]["model"] if rows else None, "second_model": MODEL, "seed": a.seed, "n": n,
           "agree_pct": {"accepted": agree("accepted"), "type": agree("type"), "subtype": agree("subtype"), "shared": agree("shared")},
           "type_agree_when_both_accept_pct": round(100 * sum(1 for x in both if x["first"]["type"] == x["second"]["type"]) / len(both), 1) if both else None,
           "scope_mean_jaccard": round(sum(x["scope_jaccard"] for x in res) / n, 2) if n else None,
           "disagreements": [x for x in res if x["first"]["accepted"] != x["second"]["accepted"] or x["first"]["type"] != x["second"]["type"]],
           "cost_usd": round(cost, 2)}
    json.dump(out, open(os.path.join(HERE, "crosscheck.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in out.items() if k != "disagreements"}, indent=1))


if __name__ == "__main__":
    main()
