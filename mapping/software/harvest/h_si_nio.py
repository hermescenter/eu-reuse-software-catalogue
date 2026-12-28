"""Portal NIO (SI): Slovenian National Interoperability Portal, catalogue of interoperability assets ("izdelki").

The site is an Angular single-page app; its own JSON API is public for anonymous visitors:
  GET https://nio.gov.si/api/tokens/issue_unauthenticated/   -> 204 + anonymous visitor cookie (what every browser
                                                                gets on first page view: no credentials, no CAPTCHA)
  GET https://nio.gov.si/api/products/?lang=all&page=0&page_size=200   -> every published asset (147 on 2026-12-27)
  GET https://nio.gov.si/api/products/by_uri/<uri>?lang=all            -> detail: licence, external links, themes,
                                                                          building blocks, related assets, attachments
So no headless browser is needed.  One list request + one detail request per asset (~150 requests, >= 5 s apart).

Personal data: the API returns the editors' names, e-mail addresses and phone numbers (`authors`, `publisher`).
They are stripped BEFORE the response is cached (scrub()), so they never reach disk; the visitor cookie is kept in
memory only.  Organisation names (owner / trustee institutions) are kept.

NIO lists every kind of interoperability asset (laws, guidelines, code lists, schemas, registers, services,
applications): there is no "software" type field.  Every asset is written to the listings file with a
machine-made `nio_kind` (rule-based, see classify(): repository link, "Technical View - Application" level, title
terms).  The listings file keeps only software-like assets ('software', 'software-or-service'), because track S
treats every listing as software; the full classified set goes to raw/si-nio/all-assets.jsonl (git-ignored cache)
for audit, and --all writes every asset to the listings file instead.

Usage: python3 h_si_nio.py [--refresh] [--all]
"""
import sys, os, re, time, urllib.parse
os.environ.setdefault("HARVEST_DATE", "2026-12-27")
sys.path.insert(0, os.path.dirname(__file__))
from common import *

CID = "si-nio"
BASE = "https://nio.gov.si"
API = BASE + "/api/"
MAX_REQUESTS = 600
METHOD = "rule-based (h_si_nio.classify, no LLM)"
PERSONAL_KEYS = {"authors", "publisher", "first_name", "last_name", "email_address", "phone_number", "contact", "user", "users"}
PHONE = re.compile(r"(?<![\d/.-])(?:(?:\+|00)3\d{2}[\d /().-]{6,}\d|0\d{1,2}[ /]\d{3}[ -]?\d{2}[ -]?\d{2,3})(?![\d-])")

_cookie = {"v": None}
_n = {"req": 0}

def scrub(o):
    """Remove person-level fields and mask e-mail addresses (organisation level only)."""
    if isinstance(o, dict): return {k: scrub(v) for k, v in o.items() if k not in PERSONAL_KEYS}
    if isinstance(o, list): return [scrub(x) for x in o]
    if isinstance(o, str): return mask(o)
    return o

