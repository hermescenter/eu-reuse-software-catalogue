"""openMairie application catalogue (FR): http://www.openmairie.org/catalogue (www.openelec.org redirects there).

Plone site, plain HTML, no API: one list page (table Titre / Description / Catégories) + one page per
application.  The application pages carry a "Statut du projet" box (Pilote, Gouvernance, Statut), a box of
labelled links (Documentation, Forum, Démonstration, Téléchargement, Forge) and "Caractéristiques techniques"
(database, framework version).  The home page also lists applications that have no catalogue page, only a
link to their project on the old ADULLACT FusionForge (adullact.net/projects/<x>): kept as listings with
extra.listed_on = "home page only".

The sources live on gitlab.com/openmairie and on the ADULLACT forge, both harvested on their own
(fr-openmairie-gitlab, fr-adullact-forge): this harvester records the catalogue's view (name, description,
keywords, status) and points repo_url at the forge repository the page links to, so that build_software.py
joins the listing to the existing software record by repo_key; cross_ids names the forge listing when found.

Neutrality (AGENTS.md rule 4): the "Pilote" of a project is often a private company; its name is published
only when it reads as a public body, otherwise only extra.pilot_kind = "not a public body (name withheld)".

Usage: python3 h_fr_openmairie.py [--refresh]      (~40 requests, >= 5 s apart, cached in raw/fr-openmairie/)
"""
import sys, os, re, html, glob, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *

CID = "fr-openmairie"
BASE = "http://www.openmairie.org"
MAX_REQUESTS = 600
PUBLIC_BODY = re.compile(r"\b(ville|mairie|commune|communaut[ée]|m[ée]tropole|agglom[ée]ration|d[ée]partement|r[ée]gion|conseil|syndicat|minist[èe]re|centre de gestion|cdg\s?\d+|sictiam|adullact)\b", re.I)
_n = [0]

