"""Shared helpers for the track-S harvesters (mapping/software/harvest/*.py).

Polite, read-only fetching: >= 5 s between requests to the same host, browser-like
User-Agent with a project contact URL, no login, no CAPTCHA.  Raw responses are cached
under mapping/software/raw/ (git-ignored) so that build_software.py can be re-run offline.
"""
import datetime
import hashlib, json, os, re, subprocess, time, unicodedata, urllib.parse, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
SW = os.path.dirname(HERE)                      # mapping/software
REPO = os.path.dirname(os.path.dirname(SW))      # repo root
RAW = os.path.join(SW, "raw")
TAX = os.path.join(REPO, "mapping", "taxonomy")
DATE = os.environ.get("HARVEST_DATE") or datetime.date.today().isoformat()
UA = "Mozilla/5.0 (X11; Linux x86_64) eu-reuse-software-catalogue/0.1 (+https://github.com/hermescenter/eu-reuse-software-catalogue)"
PACE = float(os.environ.get("PACE", "5"))
SOCKS = "socks5h://127.0.0.1:1080"
_last = {}
UNREADABLE = []          # appended by harvesters, merged by build_software.py

os.makedirs(RAW, exist_ok=True)

EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
def mask(s):
    if s is None: return None
    if isinstance(s, str): return EMAIL.sub("[email removed]", s)
    if isinstance(s, list): return [mask(x) for x in s]
    if isinstance(s, dict): return {k: mask(v) for k, v in s.items()}
    return s

def wait(host, pace=None):
    p = PACE if pace is None else pace
    t = _last.get(host, 0) + p - time.time()
    if t > 0: time.sleep(t)
    _last[host] = time.time()

BOT_UA = "eu-reuse-software-catalogue/0.1 (+https://github.com/hermescenter/eu-reuse-software-catalogue)"   # for hosts whose anti-bot wall serves HTML to browser UAs
UA_BY_HOST = {"gitlab.adullact.net": BOT_UA}

def fetch(url, residential=False, accept="application/json", timeout=60, pace=None, retries=3, data=None, headers=None):
    """GET url, returns (status, bytes). Pacing per host. residential -> curl through SOCKS tunnel."""
    host = urllib.parse.urlsplit(url).hostname
    ua = UA_BY_HOST.get(host, UA)
    for attempt in range(retries):
        wait(host, pace)
        if residential:
            cmd = ["curl", "-s", "-L", "--max-redirs", "5", "-m", str(timeout), "--socks5-hostname", "127.0.0.1:1080", "-A", ua, "-H", "Accept: " + accept, "-w", "\n%{http_code}", url]
            try:
                out = subprocess.run(cmd, capture_output=True, timeout=timeout + 10).stdout
                body, _, code = out.rpartition(b"\n")
                st = int(code or 0)
            except Exception:
                st, body = 0, b""
        else:
            h = {"User-Agent": ua, "Accept": accept}
            if headers: h.update(headers)
            req = urllib.request.Request(url, headers=h, data=data)
            try:
                with urllib.request.urlopen(req, timeout=timeout) as r:
                    st, body = r.status, r.read()
            except urllib.error.HTTPError as e:
                st, body = e.code, e.read() if hasattr(e, "read") else b""
            except Exception as e:
                st, body = 0, str(e).encode()
        if st in (429, 502, 503, 504, 0) and attempt < retries - 1:
            time.sleep(30 * (attempt + 1)); continue
        return st, body
    return st, body

def fetch_json(url, **kw):
    st, b = fetch(url, **kw)
    if st != 200: raise RuntimeError("HTTP %s %s" % (st, url))
    return json.loads(b)

def cache_path(*parts):
    p = os.path.join(RAW, *parts); os.makedirs(os.path.dirname(p), exist_ok=True); return p

