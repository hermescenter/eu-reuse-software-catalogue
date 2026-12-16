"""Public-sector GitLab forges: every public project (anonymous GitLab v4 API).
Projects in personal (user) namespaces are excluded (personal data). Publisher = top-level group name.
Archived flag from a second listing with ?archived=true. Topics kept as raw categories (free tags).
openCoDE projects come from mapping/data/opencode/projects.json (full inventory of 2026-12-12) plus a fresh
archived=true listing."""
import sys, os, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *

FORGES = [  # catalogue_id, base URL, country
    ("code-europa-eu", "https://code.europa.eu", "EU"),
    ("ee-koodivaramu", "https://koodivaramu.eesti.ee", "EE"),
    ("cz-code-gov-cz", "https://code.gov.cz", "CZ"),
    ("fr-adullact-forge", "https://gitlab.adullact.net", "FR"),
    ("bg-git-egov", "https://git.egov.bg", "BG"),
    ("it-puglia-oros-git", "https://oros-git.regione.puglia.it", "IT"),
    ("it-bz-fuss-gitlab", "https://gitlab.fuss.bz.it", "IT"),
    ("it-salerno-riuso", "https://riuso.comune.salerno.it", "IT"),
    ("it-consiglio-puglia-gitlab", "https://gitlab.consiglio.puglia.it", "IT"),
    ("gr-grnet-gitlab", "https://gitlab.grnet.gr", "GR"),
]
OPENCODE = ("de-opencode", "https://gitlab.opencode.de", "DE")

def topics_cats(topics):
    cats, doms = map_codes("pc", topics)   # some forges use publiccode.yml category codes as topics
    return cats, doms

def crawl(base, query, pace=5):
    out, page = [], "1"
    while page:
        u = "%s/api/v4/projects?per_page=100&page=%s&order_by=id&sort=asc%s" % (base, page, query)
        st, b = fetch(u, pace=pace, timeout=120, retries=6)
        if st != 200: raise RuntimeError("HTTP %s %s" % (st, u))
        items = json.loads(b)
        out.extend(items)
        page = str(int(page) + 1) if len(items) == 100 else None
    return out

def groups(base, pace=5):
    out, page = [], 1
    while True:
        st, b = fetch("%s/api/v4/groups?per_page=100&page=%d&top_level_only=true&all_available=true" % (base, page), pace=pace, retries=6)
        if st != 200: return out
        items = json.loads(b); out.extend(items)
        if len(items) < 100: return out
        page += 1

def row(cid, country, p, gname, archived):
    ns = p.get("namespace") or {}
    top = p["path_with_namespace"].split("/")[0]
    topics = p.get("topics") or p.get("tag_list") or []
    cats, doms = topics_cats(topics)
    ex = example_cats(p.get("name")); cats = sorted(set(cats) | set(ex)); doms = sorted(set(doms) | {c.split(".")[0] for c in cats})
    return dict(
        catalogue_entry_id=str(p["id"]), catalogue_entry_url=p.get("web_url"),
        name_as_listed=p.get("name"), description_as_listed={"und": (p.get("description") or "").strip()} if p.get("description") else None,
        repo_url=p.get("web_url"),
        publisher_as_listed={"name": gname.get(top, top), "id": top},
        categories_as_listed=["topic:" + t for t in topics], taxonomy_categories=cats, taxonomy_domains=doms,
        metadata_format="own (GitLab project)", metadata_file_url=None,
        status_as_listed="archived" if archived else "active",
        last_update_as_listed=p.get("last_activity_at"), country=country,
        created=p.get("created_at"), path=p.get("path_with_namespace"), stars=p.get("star_count"), forks=p.get("forks_count"),
        raw_hash=sha({k: p.get(k) for k in ("id", "name", "description", "web_url", "last_activity_at", "topics")}),
    )

def harvest(cid, base, country, refresh=False):
    cp = cache_path("gitlab", cid + ".json")
    if refresh or not os.path.exists(cp):
        try:
            allp = crawl(base, "&visibility=public")
            arch = crawl(base, "&visibility=public&archived=true")
            gr = groups(base)
        except Exception as e:
            print(cid, "FAILED", e, flush=True)
            add_unreadable(base + "/api/v4/projects", str(e)[:200], "full list of public projects (track S listing)", country)
            return
        clear_unreadable(base + "/api/v4/projects")
        save_json(cp, {"projects": allp, "archived_ids": [p["id"] for p in arch], "groups": {g["full_path"]: g["name"] for g in gr}})
    d = load_json(cp)
    arch = set(d["archived_ids"]); gname = d["groups"]
    rows, personal = [], 0
    for p in d["projects"]:
        if (p.get("namespace") or {}).get("kind") == "user": personal += 1; continue
        rows.append(row(cid, country, p, gname, p["id"] in arch))
    print(cid, "projects", len(d["projects"]), "personal excluded", personal)
    write_listings(cid, rows)

GROUPS = [  # gitlab.com groups of public bodies found by the URL review (#21, #26): one catalogue id per group
    ("fr-bordeaux-metropole-gitlab", "https://gitlab.com", "bordeaux-metropole-public", "FR"),
    ("fr-openmairie-gitlab", "https://gitlab.com", "openmairie", "FR"),
]

def harvest_group(cid, base, group, country, refresh=False):
    cp = cache_path("gitlab", cid + ".json")
    if refresh or not os.path.exists(cp):
        out, page = [], 1
        while True:
            u = "%s/api/v4/groups/%s/projects?per_page=100&page=%d&include_subgroups=true&with_shared=false" % (base, urllib.parse.quote(group, safe=""), page)
            st, b = fetch(u, pace=5, timeout=120, retries=4)
            if st != 200:
                add_unreadable(u, "HTTP %s" % st, "projects of the group (track S listing)", country); return
            items = json.loads(b); out.extend(items)
            if len(items) < 100: break
            page += 1
        save_json(cp, {"projects": out})
    d = load_json(cp)
    gname = {group: (d["projects"][0].get("namespace") or {}).get("name", group) if d["projects"] else group}
    rows = [row(cid, country, p, gname, p.get("archived")) for p in d["projects"]]
    for r in rows: r["extra"] = {"found_by": "url-review"}
    print(cid, "projects", len(rows), flush=True)
    write_listings(cid, rows)

def harvest_opencode(refresh=False):
    cid, base, country = OPENCODE
    projects = load_json(os.path.join(REPO, "mapping/data/opencode/projects.json"))
    gr = {g["full_path"]: g["name"] for g in load_json(os.path.join(REPO, "mapping/data/opencode/groups.json"))}
    cp = cache_path("gitlab", cid + "-archived.json")
    if refresh or not os.path.exists(cp):
        try: save_json(cp, [p["id"] for p in crawl(base, "&visibility=public&archived=true&simple=true", pace=6)])
        except Exception as e: print("opencode archived list failed", e); save_json(cp, [])
    arch = set(load_json(cp))
    rows = []
    for p in projects:
        r = row(cid, country, p, gr, p["id"] in arch); r["retrieved"] = "2026-12-12"
        rows.append(r)
    write_listings(cid, rows)

if __name__ == "__main__":
    only = [a for a in sys.argv[1:] if not a.startswith("--")]
    for cid, base, c in FORGES:
        if not only or cid in only: harvest(cid, base, c, "--refresh" in sys.argv)
    if not only or "de-opencode" in only: harvest_opencode("--refresh" in sys.argv)
    for cid, base, g, c in GROUPS:
        if not only or cid in only: harvest_group(cid, base, g, c, "--refresh" in sys.argv)
