"""offentligkod.se (SE, NOSAD network): https://offentligkod.se/api/ ('katalog' array)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *

URL = "https://offentligkod.se/api/"
CID = "se-offentligkod"

def main(refresh=False):
    p = cache_path("offentligkod.json")
    if refresh or not os.path.exists(p): save_json(p, fetch_json(URL))
    rows = []
    for e in load_json(p)["katalog"]:
        kws = [w.strip() for w in (e.get("keyword") or "").split(",") if w.strip()]
        cats, doms = map_codes("offkod", kws)
        ex = example_cats(e["name"]); cats = sorted(set(cats) | set(ex)); doms = sorted(set(doms) | {c.split(".")[0] for c in cats})
        url = e.get("url")
        users = [u.get("name") for u in e.get("user") or e.get("users") or [] if isinstance(u, dict)]
        rows.append(dict(
            catalogue_entry_id=str(e.get("id")),
            catalogue_entry_url=URL + "#" + str(e.get("id")),
            name_as_listed=e["name"], description_as_listed={"sv": (e.get("description") or "").strip()},
            repo_url=url if looks_like_repo(url) else None, homepage=None if looks_like_repo(url) else url,
            categories_as_listed=kws, taxonomy_categories=cats, taxonomy_domains=doms,
            metadata_format="own (offentligkod JSON)", metadata_file_url=URL,
            used_by=users, country="SE", raw_hash=sha(e),
        ))
    write_listings(CID, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv)
