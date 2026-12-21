#!/usr/bin/env python3
"""Export the automated URL review (#21) into the software database. Offline, seconds.

Reads mapping/data/url-review.jsonl (written by review.py) and writes:
  mapping/data/url-review-software.jsonl    every software item that passed the code checks, with reusers and evidence
  mapping/data/url-review-catalogues.jsonl  URLs that are catalogues/forge organisations (harvest candidates, tracks C/S)
  mapping/data/url-review-summary.json      counts
  mapping/software/listings-url-review-<date>.jsonl   listings in the SOFTWARE-IDENTITY format for build_software.py
Rules: only items whose evidence quote was found in the fetched text and whose repository URL is in the
material (or confirmed by the forge API); open source shown by the material; published by, or reused by,
a public body. Items published by private companies are counted, never exported (ground rule 4).
"""
import collections, glob, hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "mapping", "software", "harvest"))
from common import norm_repo, looks_like_repo  # noqa: E402

D = os.path.join(ROOT, "mapping", "data")
SW = os.path.join(ROOT, "mapping", "software")
PUBLIC = {"public_body", "inhouse_company", "eu_institution", "association_of_public_bodies"}


def main():
    rows = {}
    for l in open(os.path.join(D, "url-review.jsonl"), encoding="utf-8"):
        if l.strip():
            r = json.loads(l); rows[r["url"]] = r          # last review of a URL wins
    rows = list(rows.values())
    software, catalogues, listings = [], [], []
    st = collections.Counter(); by_cc = collections.Counter(); by_type = collections.Counter()
    for r in rows:
        st["urls"] += 1; st[r["status"]] += 1
        if r["status"] != "reviewed": continue
        by_type[r["page_type"]] += 1
        st["leads_to_open_source_" + r["leads_to_open_source"]] += 1
        op = r.get("operator") or {}
        c = r.get("catalogue") or {}
        if c.get("is_catalogue") and (c.get("approx_items") or 0) >= 5 and r["leads_to_open_source"] == "yes" and op.get("type") != "private_company":
            catalogues.append({"url": r["url"], "country": r["country"], "operator": op.get("name"), "operator_type": op.get("type"),
                               "page_type": r["page_type"], "approx_items": c.get("approx_items"), "listing_url": c.get("listing_url"),
                               "machine_readable": c.get("machine_readable"), "summary": r["summary"], "reviewed": r["reviewed"]})
        for s in r.get("software", []):
            st["software_items"] += 1
            if not s.get("supported"): st["software_unsupported"] += 1; continue
            if r["leads_to_open_source"] == "no": st["software_on_page_judged_off_topic"] += 1; continue
            if s.get("is_open_source") != "yes": st["software_not_shown_open_source"] += 1; continue
            reusers = [{k: u[k] for k in ("organisation", "country", "role", "evidence_quote", "evidence_url")} for u in s.get("reusers", []) if u.get("evidence_ok")]
            public = s.get("publisher_type") in PUBLIC or (s.get("publisher_type") == "unknown" and op.get("type") in PUBLIC) or bool(reusers)
            if s.get("publisher_type") == "private_company": st["software_private_publisher_not_exported"] += 1; continue
            if not public: st["software_no_public_link"] += 1; continue
            repo = s.get("repo_url") or ""
            if repo and not looks_like_repo(repo): repo = ""
            item = {"name": s["name"], "what_it_does": s["what_it_does"], "repo_url": repo or None, "repo_key": norm_repo(repo) if repo else None,
                    "homepage_url": s.get("homepage_url") or None, "licence": s.get("licence") or None,
                    "publisher": s.get("publisher") or None, "publisher_type": s.get("publisher_type"),
                    "reusers": reusers, "open_source_evidence": s.get("open_source_evidence") or None,
                    "evidence_quote": s["evidence_quote"], "evidence_url": s.get("evidence_url") or r["url"],
                    "source_url": r["url"], "country": r["country"], "page_type": r["page_type"],
                    "checks": s.get("checks", []), "model": r["model"], "reviewed": r["reviewed"]}
            software.append(item); st["software_exported"] += 1; st["software_with_reusers"] += bool(reusers)
            st["reuse_links"] += len(reusers); by_cc[r["country"]] += 1
            eid = hashlib.sha1((r["url"] + "|" + s["name"]).encode()).hexdigest()[:12]
            listings.append({"listing_id": "url-review:" + eid, "catalogue_id": "url-review", "catalogue_entry_id": eid,
                             "catalogue_entry_url": item["evidence_url"], "name_as_listed": s["name"],
                             "description_as_listed": {"en": s["what_it_does"]}, "repo_url": item["repo_url"], "repo_key": item["repo_key"],
                             "publisher_as_listed": {"name": item["publisher"]} if item["publisher"] else None,
                             "licence_as_listed": item["licence"], "country": r["country"], "retrieved": r["reviewed"],
                             "metadata_format": "own (automated page reading, url-review)",
                             "raw_hash": hashlib.sha1(json.dumps(s, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16],
                             "extra": {"source_url": r["url"], "homepage": item["homepage_url"], "reusers": reusers,
                                       "open_source_evidence": item["open_source_evidence"], "model": r["model"]}})
    software.sort(key=lambda x: (x["country"], x["name"].lower()))
    def dump(path, items):
        with open(path, "w", encoding="utf-8") as f:
            for i in items: f.write(json.dumps(i, ensure_ascii=False) + "\n")
    dump(os.path.join(D, "url-review-software.jsonl"), software)
    dump(os.path.join(D, "url-review-catalogues.jsonl"), sorted(catalogues, key=lambda x: (x["country"], x["url"])))
    date = max((r["reviewed"] for r in rows), default="")
    for old in glob.glob(os.path.join(SW, "listings-url-review-2*.jsonl")): os.remove(old)
    if listings: dump(os.path.join(SW, f"listings-url-review-{date}.jsonl"), sorted(listings, key=lambda x: x["listing_id"]))
    summ = {"date": date, **dict(st), "distinct_repos": len({s["repo_key"] for s in software if s["repo_key"]}),
            "catalogue_candidates": len(catalogues), "software_by_country": dict(by_cc.most_common()), "page_types": dict(by_type.most_common()),
            "cost_usd": round(sum(r.get("cost_usd") or 0 for r in rows), 2)}
    json.dump(summ, open(os.path.join(D, "url-review-summary.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in summ.items() if k not in ("software_by_country",)}, indent=1))


if __name__ == "__main__":
    main()
