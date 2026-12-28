"""FLOSS-PSO Network directory of public-sector OSPOs: https://floss-pso.network/public-sector-ospos/
(queue task C-EU-floss-pso-network).

The page is a directory of ORGANISATIONS (Open Source Programme Offices of public bodies), not of software.
Its machine-readable form is one aggregated YAML file, https://floss-pso.network/all_public_sector_ospos.yaml
(source files: gitlab.eclipse.org/eclipse/plato/public-ospos, yamls/*.yml): per OSPO a name, country, creation
date, descriptions, policy URL and a `code` list of links.  The `code` links are what matters to track S; they are
of four kinds and each is treated in its own way (nothing is dropped: every link gets a line in seeds.json):

 - repository   (github.com/<org>/<repo>)        -> one listing, read with one GitHub API call;
 - github-org   (github.com/<org>)               -> expanded into one listing per public repository, exactly like
                                                    h_github_orgs.py does (same fields), unless the organisation
                                                    is already harvested under another catalogue id with the same
                                                    method (then it is only recorded as `covered_by`: no duplicate
                                                    listings), or the OSPO is outside Europe (US, INT: recorded as
                                                    `out-of-scope`, pass --all-countries to expand them too);
 - gitlab-group (gitlab.mim-libre.fr/<group>, gitlab.opencode.de/<group>) -> expanded through the anonymous
                                                    GitLab v4 API (group projects incl. subgroups; same fields as
                                                    h_gitlab_forges.py), unless the forge is already harvested;
 - instance / other (a whole forge, a documentation site) -> not expanded, only probed once for a public-project
                                                    count and recorded as a seed for h_gitlab_forges.py.

So the listings say "repository X belongs to a code space that the FLOSS-PSO directory lists for OSPO Y"; the
expansion (which repositories) is ours, made on the date of the run, and is marked as such in extra
(listed_as, listed_code_url, expansion method).  OSPOs without any code link produce no listing (see seeds.json).

Organisation level only: the YAML carries one contact e-mail per OSPO, which is never copied to any output.
Requests: 2 (page + YAML) + per GitHub organisation 1 + ceil(repos/100) (+1 GraphQL page per 100 forks, for the
parent of forks) + per GitLab group 2 x ceil(projects/100) + 1 per probed instance; capped at MAX_REQUESTS.
Everything is cached under raw/eu-floss-pso-ospos/ (re-run = offline; --refresh re-fetches)."""
import sys, os, re, glob, subprocess
os.environ.setdefault("HARVEST_DATE", "2026-12-27")
sys.path.insert(0, os.path.dirname(__file__))
from common import *

CID = "eu-floss-pso-ospos"
PAGE = "https://floss-pso.network/public-sector-ospos/"
YAML_URL = "https://floss-pso.network/all_public_sector_ospos.yaml"
SOURCE_REPO = "https://gitlab.eclipse.org/eclipse/plato/public-ospos"
MAX_REQUESTS = 600
GH_PACE = 2            # authenticated GitHub API (gh CLI), read-only
COUNTRY_FIX = {"EL": "GR", "UK": "GB"}
OUT_OF_SCOPE = {"US", "INT"}          # not Europe: recorded, not expanded (unless --all-countries)
_n = [0]


def count(host):
    _n[0] += 1
    if _n[0] > MAX_REQUESTS: raise RuntimeError("request cap %d reached" % MAX_REQUESTS)


def get(url, name, refresh, accept="text/html"):
    """Cached polite GET -> text ('' if unreadable; the failure is kept in seeds.json by the caller)."""
    cp = cache_path(CID, name)
    if refresh or not os.path.exists(cp):
        count(url)
        st, b = fetch(url, accept=accept, pace=5)
        if st != 200:
            print("unreadable", st, url, flush=True); return "", st
        with open(cp, "wb") as f: f.write(b)
    return open(cp, encoding="utf-8", errors="replace").read(), 200


