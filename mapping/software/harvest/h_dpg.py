"""Digital Public Goods registry (DPG Alliance): https://app.digitalpublicgoods.net/api/dpgs
Only organisation names are kept (contact names/e-mails in the API are dropped)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *

URL = "https://app.digitalpublicgoods.net/api/dpgs"
CID = "dpga"

def main(refresh=False):
    p = cache_path("dpg.json")
    if refresh or not os.path.exists(p): save_json(p, fetch_json(URL))
    rows = []
    for d in load_json(p):
        repos = [r.get("url") for r in d.get("repositories") or [] if r.get("url")]
        orgs = [{"name": o.get("name"), "role": o.get("org_type"), "website": o.get("website")} for o in d.get("organizations") or []]
        owner = [o for o in orgs if o["role"] == "owner"] or orgs
        lic = [l.get("openLicense") for l in d.get("openlicenses") or [] if l.get("openLicense")]
        cats = [c for c in d.get("categories") or [] if c]
        ex = example_cats(d["name"])
        loc = d.get("locations") or {}
        rows.append(dict(
            catalogue_entry_id=d.get("dpgid") or str(d["id"]),
            catalogue_entry_url=URL + "#" + (d.get("dpgid") or str(d["id"])),
            name_as_listed=d["name"], description_as_listed={"en": d.get("description")},
            repo_url=repos[0] if repos else None, homepage=d.get("website"),
            licence_as_listed=" OR ".join(lic) if lic else None,
            publisher_as_listed=owner[0] if owner else None,
            categories_as_listed=cats, used_in_sectors=[s for s in d.get("sectors") or [] if s],
            taxonomy_categories=ex, taxonomy_domains=sorted({c.split(".")[0] for c in ex}),
            metadata_format="own (DPG Standard JSON)", metadata_file_url=URL,
            status_as_listed=d.get("stage"),
            country="INT",
            other_repos=repos[1:], aliases=[a.strip() for a in d.get("aliases") or [] if a and a.strip()],
            development_countries=loc.get("developmentCountries"), deployment_countries=loc.get("deploymentCountries"),
            raw_hash=sha({k: v for k, v in d.items() if k != "organizations"}),
        ))
    write_listings(CID, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv)