def text(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()

def get(url, name, refresh=False):
    """Cached GET of an HTML page -> str ('' when unreadable; the failure is recorded)."""
    p = cache_path(CID, name)
    if refresh or not os.path.exists(p) or os.path.getsize(p) == 0:
        if _n[0] >= MAX_REQUESTS: return ""
        _n[0] += 1
        st, b = fetch(url, accept="text/html", pace=max(PACE, 5))
        if st != 200:
            print("unreadable", st, url, flush=True)
            add_unreadable(url, "HTTP %s" % st, "openMairie catalogue page", "FR")
            return ""
        with open(p, "wb") as f: f.write(b)
    return open(p, encoding="utf-8", errors="replace").read()

def content(h):
    i = h.find('id="content"'); c = h[i:] if i >= 0 else h
    j = c.find('id="portal-footer"')
    return c[:j] if j > 0 else c

def forge_index():
    """repo_key -> (catalogue_id, entry_id, status) from the latest listings of the two forges already harvested."""
    idx = {}
    for cid in ("fr-openmairie-gitlab", "fr-adullact-forge"):
        files = sorted(glob.glob(os.path.join(SW, "listings-%s-*.jsonl" % cid)))
        if not files: continue
        for line in open(files[-1], encoding="utf-8"):
            r = json.loads(line)
            if r.get("repo_key"): idx[r["repo_key"]] = (cid, r["catalogue_entry_id"], r.get("status_as_listed"))
    return idx

def field(c, label):
    m = re.search(r"<p>\s*%s\s*:\s*(.*?)</p>" % label, c, re.S | re.I)
    return (text(m.group(1)) or None) if m else None

def labelled_links(c):
    out = {}
    for u, t in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', c, re.S):
        t = text(t).lower()
        if t in ("documentation", "forum", "démonstration", "téléchargement", "forge", "feuille de route", "application"):
            out.setdefault(t, html.unescape(u).strip())
    return out

def repo_from(c, slug):
    """-> (repo_url, legacy_forge_url).  repo_url: the 'Forge' link when it is a GitLab repository, else the first
    gitlab.com/openmairie/<app> link, else the project on the old ADULLACT FusionForge (adullact.net/projects/<x>,
    the same key Comptoir du Libre and SILL use).  FusionForge links that carry only a numeric group_id
    (frs/?group_id=N) would all normalise to one repo_key, so they are returned as legacy_forge_url only."""
    ll = labelled_links(c)
    hrefs = [html.unescape(u).strip() for u in re.findall(r'href="([^"]+)"', c)]
    cands = [ll.get("forge"), ll.get("application")] + [u for u in hrefs if re.match(r"https?://gitlab\.com/openmairie/[\w.-]+", u) and "-documentation" not in u]
    for u in cands:
        if u and re.match(r"https?://gitlab\.", u):
            k = norm_repo(u)
            if k and k.count("/") >= 2: return re.split(r"/-/", u)[0].rstrip("/"), None
    legacy = None
    for u in [ll.get("forge")] + hrefs:
        if not u or not re.match(r"https?://(www\.)?adullact\.net/", u): continue
        m = re.match(r"https?://(?:www\.)?adullact\.net/projects/([\w-]+)", u)
        if m: return "https://adullact.net/projects/" + m.group(1).lower(), None
        if "group_id=" in u and not legacy: legacy = re.sub(r"^http://", "https://", u)
    return None, legacy

def main(refresh=False):
    idx = forge_index()
    lh = get(BASE + "/catalogue", "catalogue.html", refresh)
    if not lh:
        print("list page unreadable: nothing written"); return
    entries = []
    for r in re.findall(r'<tr class="(?:odd|even)">(.*?)</tr>', lh, re.S):
        a = re.search(r'href="([^"]+)"\s+class="state-[^"]*">(.*?)</a>', r, re.S)
        if not a: continue
        tds = [text(t) for t in re.findall(r"<td>(.*?)</td>", r, re.S)]
        entries.append(dict(url=html.unescape(a.group(1)), name=text(a.group(2)),
                            desc=tds[1] if len(tds) > 2 else None,
                            tags=[t.strip() for t in tds[-1].split(",") if t.strip()] if len(tds) > 1 else []))
    rows, seen_keys, seen_names = [], set(), set()
    for e in entries:
        slug = e["url"].replace(BASE + "/catalogue/", "").split("/")[0]
        c = content(get(e["url"], slug + ".html", refresh))
        d = re.search(r'id="parent-fieldname-description">(.*?)</span>', c, re.S)
        desc = text(d.group(1)) if d else None
        if not desc or (e["desc"] and len(desc) < len(e["desc"].rstrip("."))): desc = desc or e["desc"]
        tags = [text(t) for t in re.findall(r'class="link-category"[^>]*>(.*?)</a>', c, re.S)] or e["tags"]
        ll = labelled_links(c)
        repo, legacy = repo_from(c, slug) if c else (None, None)
        key = norm_repo(repo) if repo else None
        hit = idx.get(key) if key else None
        pilot = field(c, "Pilot(?:e|age)")
        fw = field(c, "Version du Framework") or next((t.replace("Framework openMairie", "OM").replace(" ", "") for t in tags if t.startswith("Framework openMairie ")), None)
        ex = example_cats(e["name"])
        func = [t for t in tags if t != "Application" and not t.startswith("Framework openMairie") and norm_name(t) != norm_name(e["name"])]
        cats, doms = map_codes("openmairie", func)
        cats = sorted(set(cats) | set(ex)); doms = sorted(set(doms) | {x.split(".")[0] for x in cats})
        row = dict(
            catalogue_entry_id=slug, catalogue_entry_url=e["url"], name_as_listed=e["name"],
            description_as_listed={"fr": desc} if desc else None,
            repo_url=repo, homepage=e["url"],
            publisher_as_listed={"name": "openMairie", "id": "openmairie"},
            maintainer_as_listed={"name": pilot} if pilot and PUBLIC_BODY.search(pilot) else None,
            categories_as_listed=["keyword:" + t for t in tags],
            taxonomy_categories=cats, taxonomy_domains=doms,
            metadata_format="own (openMairie catalogue page)",
            version_as_listed=field(c, "Version courante"),
            status_as_listed=field(c, "Statut"),
            cross_ids={hit[0]: hit[1]} if hit else None,
            country="FR",
            governance=field(c, "Gouvernance"),
            pilot_kind=None if not pilot else ("public body" if PUBLIC_BODY.search(pilot) else "not a public body (name withheld)"),
            database=field(c, "Base de données"), framework_version=fw,
            documentation_url=ll.get("documentation"), demo_url=ll.get("démonstration"), forum_url=ll.get("forum"),
            download_url=ll.get("téléchargement"),
            page_kind="full project page" if 'id="collage"' in c else "short page",
            legacy_forge_url=legacy,
            documentation_repo=next(("https://" + k for k in idx if k.endswith("/openmairie/%s-documentation" % slug)), None),
            forge_listing_status=hit[2] if hit else None,
            repo_in_harvested_forge=bool(hit) if repo else None,
            listed_on="catalogue",
            raw_hash=sha(dict(e=e, desc=desc, tags=tags, repo=repo, statut=field(c, "Statut"))),
        )
        rows.append(row); seen_names.add(norm_name(e["name"]))
        if key: seen_keys.add(key)
    # applications named on the home page with only a link to the old ADULLACT forge (no catalogue page)
    hh = get(BASE + "/", "home.html", refresh)
    for u, t in re.findall(r'<a[^>]+href="(https?://(?:www\.)?adullact\.net/[^"]+)"[^>]*>(.*?)</a>', hh, re.S):
        u, name = html.unescape(u), text(t)
        m = re.search(r"/projects/([\w-]+)|group_id=(\d+)", u)
        if not m or not re.match(r"open\w+$", name): continue
        if norm_name(name) in seen_names or norm_name(name.split("_")[0]) in seen_names: continue
        seen_names.add(norm_name(name))
        eid = "home-" + (m.group(1) or "group-" + m.group(2))
        if any(r["catalogue_entry_id"] == eid for r in rows): continue
        u = re.sub(r"^http://", "https://", u)
        rows.append(dict(
            catalogue_entry_id=eid, catalogue_entry_url=BASE + "/", name_as_listed=name,
            repo_url=("https://adullact.net/projects/" + m.group(1).lower()) if m.group(1) else None,
            legacy_forge_url=None if m.group(1) else u, homepage=BASE + "/",
            publisher_as_listed={"name": "openMairie", "id": "openmairie"},
            metadata_format="own (openMairie home page link)", country="FR",
            listed_on="home page only", repo_in_harvested_forge=False if m.group(1) else None,
            raw_hash=sha(dict(u=u, name=name)),
        ))
    write_listings(CID, rows)
    cat = [r for r in rows if r.get("listed_on") == "catalogue"]
    print("catalogue pages %d | home-page-only %d | with repo %d | repo found in harvested forges %d | requests %d" % (
        len(cat), len(rows) - len(cat), sum(1 for r in rows if r.get("repo_url")), sum(1 for r in rows if r.get("cross_ids")), _n[0]))

if __name__ == "__main__":
    main("--refresh" in sys.argv)
