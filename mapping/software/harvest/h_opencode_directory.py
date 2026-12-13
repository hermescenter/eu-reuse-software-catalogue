"""openCoDE Softwareverzeichnis (https://software.opencode.de/de/verzeichnis): curated directory.
1) enumerate result pages (slug '<name>-<gitlab project id>'); 2) per entry read the GitLab project
(gitlab.opencode.de API, ?license=true) and its publiccode.yml (raw file). Resumable; paced (openCoDE throttles)."""
import sys, os, re, json, html, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from common import *

WEB = "https://software.opencode.de/de/"
API = "https://gitlab.opencode.de/api/v4"
CID = "de-opencode-softwareverzeichnis"

def main(refresh=False):
    lp = cache_path("opencode-dir", "slugs.json")
    slugs = load_json(lp, None)
    if slugs is None or refresh:
        slugs, page = [], 1
        while True:
            st, b = fetch(WEB + "verzeichnis?page=%d" % page, accept="text/html", pace=5)
            if st != 200: raise RuntimeError("dir page %s HTTP %s" % (page, st))
            found = [s for s in re.findall(r'href="/de/([a-z0-9-]+-\d+)"', b.decode("utf-8", "replace")) if s not in slugs]
            if not found: break
            slugs += found; page += 1
            print("page", page - 1, len(slugs), flush=True)
            if page > 80: break
        save_json(lp, slugs)
    d = cache_path("opencode-dir", "x")[:-2]
    for slug in slugs:
        pid = slug.rsplit("-", 1)[1]
        pp = os.path.join(d, "p%s.json" % pid)
        if not os.path.exists(pp):
            st, b = fetch("%s/projects/%s?license=true" % (API, pid), pace=6, retries=6)
            if st == 200: open(pp, "wb").write(b)
            else:
                st2, b2 = fetch(WEB + slug, accept="text/html", pace=5)
                save_json(pp, {"_error": st, "_web": st2, "_gitlab": re.findall(r'href="(https://gitlab\.opencode\.de/[^"]+)"', b2.decode("utf-8", "replace"))[:1]})
            print(slug, st, flush=True)
        pj = load_json(pp)
        yp = os.path.join(d, "pc%s.yml" % pid)
        if not os.path.exists(yp) and pj.get("default_branch"):
            st, b = fetch("%s/projects/%s/repository/files/publiccode.yml/raw?ref=%s" % (API, pid, urllib.parse.quote(pj["default_branch"])), accept="*/*", pace=6, retries=6)
            open(yp, "wb").write(b if st == 200 else b"")
    old = {e["url"].rsplit("/", 1)[1]: e for e in load_json(os.path.join(TAX, "sources", "opencode-softwareverzeichnis-2026-12-12.json"))["entries"]}
    gr = {g["full_path"]: g["name"] for g in load_json(os.path.join(REPO, "mapping/data/opencode/groups.json"))}
    rows = []
    for slug in slugs:
        pid = slug.rsplit("-", 1)[1]
        pj = load_json(os.path.join(d, "p%s.json" % pid), {})
        yp = os.path.join(d, "pc%s.yml" % pid)
        pc = parse_publiccode(open(yp, encoding="utf-8", errors="replace").read()) if os.path.exists(yp) and os.path.getsize(yp) else None
        f = pc_listing_fields(pc) if pc else {}
        codes = f.get("categories") or (old.get(slug) or {}).get("publiccode_categories") or []
        cats, doms = map_codes("pc", codes)
        path = pj.get("path_with_namespace") or (old.get(slug) or {}).get("path")
        top = path.split("/")[0] if path else None
        lic = (pj.get("license") or {}).get("key") if isinstance(pj.get("license"), dict) else None
        rows.append(dict(
            catalogue_entry_id=pid, catalogue_entry_url=WEB + slug,
            name_as_listed=f.get("name") or pj.get("name") or (old.get(slug) or {}).get("name"),
            description_as_listed=pc_descriptions(pc) if pc else ({"und": pj.get("description")} if pj.get("description") else None),
            repo_url=pj.get("web_url") or (pj.get("_gitlab") or [None])[0],
            homepage=f.get("landingURL"),
            version_as_listed=f.get("version"),
            licence_as_listed=f.get("licence") or (lic.upper() if lic else None),
            publisher_as_listed={"name": gr.get(top, top), "id": top} if top else None,
            maintainer_as_listed={"type": f.get("maintenance_type"), "contractors": f.get("contractors")} if f else None,
            categories_as_listed=codes, taxonomy_categories=cats, taxonomy_domains=doms, used_in_sectors=f.get("scope"),
            metadata_format="publiccode.yml" if pc else "own (openCoDE directory)",
            metadata_file_url=("%s/-/blob/%s/publiccode.yml" % (pj.get("web_url"), pj.get("default_branch"))) if pc else None,
            status_as_listed=("archived" if pj.get("archived") else "listed") + ("/" + f["development_status"] if f.get("development_status") else ""),
            last_update_as_listed=pj.get("last_activity_at"), release_date=f.get("release_date"),
            maintenance_type=f.get("maintenance_type"), software_type=f.get("software_type"), platforms=f.get("platforms"),
            languages=f.get("languages"), used_by=f.get("used_by"), is_based_on=f.get("is_based_on"), depends_on=f.get("depends_on"),
            country="DE", forked_from=(pj.get("forked_from_project") or {}).get("web_url"), licence_detected_forge=lic,
            pc_url=f.get("url"), raw_hash=sha({"p": {k: pj.get(k) for k in ("id", "name", "last_activity_at")}, "pc": pc}),
        ))
    write_listings(CID, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv)
