"""Catalogue audit (stage `catalogue-audit`): how easy is each catalogue/source we harvested to crawl and keep up to date?

    python3 mapping/catalogue-audit/audit.py            # offline: audit.json + README.md from existing data
    python3 mapping/catalogue-audit/audit.py --probe    # network: light polite checks -> checks-<date>.json

Inputs (read only): mapping/software/listings-*.jsonl, repo-health.jsonl, diffs.jsonl, software.jsonl, unreadable.json,
raw/ caches (EU OSS Catalogue and openCoDE directory while their listings are still being written), harvest/*.py
(documented in profiles.py), mapping/data/access-checks/*.json, access-failures.jsonl, catalogues/catalogues.json,
mapping/data/deep-catalogues-*.json, mapping/taxonomy/sources/eu-oss-catalogue-facets-2026-12-12.json,
mapping/catalogue-audit/checks-*.json (latest), spdx-licenses.json.

Probe (network, read-only): robots.txt, sitemap, API endpoint/headers (pagination, rate-limit, updated-since
support), API documentation URL, contact-page discovery on the maintainer's website, publiccode.yml count per GitHub
organisation (GitHub code search through the authenticated gh CLI), SPDX licence list. >= 5 s between requests to the
same host; no requests to interoperable-europe.ec.europa.eu (its harvest runs at about one page per minute; the
Wayback Machine is used instead). A request refused from the datacenter (403/429/challenge) is retried once through
the residential route (`via-casa curl`) only to diagnose the block. Functional contact addresses found on contact
pages go only to /home/ubuntu/outreach-private/catalogue-contacts.jsonl (chmod 600), never to the repository.
"""
import collections, datetime, glob, html, json, os, re, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SW = os.path.join(ROOT, "mapping", "software")
sys.path.insert(0, HERE)
from profiles import CATALOGUES, GITHUB_ORGS, GITLAB_FORGES, FORGE_NOTES  # noqa: E402

TODAY = os.environ.get("AUDIT_DATE") or datetime.date.today().isoformat()
UA = "Mozilla/5.0 (X11; Linux x86_64) eu-reuse-software-catalogue/0.1 (+https://github.com/hermescenter/eu-reuse-software-catalogue)"
BOT_UA = "eu-reuse-software-catalogue/0.1 (+https://github.com/hermescenter/eu-reuse-software-catalogue)"
UA_BY_HOST = {"gitlab.adullact.net": BOT_UA}
PACE = 5.0
PRIVATE = "/home/ubuntu/outreach-private/catalogue-contacts.jsonl"
FORGEJO = [("nl-code-overheid", "https://code.overheid.nl", "Dutch government (Ministry of the Interior and Kingdom Relations)", "NL", ["nl"], "https://code.overheid.nl")]
SKIP_HOSTS = {"interoperable-europe.ec.europa.eu"}   # harvest in progress there: never add load

# ------------------------------------------------------------------ criteria and rubric
CRITERIA = [  # id, group, label, what 2 / 1 / 0 mean
    ("api", "access", "Machine-readable API", "documented, keyless read API", "API exists but needs a key or is undocumented/static only", "no API: HTML scraping or browser needed"),
    ("bulk", "access", "Bulk export", "complete dump in one or few files", "complete list only by paging or many detail requests", "no export"),
    ("pagination", "access", "Pagination and filters", "paged API with filters", "HTML pages only / limited filters", "no way to page through all entries"),
    ("rate_limits", "access", "Rate limits", "no throttling observed, or limits documented with standard headers", "workable but undocumented limits or throttling", "aggressive throttling (HTTP 429) blocks complete harvesting"),
    ("bot_access", "access", "Bot / WAF access", "readable by an identified crawler from a datacenter IP", "readable only with workarounds (other user-agent, residential IP)", "blocked from every route or only a headless browser passes"),
    ("server_rendered", "access", "Readable without JavaScript", "JSON or server-rendered HTML", "server-rendered but behind a JavaScript challenge", "client-side rendering only"),
    ("discovery", "access", "robots.txt and sitemap", "robots.txt allows the catalogue and a sitemap with lastmod exists", "one of the two", "neither"),
    ("incremental", "freshness", "Incremental updates", "change feed or documented updated-since filter", "records carry update dates (or sitemap lastmod) but no feed/filter", "no update information"),
    ("stable_ids", "freshness", "Stable identifiers", "stable id and a permanent page per entry", "id but no per-entry page", "no stable id"),
    ("std_metadata", "quality", "Standard metadata", "publiccode.yml / DCAT-AP / ADMS-AP / DOAP / schema.org exposed", "partly standard, or standard used internally but not exposed", "own format only"),
    ("repo_urls", "quality", "Repository URLs", ">= 90 % of entries link a repository and >= 95 % of links are publicly reachable", "partly", "few links or many dead/private links"),
    ("licences", "quality", "Licences (SPDX, consistent)", "declared as SPDX ids, consistent with the forge", "declared for part of the entries, or not SPDX", "mostly missing"),
    ("maintainer", "quality", "Maintainer organisation", "structured organisation field (with identifier)", "name only / partial", "missing"),
    ("categories", "quality", "Shared category vocabulary", ">= 60 % of entries mapped to a shared vocabulary", "15-59 %", "< 15 %"),
    ("multilingual", "quality", "Multilingual metadata", ">= 20 % of entries in two or more languages", "some", "none"),
    ("metadata_licence", "openness", "Open licence of the metadata", "explicit open licence verified", "stated as open, licence text not verified", "no licence statement found"),
    ("federation", "openness", "Federation with the EU OSS Catalogue", "source of the EU OSS Catalogue covering >= 50 % of its entries", "partial (small share, or indirectly through a federated catalogue)", "not federated"),
    ("contact", "openness", "Contact / feedback channel", "contact page found on the maintainer's website", "only a homepage or forge profile", "none found"),
]
CRIT = {c[0]: c for c in CRITERIA}
GROUPS = {"access": "Access for crawlers", "freshness": "Keeping copies up to date", "quality": "Metadata quality", "openness": "Openness and federation"}
BLOCKERS = {"api", "bulk", "bot_access", "rate_limits", "server_rendered"}
DATA_KEY = {"repo_urls", "licences", "std_metadata", "incremental"}

RECS = {  # criterion -> (title, action, benefit); {n}-style placeholders filled from the finding's numbers
    "api": ("Offer a documented, keyless read-only API", "Publish the data behind the catalogue pages as JSON through a documented read-only API (OpenAPI description), without registration for read access.",
            "Public bodies, national and EU aggregators and researchers can reuse the catalogue without scraping, and your servers see fewer, lighter requests."),
    "api_key": ("Make read access to the API keyless", "Keep API keys for write access or very high volumes, but let anyone read the public catalogue data without registration.",
                "Removes the main barrier for reuse by other administrations and for federation, at no cost in control over the data."),
    "bulk": ("Publish a complete bulk export", "Provide a complete export (JSON, CSV or JSON-LD) at a stable URL, regenerated at least daily, ideally also on the national open-data portal.",
             "One download replaces thousands of requests: easier mirroring, archiving, analysis and federation, and less load on the catalogue."),
    "pagination": ("Add pagination and filters to the API", "Support paging (cursor or page/size) and filters such as organisation, category and last-modified date.",
                   "Clients can fetch exactly what they need and resume interrupted harvests."),
    "rate_limits": ("Document rate limits and allow polite crawlers", "Publish the limits, send standard RateLimit / Retry-After headers and allow identified research crawlers at least about one request per second (or offer the bulk export instead).",
                    "Harvesting the whole catalogue takes minutes instead of hours, and well-behaved clients can adapt automatically."),
    "rate_limits_doc": ("Document the rate limits", "State the limits in the API documentation and send standard RateLimit / Retry-After headers.",
                        "Clients can pace themselves automatically instead of guessing, and nobody gets blocked by surprise."),
    "bot_access": ("Let identified, polite crawlers through", "Exempt the API/export paths from the bot challenge, or allow clients that identify themselves, read only and pace their requests; keep challenges for abusive patterns.",
                   "Public catalogues stay reusable by other administrations' tools, researchers and federation services, which usually run from datacenter IPs."),
    "server_rendered": ("Make content readable without JavaScript", "Serve entry pages as server-rendered HTML (or link a JSON alternative) so they can be read without a browser.",
                        "Search engines, archives, accessibility tools and harvesters can read every entry."),
    "discovery": ("Publish robots.txt and a sitemap with lastmod", "Allow the catalogue paths in robots.txt and list every entry page in a sitemap with lastmod dates.",
                  "Crawlers discover new and changed entries without walking the whole catalogue."),
    "incremental": ("Add a change feed or an updated-since filter", "Offer an Atom/RSS or JSON change feed, or an `updated_since` filter on the API, and expose a last-modified date per entry.",
                    "Aggregators fetch only what changed, keeping copies current with a fraction of the requests."),
    "stable_ids": ("Give every entry a stable identifier and page", "Assign a persistent identifier to every entry and a permanent URL that never changes when the entry is edited.",
                   "Entries can be cited, linked and de-duplicated across catalogues."),
    "std_metadata": ("Expose a standard metadata format", "Expose each entry as publiccode.yml (and the catalogue as DCAT-AP / ADMS-AP or schema.org SoftwareSourceCode), alongside your own format.",
                     "The EU OSS Catalogue and other national catalogues can harvest your entries without custom parsers."),
    "std_metadata_org": ("Add publiccode.yml to reusable repositories", "Add a publiccode.yml file to each repository meant for reuse (description, licence, maintainer, publiccode.yml categories, languages).",
                         "Your software becomes discoverable in national catalogues and the EU OSS Catalogue automatically."),
    "repo_urls": ("Check repository links and fix dead or private ones", "Run a periodic link check on repository URLs; fix moved links, mark archived projects and remove or flag private/dead ones.",
                  "Users and public buyers can always inspect the code; broken links undermine trust in the catalogue."),
    "licences": ("Declare licences as SPDX identifiers, consistent with the code", "Record every licence as an SPDX identifier or expression and check it against the LICENSE file in the repository.",
                 "Buyers and reusers can check licence compatibility automatically; mismatches are found early."),
    "licences_forge": ("Add a recognised LICENSE file to every repository", "Add a standard LICENSE file (SPDX licence) to repositories that have none, so the forge detects it.",
                       "Code without a detectable licence cannot be safely reused by other administrations."),
    "maintainer": ("Add a structured maintainer organisation", "Give every entry a maintaining-organisation field with an identifier (national organisation register, Wikidata or similar).",
                   "Reusers know whom to ask, and catalogues can be joined by organisation."),
    "categories": ("Classify entries with a shared vocabulary", "Add publiccode.yml categories (or another shared vocabulary) next to your own categories or tags.",
                   "Entries become comparable across catalogues and searchable by function in the EU OSS Catalogue."),
    "multilingual": ("Add an English description next to the original", "Offer at least an English short description alongside the original language (publiccode.yml supports several languages).",
                     "Administrations in other countries can find and evaluate the software."),
    "metadata_licence": ("State an open licence for the catalogue metadata", "Publish an explicit open licence (e.g. CC0, CC BY 4.0 or the national open licence) for the catalogue metadata.",
                         "Others may legally copy, federate and republish the catalogue data."),
    "federation": ("Federate with the EU OSS Catalogue", "Register the catalogue (or its publiccode.yml feed) as a source of the EU Open Source Solutions Catalogue.",
                   "Your entries reach administrations across the EU without extra work."),
    "federation_org": ("Get your repositories into a federated catalogue", "List reusable repositories in the national catalogue that feeds the EU OSS Catalogue (usually by adding publiccode.yml).",
                       "Your software reaches administrations across the EU without extra work."),
    "contact": ("Add a visible contact or feedback channel", "Link a contact page, issue tracker or functional address for questions and corrections about catalogue data.",
                "Users and harvesters can report errors, which keeps the catalogue accurate."),
}

