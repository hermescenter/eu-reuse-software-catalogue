"""Code @ LHC (LU): https://code.lhc.lu/projects/ (queue task C-LU-code-lhc-lu).
Hugo static site of the Luxembourg House of Cybersecurity listing the open-source projects "developed, supported
and promoted by LHC" (its two centres: CIRCL and NC3).  The list page has one card per project (title, one-line
description, "by CIRCL|NC3"); each project page has a definition list with Author and Repository (a GitHub
owner/repo) followed by the README pulled from that repository at site build time (README not kept here).
The published site is the catalogue of record.  Two extra, clearly separated readings:
 - the content files of the site source repository (github.com/NC3-LU/code.lhc.lu, one GitHub API call) are only
   compared with the published list, to report content files that are not published (extra of no listing; printed);
 - each linked repository is read once with the authenticated gh CLI (read-only) for licence, last push,
   archived/fork state; these GitHub facts are kept apart from the page facts (extra.github, method stated).
Requests: 1 list page + 1 page per project (>= 5 s apart) + 1 GitHub API call per repository + 1 tree call;
everything is cached under raw/lu-lhc-code/ (re-run = offline; --refresh re-fetches; --no-github skips the API)."""
import sys, os, re, html
sys.path.insert(0, os.path.dirname(__file__))
from common import *

CID = "lu-lhc-code"
BASE = "https://code.lhc.lu"
URL = BASE + "/projects/"
SRC_REPO = "NC3-LU/code.lhc.lu"
PUBLISHER = "Luxembourg House of Cybersecurity (LHC)"
AUTHORS = {"CIRCL": "CIRCL (Computer Incident Response Center Luxembourg)", "NC3": "NC3 (National Cybersecurity Competence Center Luxembourg)"}
MAX_REQUESTS = 600
_n = [0]

