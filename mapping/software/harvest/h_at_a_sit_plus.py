"""A-SIT Plus (AT) open-source page: https://plus.a-sit.at/open-source.html (queue task C-AT-plus-a-sit-at).
One static HTML page (GitHub Pages) with a curated list of project cards under section headings; every card has a
title, a short English description and a "See at GitHub" link (some also a documentation link).  The page is the
catalogue: repositories of the a-sit-plus GitHub organisation that are not on the page are NOT listed here, and
three cards point to repositories of other organisations (kept, with repo_owner in extra).
Each linked repository is then read once with the authenticated gh CLI (read-only) for licence, last push,
archived/fork state; these GitHub facts are kept apart from the page facts (extra.github, method stated).
Requests: 1 page + 1 GitHub API call per card; everything is cached under raw/at-a-sit-plus/ (re-run = offline)."""
import sys, os, re, html
sys.path.insert(0, os.path.dirname(__file__))
from common import *

CID = "at-a-sit-plus"
URL = "https://plus.a-sit.at/open-source.html"
PUBLISHER = "A-SIT Plus GmbH"
MAX_REQUESTS = 600

def text(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    s = html.unescape(s).replace("­", "")          # soft hyphens in the page text
    return re.sub(r"\s+", " ", s).strip()

def parse(h):
    """-> list of cards: section, anchor, name, description, links[] (in page order)."""
    cards = []
    parts = re.split(r"<h2[^>]*>(.*?)</h2>", h, flags=re.S)      # [before, title1, body1, title2, body2, ...]
    for i in range(1, len(parts) - 1, 2):
        section = text(parts[i])
        for m in re.finditer(r'(?:<a id="([^"]+)"></a>\s*)?<h3[^>]*>(.*?)</h3>(.*?)(?=(?:<a id="[^"]+"></a>\s*)?<h3|\Z)', parts[i + 1], flags=re.S):
            anchor, name, body = m.group(1), text(m.group(2)), m.group(3)
            d = re.search(r'<div class="card-text[^"]*">(.*?)</div>', body, flags=re.S)
            links = [html.unescape(u) for u in re.findall(r'<a\s[^>]*href="(https?://[^"]+)"', body)]
            cards.append(dict(section=section, anchor=anchor, name=name, description=text(d.group(1)) if d else None, links=links))
    return cards

def gh_repo(key, refresh=False):
    """GitHub repository metadata (cached); None if unreadable."""
    owner_repo = key.split("/", 1)[1]
    cp = cache_path(CID, "github", owner_repo.replace("/", "__") + ".json")
    if refresh or not os.path.exists(cp):
        wait("api.github.com")
        try:
            r = gh_api("repos/" + owner_repo)
        except Exception as e:
            save_json(cp, {"error": str(e)[:200]}); return None
        save_json(cp, {k: r.get(k) for k in ("full_name", "html_url", "description", "homepage", "license", "archived", "fork", "size",
                                             "pushed_at", "created_at", "stargazers_count", "language", "topics")}
                  | {"parent": (r.get("source") or r.get("parent") or {}).get("html_url")})
    d = load_json(cp)
    return None if not d or d.get("error") else d

def main(refresh=False, github=True):
    hp = cache_path(CID, "open-source.html")
    if refresh or not os.path.exists(hp) or os.path.getsize(hp) == 0:
        st, b = fetch(URL, accept="text/html", pace=5)
        if st != 200:
            add_unreadable(URL, "HTTP %s" % st, "project list of the A-SIT Plus open-source page (track S)", "AT"); return
        open(hp, "wb").write(b)
    cards = parse(open(hp, encoding="utf-8", errors="replace").read())
    rows, seen, n_req = [], set(), 1
    for c in cards:
        repos = []
        for u in c["links"]:
            k = norm_repo(u)
            if k and looks_like_repo(u) and k.count("/") >= 2 and k not in repos: repos.append(k)
        other = [u for u in c["links"] if not looks_like_repo(u)]
        inferred = None
        if not repos:      # card links a GitHub Pages project site (<org>.github.io/<repo>/): repository inferred, kept only if the API confirms it
            for u in other:
                m = re.match(r"https?://([\w-]+)\.github\.io/([\w.-]+)/?$", u)
                if m and n_req < MAX_REQUESTS:
                    k = "github.com/%s/%s" % (m.group(1).lower(), m.group(2).lower()); n_req += 1
                    if gh_repo(k, refresh): repos.append(k); inferred = "inferred from the GitHub Pages link on the card, confirmed with the GitHub API"
                    break
        if not repos and not c["name"]: continue
        eid = c["anchor"] or norm_name(c["name"])
        if eid in seen: eid = eid + "-" + norm_name(c["name"])
        seen.add(eid)
        g = None
        if github and repos and repos[0].startswith("github.com/") and n_req < MAX_REQUESTS:
            g = gh_repo(repos[0], refresh); n_req += 1
        ex = example_cats(c["name"])
        topics = (g or {}).get("topics") or []
        cats, doms = map_codes("pc", topics)
        cats = sorted(set(cats) | set(ex)); doms = sorted(set(doms) | {x.split(".")[0] for x in cats})
        owner = repos[0].split("/")[1] if repos else None
        gx = None
        if g:
            lic = (g.get("license") or {}).get("spdx_id")
            gx = {"method": "GitHub REST API (gh, read-only), not stated on the catalogue page", "full_name": g.get("full_name"),
                  "licence": lic if lic and lic != "NOASSERTION" else None,
                  "status": ("archived" if g.get("archived") else "active") + ("/fork" if g.get("fork") else "") + ("/empty" if g.get("size") == 0 else ""),
                  "pushed_at": g.get("pushed_at"), "created": g.get("created_at"), "stars": g.get("stargazers_count"),
                  "language": g.get("language"), "topics": topics, "forked_from": g.get("parent"), "homepage": g.get("homepage") or None}
            gx = {k: v for k, v in gx.items() if v not in (None, [], "")}
        rows.append(dict(
            catalogue_entry_id=eid, catalogue_entry_url=URL + ("#" + c["anchor"] if c["anchor"] else ""), name_as_listed=c["name"],
            description_as_listed={"en": c["description"]} if c["description"] else None,
            repo_url=("https://" + repos[0]) if repos else None,
            homepage=other[0] if other else None,
            publisher_as_listed={"name": PUBLISHER},
            categories_as_listed=[c["section"]] if c["section"] else [], taxonomy_categories=cats, taxonomy_domains=doms,
            metadata_format="own (HTML project card)", country="AT",
            repo_owner=owner, repo_url_method=inferred, other_repos=["https://" + r for r in repos[1:6]], github=gx,
            raw_hash=sha({k: c[k] for k in ("section", "anchor", "name", "description", "links")}),
        ))
    write_listings(CID, rows)
    print("cards:", len(cards), "with repo:", sum(1 for r in rows if r.get("repo_url")), "GitHub metadata:", sum(1 for r in rows if r.get("github")),
          "outside a-sit-plus org:", sum(1 for r in rows if r.get("repo_owner") and r["repo_owner"] != "a-sit-plus"), flush=True)

if __name__ == "__main__":
    main("--refresh" in sys.argv, "--no-github" not in sys.argv)
