"""OpenCatalogi (NL, Common Ground): https://api.opencatalogi.nl/api/components
The API embeds full linked objects (~95 MB per 200 components) and has no field selection, so each page is
reduced to the fields we use right after download (raw/opencatalogi/slim-<page>.json)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *

API = "https://api.opencatalogi.nl/api/components"
CID = "nl-opencatalogi"

def emb_name(o):
    if not isinstance(o, dict): return None
    return o.get("name") or (o.get("_self") or {}).get("name")

def slim(x):
    e = x.get("embedded") or {}
    u = e.get("url") if isinstance(e.get("url"), dict) else {}
    ue = u.get("embedded") or {}
    org = ue.get("organisation") if isinstance(ue.get("organisation"), dict) else None
    desc = e.get("description") if isinstance(e.get("description"), dict) else {}
    legal = e.get("legal") if isinstance(e.get("legal"), dict) else {}
    maint = e.get("maintenance") if isinstance(e.get("maintenance"), dict) else {}
    used = [emb_name(o) for o in (e.get("usedBy") or []) if isinstance(o, dict)]
    def lic(l):
        v = l.get("license")
        if isinstance(v, dict): return v.get("spdxId") or v.get("name") or v.get("key")
        return v
    lg = legal.get("embedded") or {}
    def orgname(k):
        v = legal.get(k)
        if isinstance(v, dict): return emb_name(v)
        if isinstance(lg.get(k), dict): return emb_name(lg[k])
        return None
    return dict(
        id=x.get("id") or x.get("_id"), name=x.get("name"), hidden=x.get("hidden"),
        categories=x.get("categories"), softwareVersion=x.get("softwareVersion"), releaseDate=x.get("releaseDate"),
        developmentStatus=x.get("developmentStatus"), landingURL=x.get("landingURL"), isBasedOn=x.get("isBasedOn"),
        softwareType=x.get("softwareType"), platforms=x.get("platforms"), publiccodeUrl=x.get("publiccodeUrl"),
        dateModified=(x.get("_self") or {}).get("dateModified"), dateCreated=(x.get("_self") or {}).get("dateCreated"),
        repo_url=u.get("url"), repo_archived=u.get("archived"), repo_last_change=u.get("last_change"),
        repo_forked_from=u.get("forked_from"), repo_org=emb_name(org) if org else None, repo_org_id=u.get("organisation"),
        short=desc.get("shortDescription"), localisedName=desc.get("localisedName"),
        license=lic(legal) if legal else None, mainCopyrightOwner=orgname("mainCopyrightOwner"), repoOwner=orgname("repoOwner"),
        maintenance_type=maint.get("type"),
        usedBy=[n for n in used if n],
        applicationSuite=emb_name(e.get("applicationSuite")) if isinstance(e.get("applicationSuite"), dict) else None,
    )

def main(refresh=False):
    d = cache_path("opencatalogi", "x")[:-2]
    page, pages = 1, None
    while pages is None or page <= pages:
        sp = os.path.join(d, "slim-%d.json" % page)
        if os.path.exists(sp) and not refresh:
            j = load_json(sp); pages = j["pages"]; page += 1; continue
        st, b = fetch("%s?_limit=200&_page=%d" % (API, page), pace=10, timeout=300)
        if st != 200: raise RuntimeError("HTTP %s page %s" % (st, page))
        raw = json.loads(b); del b
        pages = raw["pages"]
        save_json(sp, {"pages": pages, "total": raw["total"], "results": [slim(x) for x in raw["results"]]})
        print("page", page, "/", pages, flush=True); page += 1
    items = []
    for f in sorted(os.listdir(d)):
        if f.startswith("slim-"): items += load_json(os.path.join(d, f))["results"]
    rows, seen = [], set()
    for c in items:
        if c["id"] in seen: continue
        seen.add(c["id"])
        cats, doms = map_codes("pc", c.get("categories"))
        pub = c.get("mainCopyrightOwner") or c.get("repoOwner") or c.get("repo_org")
        rows.append(dict(
            catalogue_entry_id=c["id"], catalogue_entry_url="%s/%s" % (API, c["id"]),
            name_as_listed=c.get("name"), description_as_listed={"nl": c.get("short")} if c.get("short") else None,
            repo_url=c.get("repo_url"), homepage=c.get("landingURL"),
            version_as_listed=c.get("softwareVersion"), licence_as_listed=c.get("license"),
            publisher_as_listed={"name": pub} if pub and pub != "No name could be established for this entity" else None,
            categories_as_listed=c.get("categories"), taxonomy_categories=cats, taxonomy_domains=doms,
            metadata_format="publiccode.yml" if c.get("publiccodeUrl") else "own (OpenCatalogi component)",
            metadata_file_url=c.get("publiccodeUrl"),
            status_as_listed=("hidden/" if c.get("hidden") else "") + (c.get("developmentStatus") or "") + ("/repo-archived" if c.get("repo_archived") else ""),
            last_update_as_listed=c.get("dateModified"), release_date=c.get("releaseDate"),
            maintenance_type=c.get("maintenance_type"), software_type=c.get("softwareType"), platforms=c.get("platforms"),
            used_by=c.get("usedBy"), is_based_on=[c["isBasedOn"]] if isinstance(c.get("isBasedOn"), str) else (c.get("isBasedOn") or None),
            country=None,  # aggregator: harvests NL and foreign (IT, TW...) repos; catalogue country NL is applied in build only as fallback
            repo_last_change=c.get("repo_last_change"), repo_forked_from=c.get("repo_forked_from"),
            application_suite=c.get("applicationSuite"), raw_hash=sha(c),
        ))
    write_listings(CID, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv)