def gh(path):
    count("api.github.com"); wait("api.github.com", GH_PACE)
    return gh_api(path)


def gh_fork_parents(org):
    """{full_name: parent html url} for the public forks of an organisation (GraphQL, 100 per request)."""
    q = ("query($org:String!,$after:String){organization(login:$org){repositories(first:100,isFork:true,privacy:PUBLIC,after:$after)"
         "{pageInfo{hasNextPage endCursor} nodes{nameWithOwner parent{url}}}}}")
    out, after = {}, None
    while True:
        count("api.github.com"); wait("api.github.com", GH_PACE)
        cmd = ["gh", "api", "graphql", "-f", "query=" + q, "-f", "org=" + org] + (["-f", "after=" + after] if after else [])
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
        if r.returncode != 0: raise RuntimeError(r.stderr.strip()[:200])
        d = json.loads(r.stdout)["data"]["organization"]["repositories"]
        for n in d["nodes"]:
            out[n["nameWithOwner"]] = {"parent": (n.get("parent") or {}).get("url"), "source": None}
        if not d["pageInfo"]["hasNextPage"]: return out
        after = d["pageInfo"]["endCursor"]


def github_org(org, refresh):
    """Cached {org, repos, parents} of one GitHub organisation (same shape as raw/github/<org>.json)."""
    cp = cache_path(CID, "github", org.lower() + ".json")
    if refresh or not os.path.exists(cp):
        info = gh("orgs/%s" % org)
        repos = gh("orgs/%s/repos?per_page=100&type=public" % org)
        _n[0] += max(0, (len(repos) - 1) // 100)          # --paginate made more than one request
        parents, perr = {}, None
        if any(r.get("fork") for r in repos):
            try: parents = gh_fork_parents(org)
            except Exception as e: perr = str(e)[:200]
        save_json(cp, {"org": {"login": info.get("login"), "name": info.get("name"), "type": info.get("type"), "blog": info.get("blog")},
                       "repos": repos, "parents": parents, "parents_error": perr, "fetched": DATE})
        print("github", org, len(repos), "repos,", sum(1 for r in repos if r.get("fork")), "forks", flush=True)
    return load_json(cp)


def github_row(r, oname, org, parents):
    """Same fields as h_github_orgs.org_rows."""
    topics = r.get("topics") or []
    cats, doms = map_codes("pc", topics)
    ex = example_cats(r["name"]); cats = sorted(set(cats) | set(ex)); doms = sorted(set(doms) | {c.split(".")[0] for c in cats})
    lic = (r.get("license") or {}).get("spdx_id")
    par = parents.get(r["full_name"], {})
    return dict(
        catalogue_entry_id=r["full_name"], catalogue_entry_url=r["html_url"], name_as_listed=r["name"],
        description_as_listed={"und": r["description"]} if r.get("description") else None,
        repo_url=r["html_url"], homepage=r.get("homepage") or None,
        licence_as_listed=lic if lic and lic != "NOASSERTION" else None,
        publisher_as_listed={"name": oname, "id": org},
        categories_as_listed=["topic:" + t for t in topics], taxonomy_categories=cats, taxonomy_domains=doms,
        metadata_format="own (GitHub repository)",
        status_as_listed=("archived" if r.get("archived") else "active") + ("/fork" if r.get("fork") else "") + ("/empty" if r.get("size") == 0 else ""),
        last_update_as_listed=r.get("pushed_at"),
        forked_from=par.get("source") or par.get("parent"), stars=r.get("stargazers_count"), language=r.get("language"),
        created=r.get("created_at"), raw_hash=sha({k: r.get(k) for k in ("full_name", "description", "pushed_at", "license", "archived", "topics")}),
    )


def gitlab_group(base, group, refresh):
    """Cached public projects of one GitLab group incl. subgroups (+ ids of the archived ones)."""
    host = urllib.parse.urlsplit(base).hostname
    cp = cache_path(CID, "gitlab", "%s__%s.json" % (host, group.lower().replace("/", "__")))
    if refresh or not os.path.exists(cp):
        def crawl(extra):
            out, page = [], 1
            while True:
                u = "%s/api/v4/groups/%s/projects?include_subgroups=true&visibility=public&per_page=100&page=%d&order_by=id&sort=asc%s" % (
                    base, urllib.parse.quote(group, safe=""), page, extra)
                count(u); st, b = fetch(u, pace=5, timeout=120)
                if st != 200: raise RuntimeError("HTTP %s %s" % (st, u))
                items = json.loads(b); out.extend(items)
                if len(items) < 100: return out
                page += 1
        allp = crawl(""); arch = crawl("&archived=true")
        save_json(cp, {"projects": allp, "archived_ids": [p["id"] for p in arch], "fetched": DATE})
        print("gitlab", host, group, len(allp), "projects,", len(arch), "archived", flush=True)
    return load_json(cp)


def gitlab_row(host, p, archived, gnames):
    """Same fields as h_gitlab_forges.row (publisher = top-level group)."""
    top = p["path_with_namespace"].split("/")[0]
    topics = p.get("topics") or p.get("tag_list") or []
    cats, doms = map_codes("pc", topics)
    ex = example_cats(p.get("name")); cats = sorted(set(cats) | set(ex)); doms = sorted(set(doms) | {c.split(".")[0] for c in cats})
    gname = gnames.get(top, top)
    return dict(
        catalogue_entry_id="%s:%s" % (host, p["id"]), catalogue_entry_url=p.get("web_url"),
        name_as_listed=p.get("name"), description_as_listed={"und": (p.get("description") or "").strip()} if p.get("description") else None,
        repo_url=p.get("web_url"), publisher_as_listed={"name": gname, "id": top},
        categories_as_listed=["topic:" + t for t in topics], taxonomy_categories=cats, taxonomy_domains=doms,
        metadata_format="own (GitLab project)",
        status_as_listed="archived" if archived else "active",
        last_update_as_listed=p.get("last_activity_at"),
        created=p.get("created_at"), path=p.get("path_with_namespace"), stars=p.get("star_count"), forks=p.get("forks_count"),
        raw_hash=sha({k: p.get(k) for k in ("id", "name", "description", "web_url", "last_activity_at", "topics")}),
    )


def already_harvested():
    """Code spaces already expanded by another harvester with the same method:
    {'github.com/<org>': catalogue_id, '<gitlab host>': catalogue_id}  (latest listings file per catalogue)."""
    latest = {}
    for f in sorted(glob.glob(os.path.join(SW, "listings-*.jsonl"))):
        m = re.match(r"listings-(.+)-(\d{4}-\d\d-\d\d)\.jsonl$", os.path.basename(f))
        if m and m.group(1) != CID: latest[m.group(1)] = f
    out = {}
    for cid, f in latest.items():
        for line in open(f, encoding="utf-8"):
            if '"own (GitHub repository)"' not in line and '"own (GitLab project)"' not in line: continue
            r = json.loads(line); k = r.get("repo_key") or ""
            if r.get("metadata_format") == "own (GitHub repository)" and k.startswith("github.com/"):
                out.setdefault("/".join(k.split("/")[:2]), cid)
            elif r.get("metadata_format") == "own (GitLab project)":
                out.setdefault(k.split("/")[0], cid)
    return out


def classify(url):
    """-> (kind, host, path) for one `code` link."""
    p = urllib.parse.urlsplit(url.strip())
    host = (p.hostname or "").lower(); segs = [s for s in p.path.split("/") if s]
    if host == "github.com":
        if len(segs) >= 3 and segs[0] == "orgs": return "github-org", host, segs[1]      # github.com/orgs/<org>/repositories
        if len(segs) == 1: return "github-org", host, segs[0]
        if len(segs) >= 2: return "repository", host, "/".join(segs[:2])
    if "gitlab" in host or host in ("code.schleswig-holstein.de",):
        if segs and segs[0] == "groups": segs = segs[1:]
        if not segs: return "instance", host, ""
        return "gitlab-group", host, "/".join(segs)
    if host == "opensource.unicc.org" and segs: return "gitlab-group", host, "/".join(segs)
    return "other", host, "/".join(segs)


def main(refresh=False, all_countries=False):
    import yaml
    page, st_page = get(PAGE, "index.html", refresh)
    txt, st = get(YAML_URL, "all_public_sector_ospos.yaml", refresh, accept="text/yaml, */*")
    if not txt:
        add_unreadable(YAML_URL, "HTTP %s" % st, "FLOSS-PSO directory of public-sector OSPOs (track S seed list)", "EU"); return
    clear_unreadable(YAML_URL)
    doc = yaml.safe_load(txt)
    ospos = []
    for src, entries in (doc or {}).items():
        for ourl, o in (entries or {}).items():
            ospos.append(dict(url=ourl, source_yaml=src, name=mask(o.get("name")), country=COUNTRY_FIX.get(str(o.get("country")), str(o.get("country"))),
                              country_as_listed=str(o.get("country")), created=str(o.get("created")) if o.get("created") else None,
                              floss_policy=o.get("floss_policy"), pso_id=o.get("pso_id"),
                              description=mask(o.get("description")), code=[str(c) for c in (o.get("code") or [])]))
    have = already_harvested()
    rows, seeds, seen_rows, failures = [], [], {}, []
    page_links = set(re.findall(r'href="([^"]+)"', page))

    def add(row, o, link, kind, method):
        k = row["catalogue_entry_id"]
        if k in seen_rows:                       # same repository reachable from two code links: keep one, note both
            seen_rows[k].setdefault("also_listed_code_urls", []).append(link); return
        row.update(country=o["country"], ospo=o["name"], ospo_url=o["url"], source_yaml=o["source_yaml"],
                   listed_code_url=link, listed_as=kind, expansion=method)
        seen_rows[k] = row; rows.append(row)

    for o in ospos:
        for link in o["code"]:
            kind, host, path = classify(link)
            s = dict(ospo=o["name"], ospo_url=o["url"], country=o["country"], code_url=link, kind=kind, host=host, path=path,
                     on_html_page=link in page_links if page else None)
            seeds.append(s)
            scope_ok = all_countries or o["country"] not in OUT_OF_SCOPE
            try:
                if kind == "repository":
                    cp = cache_path(CID, "github", "repo__" + path.lower().replace("/", "__") + ".json")
                    if refresh or not os.path.exists(cp): save_json(cp, gh("repos/" + path))
                    r = load_json(cp)
                    par = {r["full_name"]: {"parent": (r.get("parent") or {}).get("html_url"), "source": (r.get("source") or {}).get("html_url")}}
                    add(github_row(r, (r.get("organization") or r.get("owner") or {}).get("login"), r["owner"]["login"], par), o, link, kind,
                        "listed directly by the directory; repository facts from the GitHub REST API (gh, read-only)")
                    s.update(action="listed", repos=1)
                elif kind == "github-org":
                    cov = have.get(("github.com/" + path).lower())
                    if cov: s.update(action="covered", covered_by=cov); continue
                    if not scope_ok: s.update(action="out-of-scope (OSPO outside Europe; not expanded)"); continue
                    d = github_org(path, refresh)
                    for r in d["repos"]:
                        add(github_row(r, d["org"].get("name") or path, d["org"].get("login") or path, d["parents"]), o, link, kind,
                            "organisation listed by the directory; public repositories enumerated by us with the GitHub REST API (gh, read-only), fork parent from GraphQL")
                    s.update(action="expanded", repos=len(d["repos"]), forks=sum(1 for r in d["repos"] if r.get("fork")), parents_error=d.get("parents_error"))
                elif kind == "gitlab-group":
                    cov = have.get(host)
                    if cov: s.update(action="covered", covered_by=cov); continue
                    if not scope_ok or host == "opensource.unicc.org": s.update(action="out-of-scope (OSPO outside Europe; not expanded)"); continue
                    d = gitlab_group("https://" + host, path, refresh)
                    arch = set(d["archived_ids"])
                    # projects of personal (user) namespaces shared with the group are excluded (personal data)
                    projs = [p for p in d["projects"] if (p.get("namespace") or {}).get("kind") == "group"]
                    gnames = {p["namespace"]["full_path"]: p["namespace"]["name"] for p in projs if "/" not in p["namespace"]["full_path"]}
                    s["excluded_user_namespace_projects"] = len(d["projects"]) - len(projs)
                    for p in projs:
                        add(gitlab_row(host, p, p["id"] in arch, gnames), o, link, kind,
                            "group listed by the directory; public projects (incl. subgroups) enumerated by us with the anonymous GitLab v4 API")
                    s.update(action="expanded", repos=len(projs), archived=sum(1 for p in projs if p["id"] in arch))
                elif kind == "instance":
                    cov = have.get(host)
                    if cov: s.update(action="covered", covered_by=cov); continue
                    cp = cache_path(CID, "gitlab", "probe__%s.json" % host)
                    if refresh or not os.path.exists(cp):
                        u = "https://%s/api/v4/projects?visibility=public&per_page=100&order_by=id&sort=desc" % host
                        count(u); st, b = fetch(u, pace=5, timeout=60, retries=1)
                        try: n = len(json.loads(b)) if st == 200 else None
                        except Exception: n = None
                        save_json(cp, {"url": u, "status": st, "first_page_projects": n, "checked": DATE})
                    pr = load_json(cp)
                    s.update(action="not expanded (whole forge: seed for h_gitlab_forges.py)", api_status=pr["status"],
                             public_projects_first_page=pr["first_page_projects"])
                else:
                    s.update(action="not a forge link (kept as seed only)")
            except Exception as e:
                s.update(action="failed", error=str(e)[:200]); failures.append((link, str(e)[:200]))
                print("FAILED", link, e, flush=True)
                if "request cap" in str(e): break

    for link, err in failures:
        add_unreadable(link, err, "repositories of a code space listed by the FLOSS-PSO OSPO directory (track S)", "EU")
    summary = dict(catalogue_id=CID, date=DATE, source=YAML_URL, page=PAGE, page_status=st_page, source_repo=SOURCE_REPO,
                   method="deterministic parse of the published YAML; expansion by forge APIs (no LLM)",
                   ospos=len(ospos), ospos_with_code=sum(1 for o in ospos if o["code"]),
                   ospos_without_code=[{"name": o["name"], "url": o["url"], "country": o["country"]} for o in ospos if not o["code"]],
                   code_links=len(seeds), by_kind={k: sum(1 for s in seeds if s["kind"] == k) for k in sorted({s["kind"] for s in seeds})},
                   by_action={k: sum(1 for s in seeds if s.get("action", "").split(" (")[0] == k) for k in sorted({s.get("action", "").split(" (")[0] for s in seeds})},
                   links_missing_from_html_page=[s["code_url"] for s in seeds if s["on_html_page"] is False],
                   listings=len(rows), requests_this_run=_n[0],
                   ospos_list=[{k: v for k, v in o.items() if k != "description"} for o in ospos], seeds=seeds)
    save_json(cache_path(CID, "seeds.json"), summary)
    write_listings(CID, rows)
    print(json.dumps({k: v for k, v in summary.items() if k not in ("seeds", "ospos_list", "ospos_without_code")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main("--refresh" in sys.argv, "--all-countries" in sys.argv)
