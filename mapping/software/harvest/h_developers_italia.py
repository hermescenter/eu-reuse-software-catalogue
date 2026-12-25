"""Developers Italia catalogue: api.developers.italia.it/v1/software (all pages) + /v1/publishers."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *

API = "https://api.developers.italia.it/v1"
CID = "it-developers-italia"

def all_pages(path, extra="", api=API, pace=2):
    out, nxt = [], "%s/%s?page%%5Bsize%%5D=100%s" % (api, path, extra)
    while nxt:
        d = fetch_json(nxt, pace=pace)
        out.extend(d["data"])
        n = (d.get("links") or {}).get("next")
        nxt = (api + "/" + path + n + "&page%5Bsize%5D=100" + extra) if n else None
    return out

def main(refresh=False, api=API, cid=CID, cache="developers-italia", country="IT", pace=2):
    """Also used for other catalogues running the same software (developers-italia-api), e.g. the Swiss
    federal OSS catalogue (h_ch_oss_catalog.py)."""
    p = cache_path(cache, "software.json"); q = cache_path(cache, "publishers.json")
    if refresh or not os.path.exists(p):
        save_json(p, all_pages("software", "&all=true", api, pace))   # all=true: include inactive entries
    if refresh or not os.path.exists(q):
        save_json(q, all_pages("publishers", "", api, pace))
    sw, pubs = load_json(p), load_json(q)
    hosting = []   # (prefix, publisher description)
    for pb in pubs:
        for ch in pb.get("codeHosting") or []:
            hosting.append((norm_repo(ch["url"]) or "", mask(pb.get("description")), pb.get("alternativeId"), pb["id"]))
    hosting.sort(key=lambda x: -len(x[0]))
    rows = []
    for s in sw:
        pc = parse_publiccode(s.get("publiccodeYml") or "") or {}
        f = pc_listing_fields(pc)
        rk = norm_repo(s.get("url"))
        pub = None
        for pre, desc, alt, pid in hosting:
            if pre and rk and (rk == pre or rk.startswith(pre + "/")):
                pub = {"name": desc, "id": alt or pid, "catalogue_publisher_id": pid}; break
        cats, doms = map_codes("pc", f.get("categories"))
        rows.append(dict(
            catalogue_entry_id=s["id"],
            catalogue_entry_url="%s/software/%s" % (api, s["id"]),
            name_as_listed=f.get("name"),
            description_as_listed=pc_descriptions(pc),
            repo_url=s.get("url"),
            homepage=f.get("landingURL"),
            version_as_listed=f.get("version"),
            licence_as_listed=f.get("licence"),
            publisher_as_listed=pub,
            maintainer_as_listed={"type": f.get("maintenance_type"), "contractors": f.get("contractors"), "copyright_owner": f.get("main_copyright_owner")},
            categories_as_listed=f.get("categories"),
            taxonomy_categories=cats, taxonomy_domains=doms,
            used_in_sectors=f.get("scope"),
            metadata_format="publiccode.yml",
            metadata_file_url=None,
            status_as_listed=("active" if s.get("active") else "inactive") + ("/" + f["development_status"] if f.get("development_status") else ""),
            last_update_as_listed=s.get("updatedAt"),
            release_date=f.get("release_date"), maintenance_type=f.get("maintenance_type"), software_type=f.get("software_type"),
            platforms=f.get("platforms"), languages=f.get("languages"), used_by=f.get("used_by"),
            is_based_on=f.get("is_based_on"), depends_on=f.get("depends_on"),
            country=country,
            pc_url=f.get("url"), aliases=s.get("aliases"), vitality=s.get("vitality"), created=s.get("createdAt"),
            organisation_uri=f.get("organisation_uri"), publiccode_version=f.get("publiccode_version"),
            raw_hash=sha(s),
        ))
    write_listings(cid, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv)
