"""OS2 (DK) product portfolio: product list from mapping/taxonomy/sources/os2-products-2026-12-12.json,
each product page re-read for its GitHub/GitLab links (first repository link = repo_url, org links kept)."""
import sys, os, re, html, urllib.parse
sys.path.insert(0, os.path.dirname(__file__))
from common import *

CID = "dk-os2"

def main(refresh=False):
    src = load_json(os.path.join(TAX, "sources", "os2-products-2026-12-12.json"))
    d = cache_path("os2", "x")[:-2]
    rows = []
    for p in src["products"]:
        hp = os.path.join(d, p["product"] + ".html")
        if refresh or not os.path.exists(hp):
            st, b = fetch(p["url"], accept="text/html", pace=5)
            open(hp, "wb").write(b if st == 200 else b"")
        h = open(hp, encoding="utf-8", errors="replace").read()
        links = []
        for u in re.findall(r'href="([^"]+)"', h):
            u = html.unescape(u)
            if "safelinks" in u:
                q = urllib.parse.parse_qs(urllib.parse.urlsplit(u).query).get("url")
                u = q[0] if q else u
            if re.match(r"https?://(www\.)?(github\.com|gitlab\.com|[\w.-]*gitlab[\w.-]*)/", u) and not re.search(r"/(issues|pull|discussions|wiki)\b", u):
                k = norm_repo(u)
                if k and k not in links: links.append(k)
        repos = [l for l in links if l.count("/") >= 2]
        orgs = [l for l in links if l.count("/") == 1]
        name = re.sub(r"\s*\|.*$", "", p.get("title") or p["product"]).strip()
        ex = example_cats(name)
        cats, doms = map_codes("os2", [p["product"]])
        cats = sorted(set(cats) | set(ex)); doms = sorted(set(doms) | {c.split(".")[0] for c in cats})
        rows.append(dict(
            catalogue_entry_id=p["product"], catalogue_entry_url=p["url"], name_as_listed=name,
            description_as_listed={"da": mask(p.get("excerpt"))},
            repo_url=("https://" + repos[0]) if repos else None,
            publisher_as_listed={"name": "OS2 – Offentligt digitaliseringsfællesskab"},
            categories_as_listed=[p["product"]], taxonomy_categories=cats, taxonomy_domains=doms,
            metadata_format="own (OS2 product page)", country="DK",
            forge_orgs=["https://" + o for o in orgs], other_repos=["https://" + r for r in repos[1:6]],
            raw_hash=sha(p),
        ))
    write_listings(CID, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv)