def text(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()

def attr(tag, name):
    """Attribute value from a tag of minified HTML (quotes are optional there)."""
    m = re.search(r'\b%s=(?:"([^"]*)"|\'([^\']*)\'|([^\s>]+))' % name, tag)
    return html.unescape(next(g for g in m.groups() if g is not None)) if m else None

def page(url, name, refresh=False):
    """Cached GET of one HTML page; '' if unreadable (recorded)."""
    hp = cache_path(CID, name)
    if refresh or not os.path.exists(hp) or os.path.getsize(hp) == 0:
        if _n[0] >= MAX_REQUESTS: return ""
        _n[0] += 1
        st, b = fetch(url, accept="text/html", pace=5)
        if st != 200:
            add_unreadable(url, "HTTP %s" % st, "Code @ LHC project page (track S)", "LU"); return ""
        clear_unreadable(url)
        open(hp, "wb").write(b)
    return open(hp, encoding="utf-8", errors="replace").read()

def parse_list(h):
    """-> cards in page order: url, slug, name, description, author, author_url."""
    cards = []
    for blk in re.split(r'<div class=(?:"[^"]*\bitem\b[^"]*"|item)>', h)[1:]:
        m = re.search(r"<h4>\s*(<a\b[^>]*>)(.*?)</a>\s*</h4>", blk, flags=re.S)
        if not m: continue
        u = attr(m.group(1), "href")
        if not u: continue
        u = urllib.parse.urljoin(URL, u)
        d = re.search(r"</h4>\s*<p>(.*?)</p>", blk, flags=re.S)
        a = re.search(r"<i class=\"?small\"?>\s*by\s*(<a\b[^>]*>)(.*?)</a>", blk, flags=re.S)
        cards.append(dict(url=u, slug=u.rstrip("/").rsplit("/", 1)[-1], name=text(m.group(2)),
                          description=text(d.group(1)) if d else None,
                          author=text(a.group(2)) if a else None, author_url=attr(a.group(1), "href") if a else None))
    return cards

def parse_project(h):
    """-> title, lead, dl {Author, Repository}, repository link, 'more information' links after the README."""
    out = dict(title=None, lead=None, author=None, author_url=None, repo_link=None, repo_label=None, links=[])
    m = re.search(r"<h1[^>]*>(.*?)</h1>", h, flags=re.S)
    if m: out["title"] = text(m.group(1))
    m = re.search(r"<p class=\"?hero-lead\"?>(.*?)</p>", h, flags=re.S)
    if m: out["lead"] = text(m.group(1))
    dl = re.search(r"<dl>(.*?)</dl>", h, flags=re.S)
    if dl:
        for dt, dd in re.findall(r"<dt>(.*?)</dt>\s*<dd>(.*?)</dd>", dl.group(1), flags=re.S):
            a = re.search(r"<a\b[^>]*>", dd)
            if text(dt).lower() == "author":
                out["author"] = text(dd); out["author_url"] = attr(a.group(0), "href") if a else None
            elif text(dt).lower() == "repository":
                out["repo_label"] = text(dd); out["repo_link"] = attr(a.group(0), "href") if a else None
    i = h.find("<dl>")
    body = h[i:h.find("<footer")] if i >= 0 else ""
    for t in re.findall(r"<a\b[^>]*>", body):
        u = attr(t, "href")
        if u and u.startswith("http") and u not in out["links"]: out["links"].append(u)
    return out

def gh_cached(path, name, keep=None, refresh=False):
    cp = cache_path(CID, "github", name + ".json")
    if refresh or not os.path.exists(cp):
        if _n[0] >= MAX_REQUESTS: return None
        _n[0] += 1
        wait("api.github.com")
        try:
            r = gh_api(path)
        except Exception as e:
            save_json(cp, {"error": str(e)[:200]}); return None
        save_json(cp, keep(r) if keep else r)
    d = load_json(cp)
    return None if not d or (isinstance(d, dict) and d.get("error")) else d

def gh_repo(key, refresh=False):
    owner_repo = key.split("/", 1)[1]
    return gh_cached("repos/" + owner_repo, owner_repo.replace("/", "__"), refresh=refresh, keep=lambda r:
        {k: r.get(k) for k in ("full_name", "html_url", "description", "homepage", "license", "archived", "fork", "size",
                               "pushed_at", "created_at", "stargazers_count", "language", "topics")}
        | {"parent": (r.get("source") or r.get("parent") or {}).get("html_url")})

def main(refresh=False, github=True):
    h = page(URL, "projects.html", refresh)
    if not h: print("list page unreadable"); return
    cards = parse_list(h)
    rows, seen, n_repo_moved = [], set(), 0
    for c in cards:
        p = parse_project(page(c["url"], "project-" + c["slug"] + ".html", refresh)) if c["url"].startswith(BASE + "/projects/") else parse_project("")
        repo = norm_repo(p["repo_link"]) if p["repo_link"] and looks_like_repo(p["repo_link"]) else None
        g = None
        if github and repo and repo.startswith("github.com/"):
            g = gh_repo(repo, refresh)
        gx = None
        topics = []
        if g:
            topics = g.get("topics") or []
            lic = (g.get("license") or {}).get("spdx_id")
            cur = norm_repo(g.get("html_url"))
            if cur and cur != repo: n_repo_moved += 1
            gx = {"method": "GitHub REST API (gh, read-only), not stated on the catalogue page", "full_name": g.get("full_name"),
                  "licence": lic if lic and lic != "NOASSERTION" else None,
                  "status": ("archived" if g.get("archived") else "active") + ("/fork" if g.get("fork") else "") + ("/empty" if g.get("size") == 0 else ""),
                  "pushed_at": g.get("pushed_at"), "created": g.get("created_at"), "stars": g.get("stargazers_count"),
                  "language": g.get("language"), "topics": topics, "forked_from": g.get("parent"), "homepage": g.get("homepage") or None,
                  "renamed_or_moved_to": g.get("html_url") if cur and cur != repo else None}
            gx = {k: v for k, v in gx.items() if v not in (None, [], "")}
        elif github and repo:
            gx = {"method": "GitHub REST API (gh, read-only)", "status": "unreadable (repository not found, private, or API error)", "checked": DATE}
        cats, doms = map_codes("pc", topics)
        cats = sorted(set(cats) | set(example_cats(c["name"]))); doms = sorted(set(doms) | {x.split(".")[0] for x in cats})
        author = p["author"] or c["author"]
        eid = c["slug"]
        if eid in seen: eid += "-" + norm_name(c["name"])
        seen.add(eid)
        desc = c["description"] or p["lead"]
        name = re.sub(r"[\U0001F000-\U0001FFFF\u2600-\u27BF\uFE0F]+", "", c["name"]).strip() or c["name"]   # "new" emoji badge in a title
        more = [u for u in p["links"] if u != p["repo_link"] and looks_like_repo(u) and norm_repo(u) != repo
                and norm_repo(u).split("/")[1:2] == (repo or "").split("/")[1:2]]
        rows.append(dict(
            catalogue_entry_id=eid, catalogue_entry_url=c["url"], name_as_listed=name,
            name_raw=c["name"] if name != c["name"] else None,
            description_as_listed={"en": desc} if desc else None,
            repo_url=("https://" + repo) if repo else None,
            publisher_as_listed={"name": PUBLISHER, "url": "https://lhc.lu"},
            maintainer_as_listed={"name": AUTHORS.get(author, author), "short_name": author, "url": p["author_url"] or c["author_url"]} if author else None,
            metadata_format="own (Hugo project page: author, repository, README)", country="LU",
            taxonomy_categories=cats, taxonomy_domains=doms,
            repo_owner=repo.split("/")[1] if repo else None, repo_label_as_listed=p["repo_label"],
            other_repos_in_readme=list(dict.fromkeys("https://" + norm_repo(u) for u in more))[:5], github=gx,
            raw_hash=sha({"card": c, "page": {k: p[k] for k in ("title", "lead", "author", "author_url", "repo_link", "repo_label")}}),
        ))
    write_listings(CID, rows)
    # content files of the site source that are not on the published list (research gap, not a listing)
    unpublished = None
    if github:
        t = gh_cached("repos/%s/git/trees/HEAD?recursive=1" % SRC_REPO, "site-tree", refresh=refresh,
                      keep=lambda r: {"sha": r.get("sha"), "paths": [x["path"] for x in r.get("tree", []) if x["path"].startswith("content/projects/")]})
        if t:
            src = {os.path.basename(x)[:-3].lower() for x in t["paths"] if x.endswith(".md") and not x.endswith("_index.md")}
            unpublished = sorted(src - {r["catalogue_entry_id"].lower() for r in rows})
            save_json(cache_path(CID, "source-vs-site.json"), {"date": DATE, "source_repo": SRC_REPO, "tree_sha": t["sha"], "content_files": len(src),
                      "published": len(rows), "content_files_not_published": unpublished,
                      "method": "file names of content/projects/*.md compared with the slugs of the published list"})
    by = {}
    for r in rows:
        k = (r.get("maintainer_as_listed") or {}).get("short_name") or "n/v"; by[k] = by.get(k, 0) + 1
    print("cards:", len(cards), "with repo:", sum(1 for r in rows if r.get("repo_url")),
          "GitHub metadata:", sum(1 for r in rows if (r.get("github") or {}).get("full_name")),
          "repo renamed/moved:", n_repo_moved, "by author:", by, "content files not published:", unpublished, "requests:", _n[0], flush=True)

if __name__ == "__main__":
    main("--refresh" in sys.argv, "--no-github" not in sys.argv)