# ------------------------------------------------------------------ helpers
def jl(path):
    out = []
    try:
        with open(path, encoding="utf-8") as f:
            for ln in f:
                try:
                    out.append(json.loads(ln))
                except ValueError:
                    pass   # partial line: another process may be writing
    except OSError:
        pass
    return out

def load(path, default=None):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return default

def norm_repo(url):
    if not url or not isinstance(url, str): return None
    u = url.strip()
    if u.startswith("git@"): u = "https://" + u[4:].replace(":", "/", 1)
    m = re.match(r"^(?:git\+)?[a-z]+://([^/?#]+)([^?#]*)", u, re.I)
    if not m: return None
    host = m[1].lower().split("@")[-1].split(":")[0].removeprefix("www.")
    path = re.split(r"/-/|/(?:tree|blob|src|releases|wiki|issues|commits)/", m[2])[0]
    path = re.sub(r"(\.git)?/*$", "", path, flags=re.I)
    if host in ("github.com", "bitbucket.org", "codeberg.org"): path = "/" + "/".join([s for s in path.split("/") if s][:2])
    return (host + path).lower().rstrip("/")

SCOPE_TXT = {"gone": "gone (not found or no DNS)", "blocked_everywhere": "not readable as a git repository from any route (not a git URL, TLS, timeout or refused)", "auth-required": "require a login (not public)",
             "datacenter_blocked": "refused from datacenter IPs only", "unknown": "unknown"}

def pct(a, b): return round(100.0 * a / b, 1) if b else 0.0
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
def mask(s): return EMAIL.sub("[email removed]", s) if isinstance(s, str) else s

# ------------------------------------------------------------------ registry of audited catalogues
def registry():
    cat = {}
    recs = {}
    for f in [os.path.join(ROOT, "catalogues", "catalogues.json")] + sorted(glob.glob(os.path.join(ROOT, "mapping", "data", "deep-catalogues-*.json"))):
        d = load(f, [])
        for x in (d.get("catalogues", []) if isinstance(d, dict) else d) or []:
            if isinstance(x, dict) and x.get("id"): recs.setdefault(x["id"], dict(x, _file=os.path.relpath(f, ROOT)))
    for cid, org, mnt, cc, langs, site in GITHUB_ORGS:
        r = recs.get(cid, {})
        cat[cid] = dict(id=cid, name=f"{org} on GitHub", maintainer=mnt, country=cc, langs=langs,
                        kind="forge-org", platform="github", url=f"https://github.com/{org}", site=site, org=org, probe_hosts=[], facts={})
    for cid, base, mnt, cc, langs, site in GITLAB_FORGES:
        r = recs.get(cid, {})
        cat[cid] = dict(id=cid, name=r.get("name") or base.split("//")[1], maintainer=mnt, country=cc, langs=langs, kind="forge", platform="gitlab",
                        url=base, site=site, base=base, probe_hosts=[base], facts={})
    for cid, base, mnt, cc, langs, site in FORGEJO:
        r = recs.get(cid, {})
        cat[cid] = dict(id=cid, name=r.get("name") or "code.overheid.nl", maintainer=mnt, country=cc, langs=langs, kind="forge", platform="forgejo",
                        url=base, site=site, base=base, probe_hosts=[base], facts={})
    for cid, p in CATALOGUES.items():
        cat[cid] = dict(p, id=cid, platform="own", facts=dict(p["facts"]))
    for cid, c in cat.items():
        c["record"] = recs.get(cid) or recs.get({"es-ctt-github": "es-ctt"}.get(cid, ""), {})
    return cat

# ------------------------------------------------------------------ probe (network)
_locks, _last, _glock = {}, {}, threading.Lock()
REQUESTS = []

def http(url, accept="*/*", limit=3_000_000, residential_check=True):
    host = urllib.parse.urlsplit(url).hostname or ""
    if host in SKIP_HOSTS: raise RuntimeError("host skipped")
    with _glock: lk = _locks.setdefault(host, threading.Lock())
    with lk:
        t = _last.get(host, 0) + PACE - time.time()
        if t > 0: time.sleep(t)
        hdrs = {"User-Agent": UA_BY_HOST.get(host, UA), "Accept": accept}
        st, body, h, final = 0, b"", {}, url
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=hdrs), timeout=30) as r:
                st, body, h, final = r.status, r.read(limit), {k.lower(): v for k, v in r.headers.items()}, r.geturl()
        except urllib.error.HTTPError as e:
            st, h = e.code, {k.lower(): v for k, v in (e.headers or {}).items()}
            try: body = e.read(200_000)
            except Exception: body = b""
        except Exception as e:
            st, body = 0, str(e)[:200].encode()
        _last[host] = time.time()
    txt = body.decode("utf-8", "replace")
    challenge = bool(re.search(r"Just a moment|cf-chl|challenge-platform|Anubis|<title>Sorry|captcha", txt[:20000], re.I))
    rec = {"url": url, "status": st, "final_url": final if final != url else None, "content_type": h.get("content-type"), "bytes": len(body),
           "headers": {k: v for k, v in h.items() if re.match(r"(x-)?ratelimit|retry-after|x-total|x-next-page|x-per-page|link$|last-modified|etag|x-robots-tag", k)},
           "challenge": challenge or None, "checked": TODAY}
    if residential_check and (st in (403, 429, 503) or challenge):
        try:
            out = subprocess.run(["via-casa", "curl", "-s", "-o", "/dev/null", "-m", "30", "-A", UA, "-w", "%{http_code}", url], capture_output=True, text=True, timeout=45).stdout.strip()
            rec["residential_status"] = int(out) if out.isdigit() else None
        except Exception:
            rec["residential_status"] = None
    REQUESTS.append(rec)
    return rec, txt

CONTACT_RX = re.compile(r"contact|kontakt|contatt|contacto|contato|yhteyst|ota-yhteytta|επικοινων|контакт|kapcsolat|kontaktai|kontakti|neem-contact|contactez", re.I)
NOT_CONTACT = re.compile(r"/(blog|news|nieuws|actualit|uutiset|nyheter|press|events?)/|github\.com/", re.I)
FUNCTIONAL = re.compile(r"^(info|contact|contacts|contatti|kontakt|kontakti|support|helpdesk|servicedesk|service|opensource|open-source|oss|ospo|secretariat|secretariaat|secretaria|segreteria|kirjaamo|registry|registratur|registrator|posta|post|mail|office|digital|digitaal|digg|info\.\w+|contact\.\w+|communication|comunicazione|press|redactie|webmaster|developers|dev|team|hello|hallo|ciao|bonjour|kansliet|registrar|epost|e-post|poczta|kancelaria|podatelna|urad)$", re.I)

