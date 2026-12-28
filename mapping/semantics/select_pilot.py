#!/usr/bin/env python3
"""Pilot sample for the functional profiles (#34, phase 1). Deterministic, no network, no LLM.

Tier 1 = status active or maintained-by-community, with an upstream repository URL, and either
(a) a listing whose metadata is a publiccode.yml, or (b) a listing in a curated catalogue.
Sample = 480 records, at most 40 per source (source = catalogue of the primary listing),
taken round-robin over sources and, inside a source, round-robin over countries; the order
inside each (source, country) cell is sha256(sw_id), so the choice does not depend on file order.

Writes mapping/semantics/pilot-sample.jsonl (the sample, in the repository) and, with --worklists DIR,
the work-list files profiles-000.json ... (12 records each) for the profiling agents.
"""
import argparse, collections, glob, hashlib, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
SW = os.path.join(HERE, "..", "software")
# Catalogues that choose or describe software for their readers (mapping/software/README.md, origin.py).
CURATED = {"fr-sill", "fr-comptoir", "nl-opencatalogi", "it-developers-italia", "it-italia-software",
           "eu-oss-catalogue", "se-offentligkod", "dk-os2", "dpga", "ch-oss-catalog"}
ACTIVE = {"active", "maintained-by-community"}
N, PER_SOURCE, PER_FILE = 480, 40, 12

def h(s): return hashlib.sha256(s.encode()).hexdigest()

def load_listings():
    L = {}
    for f in sorted(glob.glob(os.path.join(SW, "listings-*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            r = json.loads(line); L[r["listing_id"]] = r
    return L

def has_publiccode(ls):
    return any("publiccode" in (x.get("metadata_format") or "") or "publiccode" in (x.get("metadata_file_url") or "")
               for x in ls)

def tier1(L):
    out = []
    for line in open(os.path.join(SW, "software.jsonl"), encoding="utf-8"):
        s = json.loads(line)
        if s["status"] not in ACTIVE or not s.get("upstream_repo"): continue
        ls = [L[i] for i in s["listing_ids"] if i in L]
        pc, cur = has_publiccode(ls), sorted(set(s["catalogues"]) & CURATED)
        if not (pc or cur): continue
        out.append((s, ls, pc, cur))
    return out

def select(pool):
    cells = collections.defaultdict(lambda: collections.defaultdict(list))
    for item in pool:
        s = item[0]
        src = s["primary_listing_id"].split(":")[0]
        country = (s["countries"] or ["--"])[0]
        cells[src][country].append(item)
    queues = {}
    for src, by_c in cells.items():
        for c in by_c: by_c[c].sort(key=lambda it: h(it[0]["sw_id"]))
        q, cs = [], sorted(by_c)
        while len(q) < PER_SOURCE and any(by_c[c] for c in cs):
            for c in cs:
                if by_c[c] and len(q) < PER_SOURCE: q.append(by_c[c].pop(0))
        queues[src] = q
    picked, srcs = [], sorted(queues)
    while len(picked) < N and any(queues[s] for s in srcs):
        for s in srcs:
            if queues[s] and len(picked) < N: picked.append(queues[s].pop(0))
    return picked

def work_record(s, ls, pc, cur):
    descs, seen = [], set()
    for x in ls:
        for lang, text in (x.get("description_as_listed") or {}).items():
            text = (text or "").strip()
            if not text or (lang, text) in seen: continue
            seen.add((lang, text))
            descs.append({"lang": lang, "text": text[:3000], "catalogue_id": x["catalogue_id"],
                          "url": x.get("catalogue_entry_url")})
    pc_urls = sorted({x["metadata_file_url"] for x in ls if "publiccode" in (x.get("metadata_file_url") or "")})
    return {"sw_id": s["sw_id"], "name": s["canonical_name"], "repo_url": s["upstream_repo"],
            "homepage": s.get("homepage"), "descriptions": descs[:8], "licence": s.get("licence_spdx") or [],
            "source": s["primary_listing_id"].split(":")[0], "catalogues": s["catalogues"],
            "listing_ids": s["listing_ids"][:12], "countries": s["countries"], "has_publiccode": pc,
            "publiccode_urls": pc_urls, "curated_in": cur, "taxonomy_categories": s.get("taxonomy_categories") or []}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--worklists"); a = ap.parse_args()
    L = load_listings(); pool = tier1(L); picked = select(pool)
    with open(os.path.join(HERE, "pilot-sample.jsonl"), "w", encoding="utf-8") as f:
        for i, (s, ls, pc, cur) in enumerate(picked):
            f.write(json.dumps({"sw_id": s["sw_id"], "batch": i // PER_FILE, "source": s["primary_listing_id"].split(":")[0],
                                "countries": s["countries"], "has_publiccode": pc, "curated_in": cur},
                               ensure_ascii=False) + "\n")
    n_files = 0
    if a.worklists:
        os.makedirs(a.worklists, exist_ok=True)
        for b in range(0, len(picked), PER_FILE):
            recs = [work_record(*it) for it in picked[b:b + PER_FILE]]
            json.dump(recs, open(os.path.join(a.worklists, "profiles-%03d.json" % (b // PER_FILE)), "w", encoding="utf-8"),
                      ensure_ascii=False, indent=1)
            n_files += 1
    by_src = collections.Counter(it[0]["primary_listing_id"].split(":")[0] for it in picked)
    by_c = collections.Counter((it[0]["countries"] or ["--"])[0] for it in picked)
    print(json.dumps({"tier1_pool": len(pool), "selected": len(picked), "worklist_files": n_files,
                      "by_source": dict(by_src.most_common()), "by_first_country": dict(by_c.most_common()),
                      "with_publiccode": sum(1 for it in picked if it[2]),
                      "with_description": sum(1 for it in picked if any(x.get("description_as_listed") for x in it[1]))}, indent=1))

if __name__ == "__main__":
    main()
