"""NL Open Source Register (oss.developer.overheid.nl). Its JSON API (api.developer.overheid.nl/oss-register/v1)
requires an API key (HTTP 401), so the server-rendered listing pages /repositories/pagina/N are parsed.
Both views are read: default and ?publiccode=false."""
import sys, os, re, html
sys.path.insert(0, os.path.dirname(__file__))
from common import *

WEB = "https://oss.developer.overheid.nl"
CID = "nl-oss-register"

def cards(h):
    out = []
    for li in re.split(r'<li aria-posinset=', h)[1:]:
        g = lambda rx: (re.search(rx, li, re.S).group(1) if re.search(rx, li, re.S) else None)
        name = g(r'<h2[^>]*>(.*?)</h2>')
        org_id = g(r'itemID="([^"]+)"'); org = g(r'href="[^"]*\?organisation=[^"]*">([^<]+)</a>')
        repo = g(r'<a href="([^"]+)"[^>]*class="repo-link')
        desc = g(r'class="description utrecht-html"[^>]*>(.*?)</div>')
        det = g(r'href="(https://oss\.developer\.overheid\.nl/repositories/[0-9a-f-]{36})"')
        upd = g(r'Laatste activiteit op: ([0-9-]+)')
        pcy = 'publiccode.yml</span><span class="_pill-badge__end_tbhgd_136">✔' in li
        score = g(r'data-percentage="(\d+)"')
        if not det: continue
        out.append(dict(id=det.rsplit("/", 1)[1], url=det, name=html.unescape(re.sub("<[^>]+>", "", name or "")).strip(),
                        org=html.unescape(org or "").strip() or None, org_id=org_id, repo=html.unescape(repo or "") or None,
                        desc=html.unescape(re.sub("<[^>]+>", " ", desc or "")).strip() or None, updated=upd, publiccode=pcy, score=score))
    return out

def main(refresh=False):
    cp = cache_path("nl-oss-register.json")
    items = load_json(cp)
    if items is None or refresh:
        items = {}
        for q in ("", "?publiccode=false"):
            page = 1
            while True:
                st, b = fetch("%s/repositories/pagina/%d%s" % (WEB, page, q), accept="text/html", pace=5)
                if st != 200: break
                cs = cards(b.decode("utf-8", "replace"))
                new = [c for c in cs if c["id"] not in items]
                for c in cs: items.setdefault(c["id"], c)
                print(q, page, len(cs), len(items), flush=True)
                if not cs or not new and page > 1: break
                page += 1
                if page > 200: break
        save_json(cp, items)
    rows = []
    for c in items.values():
        d = None
        if c.get("updated"):
            dd, mm, yy = c["updated"].split("-"); d = "%s-%02d-%02d" % (yy, int(mm), int(dd))
        ex = example_cats(c["name"])
        rows.append(dict(
            catalogue_entry_id=c["id"], catalogue_entry_url=c["url"], name_as_listed=c["name"],
            description_as_listed={"nl": c["desc"]} if c.get("desc") else None,
            repo_url=c.get("repo"), publisher_as_listed={"name": c.get("org"), "id": c.get("org_id")} if c.get("org") else None,
            taxonomy_categories=ex, taxonomy_domains=sorted({x.split(".")[0] for x in ex}),
            metadata_format="publiccode.yml" if c.get("publiccode") else "own (OSS register)",
            last_update_as_listed=d, country="NL", register_score=c.get("score"), raw_hash=sha(c),
        ))
    write_listings(CID, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv)
