"""code.gouv.fr repositories (FR, DINUM): open-data dump https://code.gouv.fr/data/repositories.json
(17k+ repositories of French public bodies incl. universities and research) + organisations dump.
Dump keys: fn full name, o owner URL, n name, li licence, l language, d description, u updated, p platform,
'f?' fork, 't?' template, 'c?' and 'p?' undocumented flags (kept raw in extra.flags)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *

REPOS = "https://code.gouv.fr/data/repositories.json"
ORGS = "https://code.gouv.fr/data/organizations/json/all.json"
CID = "fr-code-gouv"

def main(refresh=False):
    rp, op = cache_path("codegouv-repos.json"), cache_path("codegouv-orgs.json")
    if refresh or not os.path.exists(rp): save_json(rp, fetch_json(REPOS, timeout=180))
    if refresh or not os.path.exists(op): save_json(op, fetch_json(ORGS, timeout=180))
    orgs = {}
    for o in load_json(op):
        if o.get("organization_url"): orgs[norm_repo(o["organization_url"].replace("/groups/", "/"))] = o.get("name") or o.get("login")
    rows = []
    for r in load_json(rp):
        ok = norm_repo((r.get("o") or "").replace("/groups/", "/"))
        lic = r.get("li") or None
        rows.append(dict(
            catalogue_entry_id=r["id"], catalogue_entry_url="https://code.gouv.fr/sources/?q=" + r.get("fn", ""),
            name_as_listed=r.get("n"), description_as_listed={"und": r["d"]} if r.get("d") else None,
            repo_url=r["id"], licence_as_listed=lic.upper() if lic and lic not in ("other", "noassertion") else None,
            publisher_as_listed={"name": orgs.get(ok) or (r.get("o") or "").rstrip("/").rsplit("/", 1)[-1], "id": r.get("o")},
            metadata_format="own (code.gouv.fr dump)", metadata_file_url=REPOS,
            status_as_listed=("fork" if r.get("f?") else "") + ("template" if r.get("t?") is True else ""),
            last_update_as_listed=r.get("u"), country="FR", language=r.get("l"), platform=r.get("p"),
            flags={k: r.get(k) for k in ("c?", "p?", "t?")}, a=r.get("a"),
            taxonomy_categories=example_cats(r.get("n")),
            raw_hash=sha(r),
        ))
    for x in rows: x["taxonomy_domains"] = sorted({c.split(".")[0] for c in x["taxonomy_categories"]})
    write_listings(CID, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv)
