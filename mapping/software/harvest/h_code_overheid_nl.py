"""code.overheid.nl (NL state Forgejo): /api/v1/repos/search (all public repos) + /api/v1/orgs.
Repositories owned by personal accounts are excluded (personal data). Mirrors flagged by Forgejo ('mirror')."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *

API = "https://code.overheid.nl/api/v1"
CID = "nl-code-overheid"

def main(refresh=False):
    cp = cache_path("code-overheid-nl.json")
    if refresh or not os.path.exists(cp):
        repos, page = [], 1
        while True:
            d = fetch_json("%s/repos/search?limit=50&page=%d" % (API, page), pace=5)
            repos += d["data"]
            if len(d["data"]) < 50: break
            page += 1
        orgs, page = [], 1
        while True:
            d = fetch_json("%s/orgs?limit=50&page=%d" % (API, page), pace=5)
            orgs += d
            if len(d) < 50: break
            page += 1
        save_json(cp, {"repos": repos, "orgs": [{"username": o.get("username"), "full_name": o.get("full_name")} for o in orgs]})
    d = load_json(cp)
    orgs = {o["username"]: o.get("full_name") or o["username"] for o in d["orgs"]}
    rows, personal = [], 0
    for r in d["repos"]:
        ow = r["owner"]["login"]
        if ow not in orgs: personal += 1; continue
        topics = r.get("topics") or []
        cats, doms = map_codes("pc", topics)
        ex = example_cats(r["name"]); cats = sorted(set(cats) | set(ex)); doms = sorted(set(doms) | {c.split(".")[0] for c in cats})
        rows.append(dict(
            catalogue_entry_id=str(r["id"]), catalogue_entry_url=r["html_url"], name_as_listed=r["name"],
            description_as_listed={"und": r["description"]} if r.get("description") else None,
            repo_url=r["html_url"], homepage=r.get("website") or None,
            publisher_as_listed={"name": orgs[ow], "id": ow},
            categories_as_listed=["topic:" + t for t in topics], taxonomy_categories=cats, taxonomy_domains=doms,
            metadata_format="own (Forgejo repository)",
            status_as_listed=("archived" if r.get("archived") else "active") + ("/mirror" if r.get("mirror") else "") + ("/fork" if r.get("fork") else "") + ("/empty" if r.get("empty") else ""),
            last_update_as_listed=r.get("updated_at"), country="NL",
            mirror_of=r.get("original_url") or None, forked_from=(r.get("parent") or {}).get("html_url"),
            raw_hash=sha({k: r.get(k) for k in ("id", "name", "description", "updated_at", "archived")}),
        ))
    print("personal excluded", personal)
    write_listings(CID, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv)