def find_contact(site, given=None):
    """Return {contact_page, method, status} and private functional addresses (never stored in the repo)."""
    addrs = []
    if given:
        host = urllib.parse.urlsplit(given).hostname
        if host in SKIP_HOSTS:
            try:
                with urllib.request.urlopen(urllib.request.Request("https://archive.org/wayback/available?url=" + urllib.parse.quote(given), headers={"User-Agent": UA}), timeout=30) as r:
                    snap = (json.load(r).get("archived_snapshots") or {}).get("closest") or {}
                REQUESTS.append({"url": "https://archive.org/wayback/available?url=" + given, "status": 200, "checked": TODAY, "note": "Wayback availability (host not contacted)"})
                return {"contact_page": given, "method": "given; verified through the Wayback Machine (host not contacted during its harvest)", "status": int(snap.get("status") or 0) or None,
                        "wayback": snap.get("url")}, addrs
            except Exception as e:
                return {"contact_page": given, "method": "given; not verified", "status": None, "error": str(e)[:100]}, addrs
        rec, txt = http(given, accept="text/html")
        addrs += functional(txt, given)
        if rec["status"] == 200: return {"contact_page": rec.get("final_url") or given, "method": "given, verified", "status": 200}, addrs
    if not site: return {"contact_page": None, "method": "no website", "status": None}, addrs
    rec, txt = http(site, accept="text/html")
    if rec["status"] != 200:
        return {"contact_page": None, "homepage": site, "method": f"homepage HTTP {rec['status']}", "status": rec["status"], "challenge": rec.get("challenge")}, addrs
    base = rec.get("final_url") or site
    cands = []
    for m in re.finditer(r'<a\b[^>]*href="([^"#]+)"[^>]*>(.*?)</a>', txt, re.S | re.I):
        href, label = html.unescape(m[1]), re.sub(r"<[^>]+>", " ", m[2])
        if href.startswith(("mailto:", "tel:", "javascript:")): continue
        if (CONTACT_RX.search(href) or CONTACT_RX.search(label)) and not NOT_CONTACT.search(href):
            u = urllib.parse.urljoin(base, href)
            if urllib.parse.urlsplit(u).scheme in ("http", "https") and u not in cands: cands.append(u)
    cands.sort(key=lambda u: (0 if re.search(r"contact|kontakt|contatt|yhteyst|επικοινων|контакт", u, re.I) else 1, len(u)))
    addrs += functional(txt, site)
    for u in cands[:2]:
        r2, t2 = http(u, accept="text/html")
        addrs += functional(t2, u)
        if r2["status"] == 200:
            return {"contact_page": r2.get("final_url") or u, "method": "link found on the maintainer's homepage, verified", "status": 200}, addrs
    return {"contact_page": None, "homepage": base, "method": "no contact link found on the homepage" if not cands else "contact links did not answer 200", "status": None}, addrs

def functional(txt, page):
    out = []
    for m in set(EMAIL.findall(re.sub(r"\s*\[(?:at|AT)\]\s*", "@", txt[:500_000]))):
        local = m.split("@")[0]
        if FUNCTIONAL.match(local) and not re.search(r"\.(png|jpg|svg|gif|webp)$", m, re.I):
            out.append({"address": m, "found_on": page})
    return out

def probe_robots(base):
    host = urllib.parse.urlsplit(base).scheme + "://" + urllib.parse.urlsplit(base).netloc
    rec, txt = http(host + "/robots.txt", accept="text/plain")
    out = {"robots_url": host + "/robots.txt", "robots_status": rec["status"], "sitemaps_declared": [], "disallow_all": False, "disallow": []}
    if rec["status"] == 200 and "<html" not in txt[:500].lower():
        ua, groups = None, collections.defaultdict(list)
        for ln in txt.splitlines():
            ln = ln.split("#")[0].strip()
            if ":" not in ln: continue
            k, v = [x.strip() for x in ln.split(":", 1)]
            if k.lower() == "user-agent": ua = v
            elif k.lower() == "disallow" and v: groups[ua].append(v)
            elif k.lower() == "sitemap": out["sitemaps_declared"].append(v)
        out["disallow"] = groups.get("*", [])[:25]
        out["disallow_all"] = "/" in groups.get("*", [])
    else:
        out["robots_status"] = rec["status"] if rec["status"] != 200 else "200 (HTML, not a robots file)"
    sm = (out["sitemaps_declared"] or [host + "/sitemap.xml"])[0]
    r2, t2 = http(sm, accept="application/xml")
    locs = len(re.findall(r"<loc>", t2)) if r2["status"] == 200 else 0
    out.update(sitemap_url=sm, sitemap_status=r2["status"], sitemap_locs=locs, sitemap_lastmod=len(re.findall(r"<lastmod>", t2)) if locs else 0,
               sitemap_index=bool(re.search(r"<sitemapindex", t2[:2000])) if locs else False)
    return out

def probe_forge(c):
    base = c["base"]
    out = {}
    if c["platform"] == "gitlab":
        since = (datetime.date.fromisoformat(TODAY) - datetime.timedelta(days=30)).isoformat()
        rec, txt = http(f"{base}/api/v4/projects?per_page=1&last_activity_after={since}T00:00:00Z", accept="application/json")
        ok = rec["status"] == 200 and txt.lstrip().startswith("[")
        out["api_incremental"] = {"url": rec["url"], "status": rec["status"], "json": ok, "headers": rec["headers"], "challenge": rec.get("challenge"),
                                  "residential_status": rec.get("residential_status")}
    else:
        rec, txt = http(f"{base}/api/v1/repos/search?limit=1&sort=updated", accept="application/json")
        out["api_incremental"] = {"url": rec["url"], "status": rec["status"], "json": rec["status"] == 200, "headers": rec["headers"]}
        r2, _ = http(f"{base}/api/swagger", accept="text/html")
        out["api_docs"] = {"url": r2["url"], "status": r2["status"]}
    return out

def gh_publiccode(org):
    time.sleep(7)  # code search: 10 requests/minute
    r = subprocess.run(["gh", "api", "-X", "GET", "search/code", "-f", f"q=filename:publiccode.yml org:{org}", "-f", "per_page=100", "--jq", "[.total_count, [.items[].repository.full_name]]"],
                       capture_output=True, text=True, timeout=120)
    if r.returncode:
        r2 = subprocess.run(["gh", "api", "-X", "GET", "search/code", "-f", f"q=filename:publiccode.yml user:{org}", "--jq", "[.total_count, [.items[].repository.full_name]]"],
                            capture_output=True, text=True, timeout=120)
        r = r2 if not r2.returncode else r
    if r.returncode: return {"error": r.stderr.strip()[:200], "checked": TODAY}
    tot, repos = json.loads(r.stdout)
    return {"files": tot, "repos": len(set(repos)), "method": "GitHub code search filename:publiccode.yml (default branches of indexed, non-fork repositories; a lower bound)", "checked": TODAY}

def probe_contacts():
    """Re-run only the contact-page discovery and merge it into the latest checks file."""
    cat = registry()
    p = sorted(glob.glob(os.path.join(HERE, "checks-*.json")))[-1]
    d = load(p)
    priv = []
    def one(cid):
        ct, addrs = find_contact(cat[cid].get("site"), cat[cid].get("contact_page"))
        d["by_catalogue"].setdefault(cid, {})["contact"] = ct
        priv.extend({"catalogue_id": cid, "maintainer": cat[cid]["maintainer"], "address": a["address"], "found_on": a["found_on"], "kind": "functional (organisation)",
                     "collected": TODAY, "legal_basis_note": "public functional address; see docs/OUTREACH-PLAN.md before any use"} for a in addrs)
    with ThreadPoolExecutor(12) as ex:
        list(ex.map(one, sorted(cat)))
    save_private(priv)
    d["requests"] += [{k: mask(v) for k, v in r.items()} for r in REQUESTS]
    d["contacts_rechecked"] = TODAY
    json.dump(d, open(p, "w"), ensure_ascii=False, indent=1)
    print("contacts re-checked:", sum(1 for c in d["by_catalogue"].values() if (c.get("contact") or {}).get("contact_page")), "found")

def save_private(priv):
    if not priv: return
    os.makedirs(os.path.dirname(PRIVATE), mode=0o700, exist_ok=True)
    seen, rows = set(), []
    for p in priv + jl(PRIVATE):
        k = (p["catalogue_id"], p["address"].lower())
        if k not in seen: seen.add(k); rows.append(p)
    with open(PRIVATE, "w") as f:
        for p in rows: f.write(json.dumps(p, ensure_ascii=False) + "\n")
    os.chmod(PRIVATE, 0o600)

