"""opencode.swiss (#38): Forgejo read-only discovery mirror of Swiss public-sector code (git.opencode.swiss),
re-synced daily from three seeds: the federal OSS catalogue opensource.admin.ch, the public-sector part of
ossbenchmark.com and github.com/swiss/index. Read through the keyless Forgejo API, >= 5 s per request.

Each mirror is keyed on its upstream (`original_url`), never on the mirror, and the mirror is kept as the place the
record was read from (`fetched_via`), so the origin stage (#37) marks it as an observation of the upstream.
Topics carry the instance's own classification: sector (federal, cantonal, city, public-enterprise), archived,
upstream-gone, publiccode, catalog-candidate, no-license, no-publiccode, sbom, ai-model.
Tooling and selection rules: https://git.opencode.swiss/meta/about (forgejo-mirror-sync)."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *

API = "https://git.opencode.swiss/api/v1"
CID = "ch-opencode-swiss"
SECTORS = ("federal", "cantonal", "city", "public-enterprise")

def main(refresh=False):
    cp = cache_path("opencode-swiss.json")
    if refresh or not os.path.exists(cp):
        repos, page = [], 1
        while True:
            d = fetch_json("%s/repos/search?limit=50&page=%d" % (API, page), pace=5)
            repos += d["data"]
            if len(d["data"]) < 50: break
            page += 1
        save_json(cp, {"repos": repos})
    rows, skipped = [], 0
    for r in load_json(cp)["repos"]:
        up = (r.get("original_url") or "").strip()
        if not r.get("mirror") or not up:
            skipped += 1; continue          # instance-meta repositories, not mirrors
        if up.endswith(".git"): up = up[:-4]
        topics = r.get("topics") or []
        cats, doms = map_codes("pc", topics)
        desc = (r.get("description") or "").split(" | Read-only mirror of")[0].strip()
        sector = [t for t in topics if t in SECTORS]
        st = "archived" if "archived" in topics or r.get("archived") else "active"
        if "upstream-gone" in topics: st = "upstream-gone"
        rows.append(dict(
            catalogue_entry_id=str(r["id"]), catalogue_entry_url=r["html_url"], name_as_listed=r["name"],
            description_as_listed={"und": desc} if desc else None,
            repo_url=up, homepage=r.get("website") or None,
            publisher_as_listed={"name": (r.get("owner") or {}).get("full_name") or r["owner"]["login"], "id": r["owner"]["login"]},
            categories_as_listed=["topic:" + t for t in topics], taxonomy_categories=cats, taxonomy_domains=doms,
            used_in_sectors=sector or None,
            metadata_format="own (Forgejo mirror)",
            status_as_listed=st + "/mirror",
            last_update_as_listed=r.get("updated_at"), country="CH",
            mirror_of=up, fetched_via=r["html_url"], size_kb=r.get("size"),
            raw_hash=sha({k: r.get(k) for k in ("id", "name", "description", "updated_at", "archived", "topics")}),
        ))
    print("not mirrors (skipped)", skipped)
    write_listings(CID, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv)