def token():
    """Anonymous visitor cookie, as issued to any browser. Kept in memory only."""
    import urllib.request
    wait("nio.gov.si"); _n["req"] += 1
    req = urllib.request.Request(API + "tokens/issue_unauthenticated/", headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        for h in r.headers.get_all("Set-Cookie") or []:
            if h.startswith("token="):
                _cookie["v"] = h.split(";", 1)[0]
    if not _cookie["v"]: raise RuntimeError("no anonymous visitor cookie issued")

def api(path):
    if _n["req"] >= MAX_REQUESTS: raise RuntimeError("request cap reached (%d)" % MAX_REQUESTS)
    if not _cookie["v"]: token()
    for attempt in (0, 1):
        _n["req"] += 1
        st, b = fetch(API + path, headers={"Cookie": _cookie["v"]})
        if st == 401 and attempt == 0: token(); continue
        if st != 200: raise RuntimeError("HTTP %s %s" % (st, API + path))
        return scrub(json.loads(b))

def tx(o, lang=None):
    """Multilingual text object -> dict {lang: text} (or one language)."""
    t = (o or {}).get("text") if isinstance(o, dict) else None
    t = {k: v.strip() for k, v in (t or {}).items() if isinstance(v, str) and v.strip()}
    if lang: return t.get(lang) or t.get("en") or t.get("sl")
    return t

def label(o):
    """Code-list entry -> 'English name' (falls back to Slovenian, then the code)."""
    return tx(o.get("name"), "en") or o.get("code")

def day(ms):
    return time.strftime("%Y-%m-%d", time.gmtime(ms / 1000)) if isinstance(ms, (int, float)) and ms > 0 else None

def clean(s):
    return re.sub(r"\s+", " ", PHONE.sub("[phone removed]", s or "")).strip()

URL_RX = re.compile(r"https?://[^\s\"'<>)\]]+")
SOFT_RX = re.compile(r"\b(aplikacij\w*|application|software|programsk\w*|odprtokodn\w*|open[- ]source|izvorn\w* kod\w*|source code|"
                     r"informacijsk\w* sistem\w*|information system|informacijsk\w* re[sš]it\w*|platform\w*|portal\w*|"
                     r"modul\w*|komponent\w*|component|spletn\w* servis\w*|web service|api|orodj\w*|tool)\b", re.I)
DOC_RX = re.compile(r"\b(smernic\w*|guideline\w*|priporo[cč]il\w*|recommendation\w*|strategij\w*|strategy|uredb\w*|zakon|act|pravilnik\w*|"
                    r"standard\w*|specifikacij\w*|specification|[sš]ifrant\w*|code ?(?:list|table)|poro[cč]il\w*|report|"
                    r"splo[sš]n\w* pogoj\w*|pogoj\w* uporabe|general terms|terms of use|postopkovnik\w*|dostopnost\w*|accessibility|"
                    r"dokumentacij\w*|documentation|seznam\w*|list of|priro[cč]nik\w*|handbook|manual|metodologij\w*|methodology|"
                    r"[sš]tudij\w*|study|slovar\w*|vocabulary|ontologij\w*|analiz[aeio]|analysis|akcijsk\w*|na[cč]rt\w*)\b", re.I)
WEAK_DOC_RX = re.compile(r"\b(zakon\w+|dokument\w*|document\w*|postop\w*|procedure\w*|klasifikacij\w*|classification|shem\w*|schema|"
                         r"okvir\w*|framework)\b", re.I)

def classify(d, repo):
    """Rule-based kind of asset: 'software' | 'software-or-service' | 'document-or-specification' | 'other'.
    Order: repository link -> software; document-type word in the title (guidelines, act, standard, report,
    terms of use, code list...) -> document; software word in the title -> software-or-service; 'Technical View -
    Application' level -> software-or-service unless the title has a weak document word and the text has no
    software word; other levels -> document.  The evidence is returned so that the rule can be audited."""
    levels = {l.get("code") for l in d.get("inter_levels") or []}
    title = " ".join(tx(d.get("title")).values())
    text = title + " " + " ".join(tx(d.get("description")).values())[:1500] + " " + " ".join(tx(d.get("keywords")).values())
    ev = []
    if repo: ev.append("repository link")
    if "teha" in levels: ev.append("inter_level=teha (Technical View - Application)")
    soft_t, doc_t, weak_t = SOFT_RX.search(title), DOC_RX.search(title), WEAK_DOC_RX.search(title)
    soft_x = SOFT_RX.search(text)
    if soft_t: ev.append("title term: " + soft_t.group(0).lower())
    elif soft_x: ev.append("text term: " + soft_x.group(0).lower())
    if doc_t: ev.append("document term in title: " + doc_t.group(0).lower())
    elif weak_t: ev.append("weak document term in title: " + weak_t.group(0).lower())
    if repo: return "software", ev
    if doc_t: return "document-or-specification", ev
    if soft_t: return "software-or-service", ev
    if "teha" in levels and (soft_x or not weak_t): return "software-or-service", ev
    if weak_t or levels & {"leg", "sem", "org"}: return "document-or-specification", ev
    return "other", ev

def harvest(refresh=False):
    lp = cache_path("si-nio", "products-list.json")
    if refresh or not os.path.exists(lp):
        items, page = [], 0
        while True:
            r = api("products/?lang=all&page=%d&page_size=200" % page)
            items.extend(r["items"])
            if page + 1 >= r.get("total_pages", 1): break
            page += 1
        save_json(lp, {"retrieved": DATE, "count": r.get("count"), "items": items})
    lst = load_json(lp)
    out, failed = [], []
    for it in lst["items"]:
        dp = cache_path("si-nio", "detail", it["id"] + ".json")
        if refresh or not os.path.exists(dp):
            try:
                save_json(dp, api("products/by_uri/%s?lang=all" % urllib.parse.quote(it["uri"], safe="+")))
            except RuntimeError as e:
                print("!!", e, flush=True); failed.append((it["uri"], str(e)))
                if "cap reached" in str(e): break
        out.append((it, load_json(dp)))
    return lst, out, failed

def row(it, d):
    d = d or it                       # detail missing -> list item only (fewer fields)
    uri = d["uri"]
    page = "%s/en/products/%s" % (BASE, urllib.parse.quote(uri, safe="+"))
    title, desc = tx(d.get("title")), {k: clean(v) for k, v in tx(d.get("description")).items()}
    links = [{"url": l.get("url") or l.get("link"), "type": (l.get("type") or {}).get("code") if isinstance(l.get("type"), dict) else None,
              "title": tx(l.get("name") or l.get("title"), "en")} for l in d.get("external_links") or [] if isinstance(l, dict)]
    links = [l for l in links if l["url"]]
    urls = [l["url"] for l in links]
    for v in tx(d.get("description")).values():
        for u in URL_RX.findall(v):
            u = u.rstrip(".,;")
            if u not in urls: urls.append(u)
    repos = [u for u in urls if looks_like_repo(u)]
    cand = [l["url"] for l in links if l["type"] == "home"] + urls        # declared home page first
    homepage = next((u for u in cand if u not in repos and "nio.gov.si" not in u), None)
    kind, ev = classify(d, repos[0] if repos else None)
    lic = d.get("license") or {}
    ext = d.get("extras") or {}
    kws = sorted({k.strip() for v in tx(d.get("keywords")).values() for k in v.split(",") if k.strip()})
    themes = [label(f) for f in d.get("fields") or []]
    levels = [label(l) for l in d.get("inter_levels") or []]
    blocks = [label(b) for b in d.get("building_blocks") or []]
    owners = [tx(o.get("name"), "sl") for o in d.get("owner_institutions") or []]
    trustees = [tx(o.get("name"), "sl") for o in d.get("trustee_institutions") or []]
    coop = [tx(o.get("name"), "sl") for o in ext.get("cooperating_institutions") or [] if isinstance(o, dict)]
    name = title.get("en") or title.get("sl")
    cats = example_cats(name)
    return dict(
        catalogue_entry_id=d["id"], catalogue_entry_url=page, name_as_listed=name,
        description_as_listed=desc,
        repo_url=repos[0] if repos else None, homepage=homepage,
        version_as_listed=d.get("release"),
        licence_as_listed=lic.get("code"),
        publisher_as_listed={"name": owners[0], "code": (d.get("owner_institutions") or [{}])[0].get("code")} if owners else None,
        maintainer_as_listed={"name": trustees[0]} if trustees and trustees != owners else None,
        categories_as_listed=themes + levels + blocks,
        taxonomy_categories=cats, taxonomy_domains=sorted({c.split(".")[0] for c in cats}),
        metadata_format="own (Portal NIO product JSON, ADMS-inspired)", metadata_file_url=API + "products/by_uri/" + urllib.parse.quote(uri, safe="+"),
        status_as_listed=label(d.get("status") or {}),
        last_update_as_listed=day(d.get("last_change_date")),
        release_date=day(d.get("first_published_date")),
        languages=[l.get("code") for l in d.get("languages") or []],
        used_by=[o for o in coop if o],
        country="SI",
        # extra (catalogue-specific)
        name_local=title.get("sl") if title.get("sl") != name else None,
        nio_uri=uri,
        nio_kind=kind, nio_kind_evidence=ev, nio_kind_method=METHOD, nio_kind_date=DATE,
        interoperability_levels=levels, themes=themes, building_blocks=blocks, keywords=kws[:40],
        owner_institutions=owners[1:], trustee_institutions=trustees[1:] if trustees != owners else None,
        licence_name=tx(lic.get("name"), "en"),
        openness=clean(tx(ext.get("openness"), "en") or "")[:400] or None,
        licence_note=clean(tx(ext.get("license_description"), "en") or "")[:400] or None,
        use_restriction=d.get("use_restriction") or None,
        external_links=links[:20], other_repos=repos[1:6],
        related=[r.get("uri") for r in d.get("related_products") or [] if isinstance(r, dict)][:30],
        releases=sorted({r.get("release") for r in d.get("released_products") or [] if isinstance(r, dict) and r.get("release")}),
        attachments=len(d.get("attachments") or []) or None,
        valid_from=day(d.get("start_of_validity")), valid_to=day(d.get("end_of_validity")),
        view_count=d.get("view_count"),
        raw_hash=sha({k: v for k, v in d.items() if k != "view_count"}),
    )

def main(refresh=False, everything=False):
    try:
        lst, pairs, failed = harvest(refresh)
    except Exception as e:
        add_unreadable(BASE + "/", "API not readable: %s" % str(e)[:200], "asset list (api/products)", "SI")
        raise
    rows = [row(it, d) for it, d in pairs]
    kinds = {}
    for r in rows: kinds[r["nio_kind"]] = kinds.get(r["nio_kind"], 0) + 1
    with open(cache_path("si-nio", "all-assets.jsonl"), "w", encoding="utf-8") as f:
        for r in rows: f.write(json.dumps(finalise(CID, r), ensure_ascii=False) + "\n")
    if not everything: rows = [r for r in rows if r["nio_kind"] in ("software", "software-or-service")]
    write_listings(CID, rows)
    print("assets in API: %s; listed: %d; detail failures: %d; requests this run: %d" % (lst.get("count"), len(rows), len(failed), _n["req"]))
    print("kinds:", kinds, "| with repo:", sum(1 for r in rows if r.get("repo_url")), "| with licence:", sum(1 for r in rows if r.get("licence_as_listed")))
    for u, e in failed: add_unreadable("%s/en/products/%s" % (BASE, u), e[:200], "asset detail", "SI")
    if not failed: clear_unreadable(BASE + "/")

if __name__ == "__main__":
    main("--refresh" in sys.argv, "--all" in sys.argv)