def probe():
    cat = registry()
    only = sys.argv[sys.argv.index("--only") + 1].split(",") if "--only" in sys.argv else None
    if only:   # probe only these sources and merge into the latest checks file (new sources, #38)
        cat = {k: v for k, v in cat.items() if k in only}
    res = {cid: {} for cid in cat}

    def one(cid):
        c, r = cat[cid], res[cid]
        try:
            if c.get("wayback_only"):
                r["robots"] = wayback_robots(c["url"])
            for b in c.get("probe_hosts") or []:
                r.setdefault("robots_all", []).append(probe_robots(b))
            if c["kind"] == "forge":
                r.update(probe_forge(c))
            if c.get("api_doc"):
                rec, _ = http(c["api_doc"], accept="text/html")
                r["api_docs"] = {"url": c["api_doc"], "status": rec["status"]}
            ct, addrs = find_contact(c.get("site"), c.get("contact_page"))
            r["contact"] = ct
            r["_private"] = addrs
        except Exception as e:
            r["error"] = str(e)[:200]
    with ThreadPoolExecutor(12) as ex:
        list(ex.map(one, sorted(cat)))
    for cid, c in sorted(cat.items()):
        if c["kind"] == "forge-org":
            res[cid]["publiccode"] = gh_publiccode(c["org"])
            print("publiccode", cid, res[cid]["publiccode"], flush=True)
    # SPDX licence list (ids, incl. deprecated) for the licence check
    rec, txt = ({"status": 0}, None) if only else http("https://raw.githubusercontent.com/spdx/license-list-data/main/json/licenses.json", accept="application/json", limit=20_000_000)
    if rec["status"] == 200:
        d = json.loads(txt)
        json.dump({"source": "https://github.com/spdx/license-list-data (json/licenses.json)", "version": d.get("licenseListVersion"), "retrieved": TODAY,
                   "ids": sorted(l["licenseId"] for l in d["licenses"]), "deprecated": sorted(l["licenseId"] for l in d["licenses"] if l.get("isDeprecatedLicenseId"))},
                  open(os.path.join(HERE, "spdx-licenses.json"), "w"), indent=0)
    # private functional addresses: outside the repository only
    priv = []
    for cid in sorted(res):
        for a in res[cid].pop("_private", []) or []:
            priv.append({"catalogue_id": cid, "maintainer": cat[cid]["maintainer"], "address": a["address"], "found_on": a["found_on"], "kind": "functional (organisation)", "collected": TODAY,
                         "legal_basis_note": "public functional address; see docs/OUTREACH-PLAN.md before any use"})
    if priv:
        os.makedirs(os.path.dirname(PRIVATE), mode=0o700, exist_ok=True)
        seen, rows = set(), []
        for p in jl(PRIVATE) + priv:
            k = (p["catalogue_id"], p["address"].lower())
            if k not in seen: seen.add(k); rows.append(p)
        with open(PRIVATE, "w") as f:
            for p in rows: f.write(json.dumps(p, ensure_ascii=False) + "\n")
        os.chmod(PRIVATE, 0o600)
    for cid in res:   # public file: never addresses
        res[cid]["contact_functional_address_found"] = any(p["catalogue_id"] == cid for p in priv) or None
    out = {"generated": TODAY, "method": "audit.py --probe: polite read-only checks, >= 5 s per host; residential route only to diagnose refusals",
           "by_catalogue": res, "requests": [{k: mask(v) for k, v in r.items()} for r in REQUESTS]}
    p = os.path.join(HERE, f"checks-{TODAY}.json")
    if only:
        prev = sorted(glob.glob(os.path.join(HERE, "checks-*.json")))
        if prev:
            old = json.load(open(prev[-1]))
            old["by_catalogue"].update(res); old["requests"] = old.get("requests", []) + out["requests"]
            old["method"] = old.get("method", out["method"]) + "; partial re-probe on %s with --only %s" % (TODAY, ",".join(only))
            out = old
    json.dump(out, open(p, "w"), ensure_ascii=False, indent=1)
    print("wrote", p, len(REQUESTS), "requests;", len(priv), "functional addresses kept privately")

def wayback_robots(url):
    host = urllib.parse.urlsplit(url).netloc
    try:
        q = "https://archive.org/wayback/available?url=" + urllib.parse.quote(host + "/robots.txt")
        with urllib.request.urlopen(urllib.request.Request(q, headers={"User-Agent": UA}), timeout=30) as r:
            snap = (json.load(r).get("archived_snapshots") or {}).get("closest") or {}
        REQUESTS.append({"url": q, "status": 200, "checked": TODAY, "note": "Wayback availability (host not contacted)"})
        if not snap.get("url"): return {"robots_status": None, "note": "no Wayback snapshot"}
        raw = snap["url"].replace("/http", "id_/http", 1) if "id_/" not in snap["url"] else snap["url"]
        raw = re.sub(r"/web/(\d+)/", r"/web/\1id_/", snap["url"])
        rec, txt = http(raw, accept="text/plain", residential_check=False)
        dis = [ln.split(":", 1)[1].strip() for ln in txt.splitlines() if ln.lower().startswith("disallow:")]
        sms = [ln.split(":", 1)[1].strip() for ln in txt.splitlines() if ln.lower().startswith("sitemap:")]
        return {"robots_url": "https://" + host + "/robots.txt", "robots_status": f"snapshot {snap.get('timestamp')} (Wayback)", "wayback": snap["url"],
                "disallow": dis[:25], "sitemaps_declared": sms, "disallow_all": "/" in dis, "note": "host not contacted during its harvest"}
    except Exception as e:
        return {"robots_status": None, "error": str(e)[:150]}

# ------------------------------------------------------------------ offline audit
def latest_listings():
    best = {}
    for f in glob.glob(os.path.join(SW, "listings-*.jsonl")):
        m = re.match(r"listings-(.+)-(\d{4}-\d{2}-\d{2})\.jsonl$", os.path.basename(f))
        if m and (m[1] not in best or m[2] > best[m[1]][0]): best[m[1]] = (m[2], f)
    return best

def raw_eu_oss():
    rows = []
    for f in sorted(glob.glob(os.path.join(SW, "raw", "eu-oss", "sol", "*.json"))):
        d = load(f) or {}
        v = lambda k: (d.get(k) or {}).get("values") or []
        L = lambda k: (d.get(k) or {}).get("links") or []
        s = os.path.basename(f)[:-5]
        rows.append({"catalogue_entry_id": s, "catalogue_entry_url": "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions/" + s,
                     "repo_url": (L("oss-git-url") or [None])[0], "licence_as_listed": (v("oss-license") or [None])[0], "categories_as_listed": v("oss-categories"),
                     "taxonomy_categories": v("oss-categories"), "publisher_as_listed": None, "last_update_as_listed": (v("oss-release-date") or [None])[0],
                     "description_as_listed": {"und": 1} if v("oss__description") else None, "metadata_format": "publiccode.yml (harvested)", "_valid": d.get("_valid")})
    return rows

def raw_opencode_dir():
    rows, d = [], os.path.join(SW, "raw", "opencode-dir")
    for slug in load(os.path.join(d, "slugs.json"), []) or []:
        pid = slug.rsplit("-", 1)[1]
        p = load(os.path.join(d, f"p{pid}.json"), {}) or {}
        rows.append({"catalogue_entry_id": slug, "catalogue_entry_url": "https://software.opencode.de/de/" + slug, "repo_url": p.get("web_url"),
                     "licence_as_listed": ((p.get("license") or {}).get("key") or "").upper() or None, "publisher_as_listed": (p.get("namespace") or {}).get("name"),
                     "categories_as_listed": p.get("topics") or [], "taxonomy_categories": [], "last_update_as_listed": p.get("last_activity_at"),
                     "description_as_listed": {"und": 1} if p.get("description") else None,
                     "metadata_format": "publiccode.yml" if os.path.exists(os.path.join(d, f"pc{pid}.yml")) else ("GitLab project" if p.get("id") else "unreadable"),
                     "_api_status": p.get("_error")})
    return rows

SPDX_EXTRA = {"NOASSERTION", "NONE"}
def spdx_ok(lic, ids):
    if not lic or not isinstance(lic, str): return None
    toks = [t for t in re.split(r"\s+(?:AND|OR|WITH)\s+|[()]", lic.strip()) if t.strip()]
    return all(t.strip() in ids or t.strip().startswith("LicenseRef-") or t.strip().rstrip("+") in ids for t in toks) if toks else None

def lfam(x):
    x = str(x or "").strip().lower()
    return re.sub(r"(-only|-or-later|\+)$", "", x)

def fact(score, evidence, url=None, date=None, source=None, **kw):
    return dict(score=score, evidence=evidence, url=url, date=date or TODAY, source=source, **kw)

