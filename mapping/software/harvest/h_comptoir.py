"""Comptoir du Libre (ADULLACT): /api/v1/softwares.json (+ per-software detail for tags and 'works well with').
Categories: the Comptoir 'cartographie' (fetched 2026-12-12 into mapping/taxonomy/sources/) lists software by name
per category; matched here by exact name. User reviews and user/provider accounts are not copied."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *

BASE = "https://comptoir-du-libre.org"
CID = "fr-comptoir"

def main(refresh=False, details=False):
    p = cache_path("comptoir.json"); lp = cache_path("comptoir-licenses.json")
    if refresh or not os.path.exists(p): save_json(p, fetch_json(BASE + "/api/v1/softwares.json"))
    if refresh or not os.path.exists(lp): save_json(lp, fetch_json(BASE + "/api/v1/licenses.json"))
    L = load_json(p)["softwares"]
    lic = {l["id"]: l["name"] for l in load_json(lp)["licenses"]}
    ddir = cache_path("comptoir", "x")[:-2]
    if details:
        for s in L:
            dp = os.path.join(ddir, "%s.json" % s["id"])
            if os.path.exists(dp) and not refresh: continue
            st, b = fetch("%s/api/v1/softwares/%s.json" % (BASE, s["id"]), pace=5)
            if st == 200: open(dp, "wb").write(b)
            else: print("detail", s["id"], st, flush=True)
    carto = load_json(os.path.join(TAX, "sources", "comptoir-du-libre-cartographie-2026-12-12.json"))
    by_name = {}
    for k, v in carto["categories"].items():
        slug = v["group"] + "/" + v["label_slug"]
        for name, n in v["software"]:
            by_name.setdefault(norm_name(name), []).append(slug)
    rows = []
    for s in L:
        det = load_json(os.path.join(ddir, "%s.json" % s["id"]), {}) or {}
        det = det.get("software", {})
        slugs = sorted(set(by_name.get(norm_name(s["softwarename"]), [])))
        func, sect = split_sectors("cdl", slugs)
        cats, doms = map_codes("cdl", func)
        ex = example_cats(s["softwarename"]); cats = sorted(set(cats) | set(ex)); doms = sorted(set(doms) | {c.split(".")[0] for c in cats})
        cross = {}
        if s.get("sill"): cross["fr-sill"] = str(s["sill"])
        if s.get("framalibre"): cross["framalibre"] = s["framalibre"]
        if s.get("cnll"): cross["cnll"] = str(s["cnll"])
        repo = s.get("url_repository") or None
        rows.append(dict(
            catalogue_entry_id=str(s["id"]),
            catalogue_entry_url="%s/fr/softwares/%s" % (BASE, s["id"]),
            name_as_listed=s["softwarename"],
            description_as_listed={"und": (s.get("description") or "").strip()},
            repo_url=repo, homepage=s.get("url_website") or None,
            licence_as_listed=lic.get(s.get("licence_id"), s.get("licence_id")),
            categories_as_listed=slugs + ["tag:" + t["name"] for t in det.get("tags") or []],
            taxonomy_categories=cats, taxonomy_domains=doms,
            used_in_sectors=[s.split("/", 1)[1] for s in sect],
            metadata_format="own (Comptoir JSON)",
            metadata_file_url="%s/api/v1/softwares/%s.json" % (BASE, s["id"]),
            last_update_as_listed=s.get("modified"),
            cross_ids=cross, wikidata=s.get("wikidata") or None,
            country="FR",
            created=s.get("created"),
            works_well_with=[{"comptoir_id": str(w.get("recipient_id")), "name": (w.get("software") or {}).get("softwarename")} for w in det.get("workswellsoftwares") or []],
            alternative_to=[{"comptoir_id": str(w.get("recipient_id") or w.get("software_id")), "name": (w.get("software") or {}).get("softwarename")} for w in det.get("alternativeto") or []],
            n_reviews=len(s.get("reviews") or []),
            raw_hash=sha({k: v for k, v in s.items() if k != "reviews"}),
        ))
    write_listings(CID, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv, "--details" in sys.argv)