def save_json(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f: json.dump(obj, f, ensure_ascii=False)
    os.replace(tmp, path)

def load_json(path, default=None):
    try:
        with open(path, encoding="utf-8") as f: return json.load(f)
    except FileNotFoundError: return default

def gitlab_all(base, path, params="", pace=None, residential=False, per_page=100, limit=None):
    """Iterate a GitLab v4 collection with page numbers (keyset not needed below 10k)."""
    out, page = [], 1
    while True:
        u = "%s/api/v4/%s?per_page=%d&page=%d%s" % (base, path, per_page, page, params)
        st, b = fetch(u, pace=pace, residential=residential)
        if st != 200: raise RuntimeError("HTTP %s %s" % (st, u))
        items = json.loads(b)
        out.extend(items)
        if len(items) < per_page or (limit and len(out) >= limit): break
        page += 1
    return out

_gh_last = [0.0]

def gh_api(path):
    """GitHub REST via gh CLI (authenticated, read-only). Returns parsed JSON (paginated lists merged).
    At least 5 s between calls (AGENTS.md rule 5)."""
    wait = 5.0 - (time.time() - _gh_last[0])
    if wait > 0: time.sleep(wait)
    _gh_last[0] = time.time()
    r = subprocess.run(["gh", "api", "--paginate", path], capture_output=True, text=True, timeout=600)
    if r.returncode != 0: raise RuntimeError(r.stderr.strip()[:300])
    txt = r.stdout.strip()
    # --paginate concatenates JSON arrays: ][ -> ,
    if txt.startswith("["): txt = re.sub(r"\]\s*\[", ",", txt)
    return json.loads(txt)

# ------------------------------------------------------------------ normalisation
def norm_name(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", s)

def norm_repo(url):
    """Normalised repo key: host/path, lower-case, no scheme, no .git, no trailing /, no /-/tree..."""
    if not url or not isinstance(url, str): return None
    u = url.strip()
    if u.startswith("git@"):
        u = "https://" + u[4:].replace(":", "/", 1)
    u = re.sub(r"^git\+", "", u)
    if not re.match(r"^[a-z]+://", u, re.I):
        if re.match(r"^[\w.-]+\.[a-z]{2,}/", u, re.I): u = "https://" + u
        else: return None
    p = urllib.parse.urlsplit(u)
    host = (p.hostname or "").lower()
    if host.startswith("www."): host = host[4:]
    if not host: return None
    path = urllib.parse.unquote(p.path or "")
    path = re.sub(r"/+$", "", path)
    path = re.sub(r"\.git$", "", path, flags=re.I)
    path = re.sub(r"/+$", "", path)
    # cut UI sub-paths
    path = re.split(r"/-/|/(?:tree|blob|src|releases|wiki|issues|commits)/", path)[0]
    if host in ("github.com", "gitlab.com", "bitbucket.org", "codeberg.org", "framagit.org") or host.startswith(("gitlab.", "git.", "code.", "forge", "forgejo")):
        segs = [s for s in path.split("/") if s]
        if host in ("github.com", "bitbucket.org", "codeberg.org"):
            segs = segs[:2]
        path = "/" + "/".join(segs)
    return (host + path).lower().rstrip("/")

FORGE_HOST = re.compile(r"(github\.com|gitlab|bitbucket\.org|codeberg\.org|framagit|forge|git\.|gitea|forgejo|sourceforge\.net|sr\.ht|code\.europa\.eu|opencode\.de|koodivaramu|code\.gov\.cz|code\.overheid\.nl|salsa\.debian|invent\.kde|riuso\.|oros-git|gitlab\.)", re.I)
def looks_like_repo(url):
    k = norm_repo(url)
    if not k: return False
    host, _, path = k.partition("/")
    if not FORGE_HOST.search(host): return False
    return path.count("/") >= 1 or host.endswith("sourceforge.net")

def sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]

# ------------------------------------------------------------------ taxonomy crosswalk
_TAX = None
def tax():
    global _TAX
    if _TAX: return _TAX
    t = json.load(open(os.path.join(TAX, "taxonomy.json"), encoding="utf-8"))
    cats = {c["id"]: c for d in t["domains"] for c in d["categories"]}
    xw = {}   # (vocab, code_lower) -> set(category or domain:x)
    for cid, c in cats.items():
        for voc, codes in c.get("crosswalk", {}).items():
            for code in codes:
                xw.setdefault((voc, str(code).lower()), set()).add(cid)
    ex = {}
    for cid, c in cats.items():
        for e in c.get("examples", []):
            ex.setdefault(norm_name(e["name"]), set()).add(cid)
    m = t["mappings"]
    _TAX = dict(t=t, cats=cats, xw=xw, ex=ex,
                pc={k.lower(): v for k, v in m["publiccode_categories"].items()},
                euoss={k.lower(): v for k, v in m["eu_oss_nonstandard_values"].items()},
                sill=m["sill_categories"], sill_kw=[(re.compile(rx), c) for rx, c in m["sill_keyword_rules_fr"]],
                cdl=m["comptoir_cartographie"], offkod=m["offentligkod_keywords"],
                prop=m["proprietary_products"])
    return _TAX

def _split(code):
    if not code: return (None, None)
    if code.startswith("domain:"): return (None, code[7:])
    return (code, code.split(".")[0])

def map_codes(vocab, codes):
    """Map raw catalogue category codes to unified taxonomy. Returns (categories[], domains[])."""
    T = tax(); cs, ds = set(), set()
    for code in codes or []:
        if not code: continue
        k = str(code).strip().lower()
        targets = []
        if vocab == "pc":
            if k in T["pc"]: targets.append(T["pc"][k])
            elif k in T["euoss"]: targets.append(T["euoss"][k])
        elif vocab == "sill":
            if code in T["sill"] and T["sill"][code]: targets.append(T["sill"][code])
        elif vocab == "cdl":
            if k in T["cdl"] and T["cdl"][k]: targets.append(T["cdl"][k])
        elif vocab == "offkod":
            if k in T["offkod"] and T["offkod"][k]: targets.append(T["offkod"][k])
        if not targets:
            targets = list(T["xw"].get((vocab, k), []))
        for tg in targets:
            c, d = _split(tg)
            if c: cs.add(c)
            if d: ds.add(d)
    return sorted(cs), sorted(ds)

SECTOR_PREFIXES = {"cdl": ("metiers/",)}   # usage-sector lists: say WHERE software is used, not WHAT it is
def split_sectors(vocab, codes):
    """-> (functional codes, sector codes). Comptoir 'cartographie/metiers/*' are usage sectors."""
    pre = SECTOR_PREFIXES.get(vocab, ())
    f = [c for c in codes or [] if not str(c).startswith(pre)] if pre else list(codes or [])
    s = [c for c in codes or [] if pre and str(c).startswith(pre)]
    return f, s

def example_cats(name):
    return sorted(tax()["ex"].get(norm_name(name), []))

def sill_keyword_cats(text):
    for rx, c in tax()["sill_kw"]:
        if rx.search(text.lower()): return [c]
    return []

# ------------------------------------------------------------------ publiccode.yml
def parse_publiccode(txt):
    import yaml
    try:
        d = yaml.safe_load(txt)
        return d if isinstance(d, dict) else None
    except Exception:
        return None

def pc_descriptions(pc):
    out = {}
    for lang, d in (pc.get("description") or {}).items():
        if isinstance(d, dict):
            out[lang] = d.get("shortDescription") or d.get("localisedName") or d.get("genericName") or ""
    return {k: mask(v) for k, v in out.items() if v}

def pc_listing_fields(pc):
    """Fields of a listing derived from a publiccode.yml document."""
    if not pc: return {}
    def lst(x):
        if x is None: return []
        return x if isinstance(x, list) else [x]
    deps = []
    dep = pc.get("dependsOn") or {}
    if isinstance(dep, dict):
        for kind in ("open", "proprietary", "hardware"):
            for x in lst(dep.get(kind)):
                if isinstance(x, dict) and x.get("name"):
                    deps.append({"kind": kind, "name": x.get("name"), "versionMin": x.get("versionMin"), "version": x.get("version"), "optional": x.get("optional")})
    maint = pc.get("maintenance") or {}
    legal = pc.get("legal") or {}
    org = pc.get("organisation") or {}
    contractors = [mask(c.get("name")) for c in lst(maint.get("contractors")) if isinstance(c, dict) and c.get("name")]
    lang = pc.get("localisation") or {}
    it = pc.get("it") or {}
    return dict(
        name=pc.get("name"),
        url=pc.get("url"),
        landingURL=pc.get("landingURL"),
        is_based_on=[str(x) for x in lst(pc.get("isBasedOn"))],
        depends_on=deps,
        version=str(pc["softwareVersion"]) if pc.get("softwareVersion") is not None else None,
        release_date=str(pc["releaseDate"]) if pc.get("releaseDate") else None,
        licence=legal.get("license"),
        main_copyright_owner=mask(legal.get("mainCopyrightOwner")),
        repo_owner=mask(legal.get("repoOwner")),
        organisation_uri=org.get("uri") if isinstance(org, dict) else None,
        organisation_name=mask(org.get("name")) if isinstance(org, dict) else None,
        categories=[str(x) for x in lst(pc.get("categories"))],
        development_status=pc.get("developmentStatus"),
        software_type=pc.get("softwareType"),
        maintenance_type=maint.get("type"),
        contractors=contractors,
        platforms=[str(x) for x in lst(pc.get("platforms"))],
        languages=[str(x) for x in lst(lang.get("availableLanguages"))],
        used_by=[mask(str(x)) for x in lst(pc.get("usedBy"))][:200],
        scope=[str(x) for x in lst((pc.get("intendedAudience") or {}).get("scope"))],
        countries=[str(x).upper() for x in lst((pc.get("intendedAudience") or {}).get("countries"))],
        publiccode_version=str(pc.get("publiccodeYmlVersion")) if pc.get("publiccodeYmlVersion") else None,
        it_riuso_ipa=((it.get("riuso") or {}).get("codiceIPA") if isinstance(it.get("riuso"), dict) else None),
    )

# ------------------------------------------------------------------ licences
SPDX_ALIASES = {
    "gnu gpl": "GPL", "gnu gpl v3": "GPL-3.0", "gnu gpl v2": "GPL-2.0", "gnu lgpl": "LGPL", "gnu agpl": "AGPL",
    "gnu agpl v3": "AGPL-3.0", "agpl v3": "AGPL-3.0", "cecill v2": "CECILL-2.0", "cecill v2.1": "CECILL-2.1",
    "cecill-b": "CECILL-B", "cecill-c": "CECILL-C", "eupl": "EUPL", "eupl v1.2": "EUPL-1.2", "eupl 1.2": "EUPL-1.2",
    "apache 2.0": "Apache-2.0", "apache v2": "Apache-2.0", "apache license 2.0": "Apache-2.0", "mit license": "MIT",
    "mozilla public license 2.0": "MPL-2.0", "mpl 2.0": "MPL-2.0", "bsd": "BSD", "mpl": "MPL",
    # Comptoir du Libre licence names
    "gnu gplv3": "GPL-3.0", "gnu gplv2": "GPL-2.0", "gnu agpl v3": "AGPL-3.0", "lgplv3": "LGPL-3.0", "cecill v2": "CECILL",
    "mozilla public license, version 2.0": "MPL-2.0", "epl eclipse public license": "EPL", "eupl 1.2": "EUPL-1.2",
    "creative commons attribution-sharealike 3.0 licence (cc by-sa)": "CC-BY-SA-3.0", "mit licence": "MIT",
    "common public attribution license (cpal)": "CPAL-1.0", "python license (python-2.0)": "Python-2.0",
}
def licence_family(l):
    """Coarse licence family for equality tests: 'GPL-3.0-or-later' -> 'GPL-3.0'; 'EUPL-1.2' -> 'EUPL-1.2'."""
    if not l: return None
    s = str(l).strip()
    low = s.lower()
    if low in ("noassertion", "other", "n/a", "none", "", "propriètaire", "proprietary"): return None
    s = SPDX_ALIASES.get(low, s)
    t = s.lower()
    t = re.sub(r"\b(the|version|licen[cs]e|public)\b", " ", t)
    t = t.replace("gnu affero general", "agpl").replace("gnu lesser general", "lgpl").replace("gnu library general", "lgpl").replace("gnu general", "gpl")
    t = re.sub(r"\bgnu\s+", "", t).strip()
    m = re.match(r"^(a|l)?gpl\s*-?\s*v?\s*(\d)(?:\.(\d))?\s*(\+|or later|-or-later|-only)?\s*$", t)
    if m: s = "%sGPL-%s.%s" % ((m.group(1) or "").upper(), m.group(2), m.group(3) or "0")
    elif re.match(r"^(a|l)?gpl$", t.strip()): s = t.strip().upper()
    elif re.match(r"^[a-z0-9.\- ]+$", t) and len(t.split()) <= 2 and not re.search(r"\d", t.replace(".", "")) and t.strip() in ("vim", "mit", "isc", "zlib", "unlicense", "bsd", "mpl", "apache", "eupl", "cecill", "artistic", "postgresql", "python"):
        s = t.strip().upper()
    s = re.sub(r"-(only|or-later)$|\+$", "", s, flags=re.I)
    s = re.sub(r"\s+", "-", s)
    return s.upper()

def licence_set(l):
    """Split SPDX expressions (AND/OR/WITH) into a set of families."""
    if not l: return set()
    whole = SPDX_ALIASES.get(str(l).strip().lower())
    if whole: return {licence_family(whole)}
    parts = re.split(r"\s+(?:AND|OR)\s+|\s*/\s*|,\s*|;\s*", str(l).replace("(", " ").replace(")", " "))
    out = set()
    for p in parts:
        p = re.sub(r"\s+WITH\s+.*$", "", p.strip(), flags=re.I)
        f = licence_family(p)
        if f: out.add(f)
    return out

def licence_compatible_eq(a, b):
    A, B = licence_set(a), licence_set(b)
    if not A or not B: return None
    def generic(x): return re.sub(r"-\d.*$", "", x)
    if A & B: return True
    # 'GPL' (no version) vs 'GPL-3.0' -> treat as equal family
    if {generic(x) for x in A} & {generic(x) for x in B} and (any(x == generic(x) for x in A | B)): return True
    return False

# ------------------------------------------------------------------ output
def write_listings(catalogue_id, rows, date=DATE):
    path = os.path.join(SW, "listings-%s-%s.jsonl" % (catalogue_id, date))
    with open(path + ".tmp", "w", encoding="utf-8") as f:
        for r in rows:
            r = finalise(catalogue_id, r)
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=False) + "\n")
    os.replace(path + ".tmp", path)
    print("wrote", path, len(rows))
    return path