def audit():
    cat = registry()
    best = latest_listings()
    health = jl(os.path.join(SW, "repo-health.jsonl"))
    h_by_key = {h["key"]: h for h in health if h.get("key")}
    h_by_cat = collections.defaultdict(list)
    for h in health:
        for c in h.get("catalogues") or []: h_by_cat[c].append(h)
    diffs = jl(os.path.join(SW, "diffs.jsonl"))
    dcount = collections.defaultdict(collections.Counter)
    for d in diffs:
        for side in ("a", "b"):
            v = d.get(side)
            if isinstance(v, str) and ":" in v and not v.startswith(("forge:", "repo-health")):
                dcount[v.split(":", 1)[0]][(d.get("type"), d.get("field"), d.get("comparison"))] += 1
    sw = jl(os.path.join(SW, "software.jsonl"))
    lid2cats = {}
    for s in sw:
        for l in s.get("listing_ids") or []: lid2cats[l] = set(s.get("catalogues") or [])
    spdx = load(os.path.join(HERE, "spdx-licenses.json"), {}) or {}
    ids = set(spdx.get("ids") or []) | SPDX_EXTRA
    dep = set(spdx.get("deprecated") or [])
    chk_files = sorted(glob.glob(os.path.join(HERE, "checks-*.json")))
    checks = load(chk_files[-1], {}) if chk_files else {}
    chk_name = os.path.relpath(chk_files[-1], ROOT) if chk_files else None
    bych = (checks or {}).get("by_catalogue", {})
    facets = (load(os.path.join(ROOT, "mapping", "taxonomy", "sources", "eu-oss-catalogue-facets-2026-12-12.json"), {}) or {}).get("facets", {}).get("Source catalogues", {})
    FED = {"IT - Developers Italia": ["it-developers-italia"], "DE - Open Code": ["de-opencode", "de-opencode-softwareverzeichnis"], "EU - Code Europa EU": ["code-europa-eu"],
           "SE - Offentligkod.se": ["se-offentligkod"], "FR - Awesome CodeGouvFr": ["fr-code-gouv"], "NL - Developer Overheid": ["nl-oss-register"],
           "CY - Dept. of IT Services": ["cy-gov-cy"], "PT - ARTE": ["pt-ama"]}
    fed_src = {cid: (k, v) for k, v in facets.items() for cid in FED.get(k, [])}
    fed_full = {"it-developers-italia", "de-opencode", "code-europa-eu", "se-offentligkod", "nl-oss-register"}
    unread = load(os.path.join(SW, "unreadable.json"), []) or []
    af = jl(os.path.join(ROOT, "mapping", "data", "access-failures.jsonl"))
    FACET_SRC = "mapping/taxonomy/sources/eu-oss-catalogue-facets-2026-12-12.json"

    out = []
    for cid, c in sorted(cat.items()):
        F = {}
        for k, v in (c.get("facts") or {}).items(): F[k] = fact(*v)
        for k, v in (FORGE_NOTES.get(cid) or {}).items(): F[k] = fact(*v)
        ch = bych.get(cid, {})
        partial = None
        if cid in best:
            date, path = best[cid]
            rows = jl(path); src_rows = os.path.relpath(path, ROOT)
        elif cid == "eu-oss-catalogue":
            rows = raw_eu_oss(); date = TODAY; src_rows = "mapping/software/raw/eu-oss/sol/*.json (harvest cache)"
            partial = f"listing harvest in progress: {len(rows)} solution pages read so far (about 1,286 listed)"
        elif cid == "de-opencode-softwareverzeichnis":
            rows = raw_opencode_dir(); date = TODAY; src_rows = "mapping/software/raw/opencode-dir/ (harvest cache)"
            partial = f"listing harvest in progress: {len(rows)} directory entries enumerated"
        else:
            rows, date, src_rows = [], None, None
        n = len(rows)
        kind, plat = c["kind"], c["platform"]
        m = {"listings": n, "listings_file": src_rows}
        # --- repository URLs and reachability
        with_repo = [r for r in rows if r.get("repo_url")]
        keys = {norm_repo(r.get("repo_url")) for r in with_repo} - {None}
        hrows = [h_by_key[k] for k in keys if k in h_by_key] or h_by_cat.get(cid, [])
        sc = collections.Counter(h.get("scope") for h in hrows)
        checked = sum(v for k, v in sc.items() if k not in (None, "unknown"))
        m.update(repo_url_pct=pct(len(with_repo), n), repos_distinct=len(keys), repos_checked=checked, repo_scope=dict(sc),
                 repos_archived=sum(1 for h in hrows if h.get("archived")), repo_ok_pct=pct(sc.get("ok", 0), checked))
        if n:
            bad = {k: v for k, v in sc.items() if k not in ("ok", None, "unknown")}
            ev = (f"{m['repo_url_pct']:.0f} % of {n:,} entries link a repository; of {checked:,} distinct repositories checked, {m['repo_ok_pct']:.0f} % are publicly reachable"
                  + (f" ({', '.join(f'{v} {SCOPE_TXT.get(k, k)}' for k, v in sorted(bad.items(), key=lambda x: -x[1]))})" if bad else "")
                  + (f"; {m['repos_archived']} archived" if m["repos_archived"] else "")
                  + (f"; {len(keys) - checked:,} not checked yet" if len(keys) - checked > 0 else "") + ".")
            multi = sum(1 for r in with_repo if re.search(r"[,\s]", str(r["repo_url"]).strip()))
            orgurl = sum(1 for r in with_repo if re.fullmatch(r"https?://(www\.)?(github\.com|gitlab\.com)/[^/]+/?", str(r["repo_url"]).strip()))
            if multi: ev += f" {multi} repository fields hold several URLs in one value."
            if orgurl: ev += f" {orgurl} point to an organisation page instead of a repository."
            s = 2 if m["repo_url_pct"] >= 90 and m["repo_ok_pct"] >= 95 else 1 if m["repo_url_pct"] >= 50 and m["repo_ok_pct"] >= 80 else 0
            if checked == 0: s = 1 if m["repo_url_pct"] >= 50 else 0
            F["repo_urls"] = fact(s, ev, c["url"], TODAY, f"{src_rows}; mapping/software/repo-health.jsonl", gone=sc.get("gone", 0), auth_or_blocked=sc.get("auth-required", 0) + sc.get("blocked_everywhere", 0), dc_blocked=sc.get("datacenter_blocked", 0))
            if cid == "de-opencode-softwareverzeichnis":
                e404 = sum(1 for r in rows if r.get("_api_status") == 404)
                if e404: F["repo_urls"]["evidence"] += f" {e404} directory entries point to GitLab projects that the public API answers with 404."
        # --- licences
        decl = [r.get("licence_as_listed") for r in rows if r.get("licence_as_listed")]
        sp = [spdx_ok(x, ids) for x in decl]
        n_sp = sum(1 for x in sp if x)
        n_dep = sum(1 for x in decl if any(t.strip() in dep for t in re.split(r"\s+(?:AND|OR|WITH)\s+|[()]", x)))
        det = [h for h in hrows if h.get("licence_detected")]
        det_ok = [h for h in det if not str(h["licence_detected"]).startswith("NOASSERTION")]
        cmp_, mism = 0, 0
        for r in rows:
            h = h_by_key.get(norm_repo(r.get("repo_url")))
            if not h or not r.get("licence_as_listed") or not h.get("licence_detected") or str(h["licence_detected"]).startswith("NOASSERTION"): continue
            if not spdx_ok(r["licence_as_listed"], ids): continue
            cmp_ += 1
            if lfam(h["licence_detected"]) not in [lfam(t) for t in re.split(r"\s+(?:AND|OR|WITH)\s+|[()]", r["licence_as_listed"]) if t.strip()]: mism += 1
        m.update(licence_declared_pct=pct(len(decl), n), licence_spdx_pct=pct(n_sp, len(decl)), licence_deprecated_ids=n_dep,
                 licence_detected_pct=pct(len(det_ok), checked or len(det)), licence_compared=cmp_, licence_mismatch=mism,
                 licence_conflict_diffs=dcount[cid].get(("conflict", "licence", "different"), 0))
        if n:
            if kind == "forge" and not det and not decl:
                F["licences"] = fact(None, "Not measured yet: the forge API listing carries no licence and the repository-health run has not read licences for this forge.", c["url"], TODAY, "mapping/software/repo-health.jsonl")
            elif kind in ("forge", "forge-org"):
                cov = max(m["licence_declared_pct"], m["licence_detected_pct"] if det else 0)
                s = 2 if cov >= 80 else 1 if cov >= 40 else 0
                noas = sum(1 for h in det if str(h["licence_detected"]).startswith("NOASSERTION"))
                ev = (f"A licence is detected by the forge for {cov:.0f} % of repositories" + (f" ({len(det_ok):,} of {checked:,} checked)" if det else f" ({len(decl):,} of {n:,})")
                      + (f"; {noas} {'has' if noas == 1 else 'have'} a licence file the forge does not recognise" if noas else "") + ".")
            else:
                s = 2 if m["licence_declared_pct"] >= 90 and m["licence_spdx_pct"] >= 90 and (not cmp_ or mism / cmp_ <= 0.05) else 1 if m["licence_declared_pct"] >= 50 else 0
                ev = (f"Licence declared for {m['licence_declared_pct']:.0f} % of {n:,} entries; {m['licence_spdx_pct']:.0f} % of declared values are valid SPDX identifiers/expressions"
                      + (f" ({n_dep} use deprecated SPDX ids)" if n_dep else "")
                      + (f"; {mism} of {cmp_} comparable entries differ from the licence detected in the repository" if cmp_ else "") + ".")
            if "licences" not in F:
                F["licences"] = fact(s, ev, c["url"], TODAY, f"{src_rows}; mapping/software/repo-health.jsonl; spdx-licenses.json", mismatches=mism)
        # --- maintainer
        pub = [r for r in rows if (r.get("publisher_as_listed") or r.get("maintainer_as_listed"))]
        m["maintainer_pct"] = pct(len(pub), n)
        if n:
            if kind == "forge-org":
                F["maintainer"] = fact(2, "Organisation account: every repository belongs to the organisation.", c["url"], TODAY, src_rows)
            elif kind == "forge":
                F["maintainer"] = fact(1 if m["maintainer_pct"] >= 50 else 0, f"Publisher = top-level group name for {m['maintainer_pct']:.0f} % of projects; no organisation identifier.", c["url"], TODAY, src_rows)
            else:
                idd = sum(1 for r in pub if isinstance(r.get("publisher_as_listed"), dict) and re.match(r"https?://", str(r["publisher_as_listed"].get("id") or "")))
                s = 2 if m["maintainer_pct"] >= 90 and idd >= 0.5 * len(pub) else 1 if m["maintainer_pct"] >= 50 else 0
                F["maintainer"] = fact(s, f"Maintaining/publishing organisation present for {m['maintainer_pct']:.0f} % of entries" + (f"; {pct(idd, len(pub)):.0f} % with an organisation identifier URI" if pub else "") + ".", c["url"], TODAY, src_rows)
        # --- categories
        tax = sum(1 for r in rows if r.get("taxonomy_categories"))
        raw = sum(1 for r in rows if r.get("categories_as_listed"))
        m.update(categories_shared_pct=pct(tax, n), categories_any_pct=pct(raw, n))
        if n:
            s = 2 if m["categories_shared_pct"] >= 60 else 1 if m["categories_shared_pct"] >= 15 else 0
            F["categories"] = fact(s, f"{m['categories_shared_pct']:.0f} % of entries map to the shared taxonomy (publiccode.yml categories or a crosswalked vocabulary); {m['categories_any_pct']:.0f} % carry any category or tag.", c["url"], TODAY, f"{src_rows}; mapping/taxonomy/taxonomy.json")
        # --- multilingual
        if n and kind not in ("forge", "forge-org") and cid != "eu-oss-catalogue":
            ml = sum(1 for r in rows if len([k for k, v in (r.get("description_as_listed") or {}).items() if v]) > 1)
            langs = collections.Counter(k for r in rows for k, v in (r.get("description_as_listed") or {}).items() if v)
            m["multilingual_pct"] = pct(ml, n)
            s = 2 if m["multilingual_pct"] >= 20 else 1 if ml else 0
            F["multilingual"] = fact(s, f"{m['multilingual_pct']:.0f} % of entries have descriptions in two or more languages (languages seen: {', '.join(f'{k} {v}' for k, v in langs.most_common(4)) or 'none'}).", c["url"], TODAY, src_rows)
        elif kind in ("forge", "forge-org"):
            F["multilingual"] = fact(None, "Forge metadata has a single description field; multilingual descriptions belong in publiccode.yml (see standard metadata).", c["url"], TODAY, None)
        # --- stable ids
        if n:
            if kind in ("forge", "forge-org"):
                F["stable_ids"] = fact(2, "Repository/project ids and URLs (renames redirect).", c["url"], TODAY, src_rows)
            else:
                per = sum(1 for r in rows if r.get("catalogue_entry_url") and "#" not in r["catalogue_entry_url"] and "?q=" not in r["catalogue_entry_url"])
                has_id = sum(1 for r in rows if r.get("catalogue_entry_id"))
                s = 2 if pct(per, n) >= 90 else 1 if pct(has_id, n) >= 90 else 0
                F["stable_ids"] = fact(s, f"{pct(has_id, n):.0f} % of entries have an identifier; {pct(per, n):.0f} % have their own page URL" + ("" if s == 2 else " (others are reachable only through a search query or the bulk file)") + ".", c["url"], TODAY, src_rows)
        # --- incremental
        upd = pct(sum(1 for r in rows if r.get("last_update_as_listed")), n)
        m["last_update_pct"] = upd
        rob = (ch.get("robots_all") or [ch.get("robots") or {}])
        lastmod = max([x.get("sitemap_lastmod") or 0 for x in rob if (x.get("sitemap_locs") or 0) >= 0.5 * max(n, 1)] or [0])
        if "incremental" not in F:
            if plat == "gitlab":
                ai = ch.get("api_incremental") or {}
                if ai.get("json"):
                    F["incremental"] = fact(2, "The API accepts last_activity_after (only projects changed since a date) - verified.", ai.get("url"), ch and checks.get("generated"), chk_name)
                else:
                    F["incremental"] = fact(1 if upd >= 90 else 0, f"Projects carry last_activity_at; the last_activity_after filter could not be verified (HTTP {ai.get('status')}).", ai.get("url") or c["url"], checks.get("generated") if ai else TODAY, chk_name or src_rows)
            elif plat == "forgejo":
                F["incremental"] = fact(1, "Repositories carry an updated date and can be sorted by update (sort=updated); no updated-since filter or change feed.", c["url"] + "/api/v1/repos/search?sort=updated", TODAY, "mapping/software/harvest/h_code_overheid_nl.py")
            elif plat == "github":
                F["incremental"] = fact(1, "The GitHub API lists repositories sorted by update/push date; there is no change feed or updated-since filter for an organisation's repositories.", c["url"], TODAY, "GitHub REST API (platform)")
            else:
                s = 1 if (upd >= 90 or lastmod) else 0
                F["incremental"] = fact(s, (f"{upd:.0f} % of entries carry a last-update date" if n else "No entries read") + (f"; the sitemap has {lastmod:,} lastmod dates" if lastmod else "") + "; no change feed or updated-since filter found.", c["url"], TODAY, f"{src_rows or ''}; {chk_name or ''}".strip("; "))
        # --- standard metadata (forges and GitHub organisations)
        if "std_metadata" not in F:
            pc = ch.get("publiccode") or {}
            pcl = sum(1 for r in rows if str(r.get("metadata_format", "")).startswith("publiccode"))
            if plat == "github" and "repos" in pc:
                share = pct(pc["repos"], n)
                F["std_metadata"] = fact(2 if share >= 50 else 1 if pc["repos"] else 0, (f"publiccode.yml found in at least {pc['repos']} of {n} repositories ({share:.0f} %, GitHub code search, lower bound)." if pc["repos"] else f"GitHub code search found no publiccode.yml in the {n} repositories."), f"https://github.com/search?q=org%3A{c['org']}+path%3Apubliccode.yml&type=code", pc.get("checked"), chk_name, publiccode_repos=pc["repos"])
            elif cid == "de-opencode-softwareverzeichnis":
                F["std_metadata"] = fact(2 if pct(pcl, n) >= 50 else 1, f"{pcl} of {n} directory entries have a publiccode.yml in their GitLab project ({pct(pcl, n):.0f} %).", c["url"], TODAY, src_rows)
            elif kind == "forge" and cid in fed_src:
                k, v = fed_src[cid]
                F["std_metadata"] = fact(2 if pct(v, n) >= 50 else 1, f"At least {v:,} projects publish a valid publiccode.yml (solutions harvested from source '{k}' by the EU OSS Catalogue), i.e. {pct(v, n):.0f} % of {n:,} public projects.", "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions", "2026-12-12", FACET_SRC)
            elif kind == "forge":
                F["std_metadata"] = fact(None, "Forge project metadata (GitLab/Forgejo API); publiccode.yml presence not measured (anonymous file search is not available).", c["url"], TODAY, src_rows)
            else:
                F["std_metadata"] = fact(1 if pcl else 0, f"{pcl} entries with publiccode.yml." if pcl else "Own format only.", c["url"], TODAY, src_rows)
        # --- access defaults for forges / GitHub organisations
        if plat == "github":
            for k_ in ("api", "bulk", "pagination", "rate_limits", "bot_access", "server_rendered", "incremental", "stable_ids"):
                F[k_] = fact(None, "Platform-level (GitHub): " + {"api": "documented REST/GraphQL APIs, anonymous 60 requests/hour.", "bulk": "no export; paged API.",
                             "pagination": "paged API with Link headers.", "rate_limits": "documented limits with X-RateLimit headers; no throttling observed.",
                             "bot_access": "readable through the API from a datacenter IP.", "server_rendered": "API.", "stable_ids": "repository ids and URLs; renames redirect.",
                             "incremental": "repositories can be sorted by push/update date; no change feed per organisation."}[k_] + " Not under the organisation's control, so not scored.",
                             "https://docs.github.com/en/rest", TODAY, "platform")
            F.setdefault("api", fact(2, "GitHub REST and GraphQL APIs (documented; anonymous 60 requests/hour, more with a free token).", "https://docs.github.com/en/rest", TODAY, "platform"))
            F.setdefault("bulk", fact(1, "No export; the full repository list needs the paged API (100 per page).", c["url"], TODAY, "platform"))
            F.setdefault("pagination", fact(2, "Paged API with Link headers.", "https://docs.github.com/en/rest", TODAY, "platform"))
            F.setdefault("rate_limits", fact(2, "Documented limits with X-RateLimit headers; no throttling observed.", "https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api", TODAY, "platform"))
            F.setdefault("bot_access", fact(2, "Readable through the API from a datacenter IP.", c["url"], TODAY, "mapping/software/harvest/h_github_orgs.py"))
            F.setdefault("server_rendered", fact(2, "API.", c["url"], TODAY, "platform"))
            F.setdefault("discovery", fact(None, "Platform-level (github.com); not under the organisation's control.", None, TODAY, None))
            F.setdefault("metadata_licence", fact(None, "Repository metadata on a commercial platform; licences are per repository.", None, TODAY, None))
        elif kind == "forge":
            ai = ch.get("api_incremental") or {}
            hd = ai.get("headers") or {}
            if "api" not in F:
                if ai and ai.get("status") != 200:
                    F["api"] = fact(0 if ai.get("status") in (401, 403, 0) else 1, f"Anonymous API answered HTTP {ai.get('status')}" + (f" (residential route: HTTP {ai.get('residential_status')})" if ai.get("residential_status") else "") + ".", ai.get("url"), checks.get("generated"), chk_name)
                else:
                    F["api"] = fact(2, f"Anonymous {'GitLab v4' if plat == 'gitlab' else 'Forgejo v1'} API (documented by the forge software); read in full on {date or TODAY}.", c["base"] + ("/api/v4/projects" if plat == "gitlab" else "/api/v1/repos/search"), date or TODAY, "mapping/software/harvest/h_gitlab_forges.py" if plat == "gitlab" else "mapping/software/harvest/h_code_overheid_nl.py")
            F.setdefault("bulk", fact(1, "No export; the full project list needs the paged API.", c["url"], TODAY, "forge API"))
            F.setdefault("pagination", fact(2, "Paged API" + (f" with {', '.join(sorted(k for k in hd if k.startswith(('x-total', 'x-next', 'link'))))} headers" if hd else "") + ".", ai.get("url") or c["url"], checks.get("generated") or TODAY, chk_name or "forge API"))
            if "rate_limits" not in F:
                rl = [k for k in hd if "ratelimit" in k]
                F["rate_limits"] = fact(2 if rl else 1, ("Rate-limit headers sent (" + ", ".join(rl) + ")" if rl else "No throttling observed at one request every 5 s, but no rate-limit headers or documented instance limits") + ".", ai.get("url") or c["url"], checks.get("generated") or TODAY, chk_name or "harvest")
            F.setdefault("bot_access", fact(2, "API readable from a datacenter IP with an identified client.", c["url"], TODAY, "mapping/software/harvest/h_gitlab_forges.py"))
            F.setdefault("server_rendered", fact(2, "API.", c["url"], TODAY, "forge API"))
            F.setdefault("metadata_licence", fact(None, "Forge project metadata; licences are per repository.", None, TODAY, None))
            if n == 0 and cid in ("it-salerno-riuso", "it-consiglio-puglia-gitlab"):
                F["repo_urls"] = fact(0, "The anonymous API lists no public projects in groups (0 listings on 2026-12-13); public reuse is not visible to clients.", c["base"] + "/api/v4/projects", "2026-12-13", "mapping/software/harvest/h_gitlab_forges.py")
        # --- discovery (robots / sitemap)
        if "discovery" not in F:
            robs = ch.get("robots_all") or ([ch["robots"]] if ch.get("robots") else [])
            if robs:
                ok_r = [x for x in robs if (x.get("robots_status") == 200 or str(x.get("robots_status", "")).startswith("snapshot")) and not x.get("disallow_all")]
                sm = [x for x in robs if x.get("sitemap_locs")]
                sml = [x for x in sm if x.get("sitemap_lastmod")]
                s = 2 if ok_r and sml else 1 if ok_r or sm else 0
                if s == 2 and any(x.get("disallow_all") for x in robs): s = 1
                parts = []
                for x in robs:
                    parts.append(f"{x.get('robots_url')}: {x.get('robots_status')}" + (" (disallows /)" if x.get("disallow_all") else "")
                                 + (f"; sitemap {x.get('sitemap_url')}: {x.get('sitemap_status')}, {x.get('sitemap_locs', 0):,} URLs, {x.get('sitemap_lastmod', 0):,} lastmod" if x.get("sitemap_url") else "")
                                 + (f"; disallows {', '.join(x['disallow'][:4])}" if x.get("disallow") and not x.get("disallow_all") else ""))
                F["discovery"] = fact(s, " | ".join(parts) + ".", robs[0].get("robots_url"), checks.get("generated"), chk_name)
            else:
                F["discovery"] = fact(None, "Not checked.", None, TODAY, None)
        # --- metadata licence (catalogues)
        if "metadata_licence" not in F:
            rl = str((c.get("record") or {}).get("catalogue_licence") or "n/v")
            if re.search(r"open data|etalab|cc0|cc[- ]by|licence ouverte|open", rl, re.I):
                F["metadata_licence"] = fact(1, f"Our catalogue record (consulted {(c.get('record') or {}).get('consulted', 'n/v')}) states '{rl}'; the licence text for the metadata was not verified.", c["url"], (c.get("record") or {}).get("consulted"), (c.get("record") or {}).get("_file"))
            else:
                F["metadata_licence"] = fact(0, f"No licence for the catalogue metadata found (our record: '{rl}', consulted {(c.get('record') or {}).get('consulted', 'n/v')}).", c["url"], (c.get("record") or {}).get("consulted"), (c.get("record") or {}).get("_file"))
        # --- federation
        if "federation" not in F:
            if cid in fed_src:
                k, v = fed_src[cid]
                base_n = n or 1
                share = v / base_n
                F["federation"] = fact(2 if share >= 0.5 else 1, f"Source '{k}' of the EU OSS Catalogue with {v:,} solution{'' if v == 1 else 's'} ({pct(v, base_n):.0f} % of the {n:,} entries we read here).", "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions", "2026-12-12", FACET_SRC)
            else:
                ind = [r for r in rows if lid2cats.get(r.get("listing_id")) and (lid2cats[r["listing_id"]] & fed_full) - {cid}]
                sh = pct(len(ind), n)
                F["federation"] = fact(1 if sh >= 50 else 0, ("Not among the source catalogues of the EU OSS Catalogue (facet of 2026-12-12)" + (f"; {sh:.0f} % of its entries are also listed in a federated catalogue." if n else "."))
                                       , "https://interoperable-europe.ec.europa.eu/eu-oss-catalogue/solutions", "2026-12-12", FACET_SRC + "; mapping/software/software.jsonl")
        # --- contact
        ct = ch.get("contact") or {}
        cp = ct.get("contact_page") or c.get("contact_page")
        if ct.get("contact_page") and (ct.get("status") == 200 or "Wayback" in str(ct.get("method"))):
            F["contact"] = fact(2, f"Contact page: {ct['contact_page']} ({ct.get('method')}).", ct["contact_page"], checks.get("generated"), chk_name)
            contact_page = ct["contact_page"]
        elif ct:
            fb = ct.get("homepage") or c.get("site") or c["url"]
            meth = re.sub(r"homepage HTTP 0", "the homepage did not answer our request (timeout or connection error)", str(ct.get("method")))
            meth = re.sub(r"homepage HTTP (403|404)", r"the homepage answered HTTP \1 to our request", meth)
            F["contact"] = fact(1 if (ct.get("homepage") or plat == "github") else 0, f"No contact page found ({meth}); fallback: {fb if plat != 'github' else c['url']}.", fb, checks.get("generated"), chk_name)
            contact_page = fb if plat != "github" else (ct.get("homepage") or c["url"])
        else:
            F["contact"] = fact(None, "Not checked yet (run audit.py --probe).", None, TODAY, None)
            contact_page = cp or c.get("site")
        # --- access failures on this catalogue's hosts (extra evidence)
        hosts = {urllib.parse.urlsplit(u).hostname for u in [c["url"], c.get("base") or ""] + (c.get("probe_hosts") or []) if u}
        afs = [x for x in af if x.get("host") in hosts and x.get("status") != "resolved"]
        unr = [x for x in unread if urllib.parse.urlsplit(x.get("url", "")).hostname in hosts]
        # --- scores
        crit = {}
        for cr in CRITERIA:
            f = F.get(cr[0]) or fact(None, "Not measured.", None, TODAY, None)
            crit[cr[0]] = f
        appl = [v["score"] for v in crit.values() if v["score"] is not None]
        score = round(100 * sum(appl) / (2 * len(appl))) if appl else None
        groups = {}
        for g in GROUPS:
            gs = [crit[k]["score"] for k, *_ in CRITERIA if CRIT[k][1] == g and crit[k]["score"] is not None]
            groups[g] = round(100 * sum(gs) / (2 * len(gs))) if gs else None
        recs = recommendations(cid, c, crit, m)
        findings = [{"criterion": k, "score": v["score"], "text": v["evidence"], "url": v.get("url"), "date": v.get("date"), "source": v.get("source")}
                    for k, v in crit.items() if v["score"] is not None and v["score"] < 2]
        for x in (c.get("extra_findings") or []):
            findings.append({"criterion": x[0], "score": None, "text": x[1], "url": x[2], "date": x[3], "source": x[4]})
        for x in afs[:5]:
            findings.append({"criterion": "bot_access", "score": None, "text": f"Open access failure on {x.get('host')}: {'; '.join(x.get('reasons') or [])[:200]} (scope {x.get('access_scope')}).", "url": x.get("url"), "date": TODAY, "source": "mapping/data/access-failures.jsonl"})
        out.append({
            "id": cid, "name": c["name"], "maintainer": c["maintainer"], "country": c["country"], "kind": kind, "platform": plat, "url": c["url"],
            "languages": c.get("langs") or [], "contact_page": mask(contact_page), "contact_method": ct.get("method"),
            "score": score, "band": None if score is None else ("good" if score >= 75 else "fair" if score >= 50 else "needs work"),
            "group_scores": groups, "criteria": crit, "metrics": m, "findings": findings, "recommendations": recs,
            "partial": partial, "harvest_date": date, "unreadable": [{"url": x.get("url"), "reason": x.get("reason"), "checked": x.get("checked")} for x in unr],
        })
    return out

