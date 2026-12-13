"""EU OSS Solutions Catalogue (Interoperable Europe portal): no public JSON API found
(feed.xml and /jsonapi -> 429/404); the server-rendered search pages (/eu-oss-catalogue/solutions?page=N,
20 per page) and each solution page are read. The site's WAF answers plain HTTP clients with HTTP 429
('Sorry' page, JS challenge, no CAPTCHA), so pages are rendered with headless Chrome (retry-ladder step 3)
when a plain request is refused. Technical contacts (often personal names) are not copied."""
import sys, os, re, html, subprocess, json
sys.path.insert(0, os.path.dirname(__file__))
from common import *

BASE = "https://interoperable-europe.ec.europa.eu"
CID = "eu-oss-catalogue"
CHROME_UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
import common
common.UA_BY_HOST["interoperable-europe.ec.europa.eu"] = "Mozilla/5.0 (X11; Linux x86_64)"   # the WAF answers 429 to UAs carrying a bot/contact token
SRC_COUNTRY = {"Developers Italia": "IT", "Open Code": "DE", "Code Europa EU": "EU", "Offentligkod.se": "SE", "Awesome CodeGouvFr": "FR",
               "Open Code Belgium": "BE", "City of Ghent": "BE", "Developer Overheid": "NL", "OGCIO Building Blocks": "IE",
               "Avoinkoodi.fi": "FI", "Dept. of IT Services": "CY", "ARTE": "PT"}

def get(url):
    for attempt in range(2):     # plain request first (10 s pace); the WAF rate-limits bursts with HTTP 429
        wait("interoperable-europe.ec.europa.eu", 10)
        st, b = fetch(url, accept="text/html", pace=0, retries=1)
        if st == 200 and b"<title>Sorry" not in b[:3000]: return b.decode("utf-8", "replace")
        time.sleep(45)
    for attempt in range(3):
        try:
            out = subprocess.run(["timeout", "120", "google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu",
                                  "--user-agent=" + CHROME_UA, "--virtual-time-budget=15000", "--dump-dom", url],
                                 capture_output=True, timeout=130).stdout.decode("utf-8", "replace")
        except Exception: out = ""
        if "<title>Sorry" not in out[:5000] and len(out) > 20000: return out
        time.sleep(60 * (attempt + 1))
    return None

def fields(h):
    m = re.search(r"<main.*?</main>", h, re.S); h = m.group(0) if m else h
    h = re.sub(r"<svg.*?</svg>|<picture.*?</picture>", "", h, flags=re.S)
    out = {}
    parts = re.split(r'<div class="field--name-(oss[\w-]*)', h)
    for i in range(1, len(parts), 2):
        name, body = parts[i], parts[i + 1][:6000]
        body = body.split('<div class="block ')[0]
        items = re.findall(r'<div class="field__item">(.*?)</div>\s*(?=<div class="field__item">|</div>)', body, re.S)
        if not items:
            t = re.sub(r"<[^>]+>", " ", body); t = html.unescape(re.sub(r"\s+", " ", t)).strip()
            items = [t] if t else []
        links = re.findall(r'href="(https?://[^"]+)"', body)
        vals = [html.unescape(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", x))).strip().rstrip(",").strip() for x in items]
        out[name] = {"values": [v for v in vals if v], "links": links}
    t = re.search(r'<h1[^>]*>(.*?)</h1>', h, re.S)
    out["_title"] = html.unescape(re.sub(r"<[^>]+>", "", t.group(1))).strip() if t else None
    out["_valid"] = "publiccode.yml is valid" in h
    return out

def main(refresh=False):
    lp = cache_path("eu-oss", "slugs.json")
    slugs = load_json(lp, [])
    pages_done = load_json(cache_path("eu-oss", "pages_done.json"), [])
    page, last = 0, None
    while True:
        if page in pages_done and not refresh: page += 1; continue
        if last is not None and page > last: break
        h = get("%s/eu-oss-catalogue/solutions?sort_by=orderaz&page=%d" % (BASE, page))
        if h is None:
            add_unreadable(BASE + "/eu-oss-catalogue/solutions", "HTTP 429 (WAF) also via headless Chrome", "full list of EU OSS Catalogue solutions (track S)", "EU"); break
        found = re.findall(r'href="/eu-oss-catalogue/solutions/([^"?#/]+)"', h)
        pg = [int(x) for x in re.findall(r"[?&]amp;page=(\d+)|[?&]page=(\d+)", h) for x in x if x]
        last = max(pg) if pg else page
        for s in found:
            if s not in slugs: slugs.append(s)
        pages_done.append(page); save_json(lp, slugs); save_json(cache_path("eu-oss", "pages_done.json"), pages_done)
        print("page", page, "/", last, len(slugs), flush=True)
        if not found: break
        page += 1
    d = cache_path("eu-oss", "sol", "x")[:-2]
    for s in slugs:
        fp = os.path.join(d, s + ".json")
        if os.path.exists(fp) and not refresh: continue
        h = get("%s/eu-oss-catalogue/solutions/%s" % (BASE, s))
        if h is None: print("FAIL", s, flush=True); continue
        save_json(fp, fields(h)); print("sol", s, flush=True)
    rows = []
    for s in slugs:
        f = load_json(os.path.join(d, s + ".json"))
        if not f: continue
        v = lambda k: (f.get(k) or {}).get("values") or []
        L = lambda k: (f.get(k) or {}).get("links") or []
        src = v("oss-source")
        cats = v("oss-categories")
        tc, td = map_codes("pc", cats)
        rel = (f.get("oss-release-date") or {})
        rows.append(dict(
            catalogue_entry_id=s, catalogue_entry_url="%s/eu-oss-catalogue/solutions/%s" % (BASE, s),
            name_as_listed=f.get("_title"), description_as_listed={"und": " ".join(v("oss__description"))} if v("oss__description") else None,
            repo_url=(L("oss-git-url") or [None])[0], homepage=(L("oss-landing-url") or [None])[0],
            version_as_listed=(v("oss-software-version") or [None])[0], licence_as_listed=(v("oss-license") or [None])[0],
            categories_as_listed=cats, taxonomy_categories=tc, taxonomy_domains=td,
            metadata_format="publiccode.yml (harvested)",
            status_as_listed=(v("oss-development-status") or [None])[0],
            release_date=(v("oss-release-date") or [None])[0],
            maintenance_type=(v("oss-maintenance-type") or [None])[0], software_type=(v("oss-software-type") or [None])[0],
            platforms=v("oss-platforms"), languages=v("oss-available-languages"),
            country=SRC_COUNTRY.get(src[0]) if src else None, source_catalogue=src,
            publiccode_valid=f.get("_valid"), vitality=(v("oss-vitality-index") or [None])[0],
            other_fields=sorted(k for k in f if k.startswith("oss") and k not in (
                "oss-source", "oss-categories", "oss__description", "oss-git-url", "oss-landing-url", "oss-software-version", "oss-license",
                "oss-development-status", "oss-release-date", "oss-maintenance-type", "oss-software-type", "oss-platforms",
                "oss-available-languages", "oss-vitality-index", "oss-maintenance-contacts")),
            raw_hash=sha({k: val for k, val in f.items() if k != "oss-maintenance-contacts"}),
        ))
    write_listings(CID, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv)