LISTING_KEYS = ["listing_id", "catalogue_id", "catalogue_entry_id", "catalogue_entry_url", "name_as_listed",
                "description_as_listed", "repo_url", "repo_key", "homepage", "version_as_listed", "licence_as_listed",
                "publisher_as_listed", "maintainer_as_listed", "categories_as_listed", "taxonomy_categories",
                "taxonomy_domains", "used_in_sectors", "metadata_format", "metadata_file_url", "status_as_listed", "last_update_as_listed",
                "release_date", "maintenance_type", "software_type", "platforms", "languages", "used_by",
                "is_based_on", "depends_on", "cross_ids", "wikidata", "country", "similar_external", "extra",
                "retrieved", "raw_hash"]

def finalise(catalogue_id, r):
    r = dict(r)
    r["catalogue_id"] = catalogue_id
    r.setdefault("listing_id", "%s:%s" % (catalogue_id, r.get("catalogue_entry_id")))
    if r.get("repo_url") and not r.get("repo_key"): r["repo_key"] = norm_repo(r["repo_url"])
    r.setdefault("retrieved", DATE)
    for k in ("description_as_listed", "publisher_as_listed", "maintainer_as_listed", "name_as_listed"):
        if k in r: r[k] = mask(r[k])
    if isinstance(r.get("description_as_listed"), dict):
        r["description_as_listed"] = {k: (v[:600] if isinstance(v, str) else v) for k, v in r["description_as_listed"].items() if v}
    out = {k: r.get(k) for k in LISTING_KEYS if r.get(k) not in (None, [], {}, "")}
    for k in r:
        if k not in out and k not in LISTING_KEYS and r[k] not in (None, [], {}, ""):
            out.setdefault("extra", {})[k] = r[k]
    out["listing_id"] = r["listing_id"]; out["catalogue_id"] = catalogue_id
    return out

def add_unreadable(url, reason, wanted, country, record="mapping/software (track S harvest)"):
    path = os.path.join(SW, "unreadable.json")
    cur = load_json(path, [])
    cur = [x for x in cur if x["url"] != url]
    cur.append({"url": url, "country": country, "reason": reason, "wanted": wanted, "checked": DATE, "record": record})
    with open(path, "w", encoding="utf-8") as f: json.dump(cur, f, ensure_ascii=False, indent=1); f.write("\n")

def clear_unreadable(url):
    path = os.path.join(SW, "unreadable.json")
    cur = load_json(path, [])
    new = [x for x in cur if x["url"] != url]
    if len(new) != len(cur):
        with open(path, "w", encoding="utf-8") as f: json.dump(new, f, ensure_ascii=False, indent=1); f.write("\n")