PRIO_ORDER = ["bot_access", "api", "rate_limits", "bulk", "server_rendered", "incremental", "std_metadata", "licences", "repo_urls", "stable_ids", "pagination",
              "metadata_licence", "federation", "categories", "maintainer", "discovery", "contact", "multilingual"]

def recommendations(cid, c, crit, m):
    out = []
    for k in PRIO_ORDER:
        f = crit.get(k)
        if not f or f["score"] is None or f["score"] >= 2: continue
        key = k
        if k == "api" and f["score"] == 1 and re.search(r"key|401|credential", f["evidence"], re.I): key = "api_key"
        if k == "std_metadata" and c["kind"] == "forge-org": key = "std_metadata_org"
        if k == "licences" and c["kind"] in ("forge", "forge-org"): key = "licences_forge"
        if k == "federation" and c["kind"] in ("forge-org",): key = "federation_org"
        if k == "rate_limits" and f["score"] == 1 and re.search(r"no throttling observed", f["evidence"], re.I): key = "rate_limits_doc"
        if k in ("pagination", "discovery") and c["kind"] in ("forge-org",): continue
        title, action, benefit = RECS[key]
        if key == "rate_limits_doc" or (k == "bulk" and c["kind"] == "forge"): prio = "low"
        elif f["score"] == 0 and (k in BLOCKERS or k in ("repo_urls", "licences", "std_metadata")): prio = "high"
        elif f["score"] == 0 or k in BLOCKERS or k in DATA_KEY: prio = "medium"
        else: prio = "low"
        out.append({"criterion": k, "priority": prio, "title": title, "action": action, "why_now": f["evidence"], "benefit": benefit})
    if c["kind"] in ("forge", "forge-org") and any(r["criterion"] == "std_metadata" for r in out):
        out = [r for r in out if r["criterion"] != "categories"]   # publiccode.yml carries the categories
    rank = {"high": 0, "medium": 1, "low": 2}
    out.sort(key=lambda r: (rank[r["priority"]], PRIO_ORDER.index(r["criterion"])))
    for i, r in enumerate(out, 1): r["rank"] = i
    return out

def aggregate(rows):
    agg = {}
    for k, g, lab, *_ in CRITERIA:
        sc = [r["criteria"][k]["score"] for r in rows if r["criteria"][k]["score"] is not None]
        agg[k] = {"label": lab, "group": g, "measured": len(sc), "good": sc.count(2), "partial": sc.count(1), "missing": sc.count(0),
                  "mean": round(100 * sum(sc) / (2 * len(sc))) if sc else None,
                  "recommended_to": sum(1 for r in rows if any(x["criterion"] == k for x in r["recommendations"])),
                  "high_priority_for": sum(1 for r in rows if any(x["criterion"] == k and x["priority"] == "high" for x in r["recommendations"]))}
    return agg

def write_readme(res):
    rows, agg = res["catalogues"], res["aggregate"]
    sc = [r["score"] for r in rows if r["score"] is not None]
    bands = collections.Counter(r["band"] for r in rows)
    L = [f"# Catalogue audit: how easy is each software catalogue to crawl and keep up to date?",
         "",
         f"Generated {res['generated']} by `audit.py` (stage `catalogue-audit`, track C) from the track S harvest, repository health, access checks and the light checks in `{res.get('checks_file') or 'checks-*.json'}`. "
         f"Machine-readable: `audit.json` (per catalogue: scores, findings with evidence, prioritised recommendations). Public dashboard: `/en/catalogue-health/`; JSON `/api/catalogue-audit.json`.",
         "",
         "Scores describe how **reusable by machines** a catalogue is today, as we measured it: they are not a ranking of the catalogues' value, nor of the software they list. "
         "A low score often reflects a choice that made sense locally (e.g. a small curated list on a web page). Every score has dated evidence; corrections are welcome (issues or pull requests).",
         "",
         "## Method",
         "",
         "1. **Scope:** every catalogue, registry, aggregator, forge and public-sector GitHub organisation harvested in track S (`mapping/software/`), plus the EU OSS Catalogue and the openCoDE directory (harvests still running: partial data, flagged).",
         "2. **Offline evidence:** listings as published (`listings-*.jsonl`), repository reachability and forge-detected licences (`repo-health.jsonl`), typed differences (`diffs.jsonl`), the harvesters' notes on how each source had to be read (`harvest/*.py`), unreadable sources and access-check rounds (`mapping/data/access-checks/`, `access-failures.jsonl`), the catalogue records (`catalogues/catalogues.json`, `mapping/data/deep-catalogues-*.json`) and the EU OSS Catalogue source facet (`mapping/taxonomy/sources/eu-oss-catalogue-facets-2026-12-12.json`). Curated facts are in `profiles.py` with source and date.",
         "3. **Light checks (`audit.py --probe`):** robots.txt and sitemap, API headers (pagination, rate limits, updated-since filter), API documentation URL, a contact page on the maintainer's website, publiccode.yml count per GitHub organisation (GitHub code search, lower bound), SPDX licence list. Read only, >= 5 s between requests to one host; no requests to the EU OSS Catalogue host while its harvest runs (Wayback Machine used instead); residential route only to diagnose a refusal. Functional contact addresses are kept outside the repository.",
         "4. **Scoring:** each criterion 2 (good), 1 (partial), 0 (missing or blocking), or not applicable (e.g. sitemaps for GitHub organisations). Catalogue score = points / (2 x applicable criteria) x 100. Bands: good >= 75, fair 50-74, needs work < 50.",
         "5. **Recommendations:** one per criterion below 2, prioritised: *high* = a blocker for crawling (API, bulk export, bot/WAF access, rate limits, JavaScript) or missing core data (repository links, licences, standard metadata) at 0; *medium* = other 0s and partial blockers/freshness; *low* = the rest. Each states the evidence and the expected benefit for public bodies and reuse.",
         "",
         "## Criteria and rubric",
         "",
         "| Criterion | Group | 2 = good | 1 = partial | 0 = missing |", "|---|---|---|---|---|"]
    for k, g, lab, a, b, c0 in CRITERIA:
        L.append(f"| {lab} (`{k}`) | {GROUPS[g]} | {a} | {b} | {c0} |")
    L += ["", "## Results", "",
          f"**{len(rows)} catalogues/sources audited** ({collections.Counter(r['kind'] for r in rows).most_common()} by kind). "
          f"Score distribution: median {sorted(sc)[len(sc) // 2]}, min {min(sc)}, max {max(sc)}; bands: good {bands.get('good', 0)}, fair {bands.get('fair', 0)}, needs work {bands.get('needs work', 0)}.", "",
          "| Catalogue | Maintainer | Country | Kind | Listings | Score | Top recommendation |", "|---|---|---|---|---:|---:|---|"]
    for r in sorted(rows, key=lambda r: (-(r["score"] or 0), r["id"])):
        top = r["recommendations"][0]["title"] + f" ({r['recommendations'][0]['priority']})" if r["recommendations"] else "-"
        L.append(f"| `{r['id']}` {r['name']} | {r['maintainer']} | {r['country']} | {r['kind']} | {r['metrics']['listings']:,} | {r['score']} | {top} |")
    L += ["", "## Most common improvement areas", "", "| Criterion | Measured | Good | Partial | Missing | Recommended to | High priority for |", "|---|---:|---:|---:|---:|---:|---:|"]
    for k, a in sorted(agg.items(), key=lambda x: -x[1]["recommended_to"]):
        L.append(f"| {a['label']} | {a['measured']} | {a['good']} | {a['partial']} | {a['missing']} | {a['recommended_to']} | {a['high_priority_for']} |")
    L += ["", "## Gaps and limits", "",
          "- Catalogues recorded in `catalogues/catalogues.json` / `mapping/data/deep-catalogues-*.json` but **not harvested** in track S are not audited yet (e.g. GEMMA Softwarecatalogus, Common Ground componentencatalogus, Italian regional reuse catalogues, Spanish CTT directory, Slovak MetaIS, Interoperable Europe solutions); they need a harvester first.",
          "- The EU OSS Catalogue and the openCoDE directory were still being harvested: their data metrics are partial and will change on the next run.",
          "- Repository health was still running for part of the repositories (`repos_checked` vs `repos_distinct` in `audit.json`).",
          "- publiccode.yml presence is measured only for GitHub organisations (code search, lower bound); anonymous GitLab/Forgejo instances do not offer file search, so `std_metadata` for self-hosted forges reflects the forge metadata only.",
          "- Rate limits are judged from what we observed at our polite pace; a limit we never hit is not visible.",
          "- Contact pages are found automatically on the maintainer's homepage; a missing contact link may exist elsewhere on the site.",
          "", "Outreach drafts based on this audit: `outreach/catalogue-recommendations/` (nothing is sent before the decisions in `docs/OUTREACH-PLAN.md`).", ""]
    open(os.path.join(HERE, "README.md"), "w").write("\n".join(L))

def main():
    if "--probe-contacts" in sys.argv:
        probe_contacts(); return
    if "--probe" in sys.argv:
        probe(); return
    rows = audit()
    chk = sorted(glob.glob(os.path.join(HERE, "checks-*.json")))
    res = {"generated": TODAY, "license": "CC BY 4.0", "stage": "catalogue-audit", "about": "How easy each harvested catalogue/source is to crawl and keep up to date; scores are not a ranking of value. Evidence per criterion with date and source.",
           "checks_file": os.path.relpath(chk[-1], ROOT) if chk else None,
           "criteria": [{"id": k, "group": g, "label": lab, "good": a, "partial": b, "missing": c0} for k, g, lab, a, b, c0 in CRITERIA],
           "groups": GROUPS, "catalogues": rows, "aggregate": aggregate(rows)}
    json.dump(res, open(os.path.join(HERE, "audit.json"), "w"), ensure_ascii=False, indent=1)
    write_readme(res)
    import drafts
    drafts.main(res)
    sc = sorted(r["score"] for r in rows if r["score"] is not None)
    print(f"catalogue-audit: {len(rows)} catalogues, scores {sc[0]}-{sc[-1]} (median {sc[len(sc) // 2]})")

if __name__ == "__main__":
    main()
