"""DELA (SE, SKR - Sveriges Kommuner och Regioner): shared solutions of Swedish municipalities and regions.

Source: https://dela.skr.se/losningar/ (WordPress + Municipio theme).  The list is read from the public
WordPress REST API (/wp-json/wp/v2/losningar, one request for the whole collection, plus the five
taxonomies); the REST body is only the lead paragraph, so every detail page is read once for the
structured fields (Initiativtagare, Återanvändbarhet, Komplexitet), the body text and the outbound links.

SOFTWARE FILTER.  Most DELA entries are working methods, services or procured products.  A listing is
written only when the entry is itself reusable software (rule-based, no LLM; method recorded per row in
extra.software_filter):
  A. the detail page links to a source-code repository (forge URL with owner/project), or
  B. the page says the solution itself is open source ("öppen källkod" / "open source") in a sentence that
     is not a negation, AND the reuse field does not say that procurement/licence is required.
Everything else is kept, with the reason, in raw/se-skr-dela/filter-report.json (never dropped silently).
Contact blocks of the pages ("Kontaktpersoner") are cut before any text is used: organisation level only.

Usage: python3 h_se_skr_dela.py [--refresh]      (resumable: cached pages are not fetched again)
"""
import sys, os, re, html
sys.path.insert(0, os.path.dirname(__file__))
from common import *

CID = "se-skr-dela"
BASE = "https://dela.skr.se"
API = BASE + "/wp-json/wp/v2/"
LIST_URL = BASE + "/losningar/"
TAXONOMIES = ["omrade", "teknik", "effekt", "aktor", "tema"]
CAP = 600
METHOD = "rule-based software filter (h_se_skr_dela.py, no LLM)"
_n = [0]

def get(url, accept):
    _n[0] += 1
    if _n[0] > CAP: raise RuntimeError("request cap %d reached" % CAP)
    return fetch(url, accept=accept, pace=max(PACE, 5))

def cached_json(name, url, refresh):
    p = cache_path(CID, name)
    if refresh or not os.path.exists(p):
        st, b = get(url, "application/json")
        if st != 200: raise RuntimeError("HTTP %s %s" % (st, url))
        save_json(p, json.loads(b))
    return load_json(p)

def text_of(h):
    h = re.sub(r"<(script|style|svg|noscript)\b.*?</\1>", " ", h, flags=re.S | re.I)
    h = re.sub(r"<h[1-6][^>]*>", "\n## ", h, flags=re.I)
    h = re.sub(r"</(p|li|h[1-6]|div|tr)>|<br\s*/?>", "\n", h, flags=re.I)
    t = html.unescape(re.sub(r"<[^>]+>", " ", h))
    t = re.sub(r"[ \t\r\xa0]+", " ", t)
    t = re.sub(r" *\n[ \n]*", "\n", t)
    return re.sub(r"## *\n", "## ", t).strip()

def parse_detail(h):
    m = re.search(r"<main\b.*?</main>", h, re.S | re.I)
    b = m.group(0) if m else h
    # organisation level only: cut the contact block (names, e-mails) before anything is used
    cut = re.search(r"<h[1-6][^>]*>\s*Kontaktperson", b, re.I)
    if cut: b = b[:cut.start()]
    t = text_of(b)
    def after(label, stop=r"\n"):
        mm = re.search(label + r"\s*:?\s*\n?\s*([^\n]+)", t)
        return mm.group(1).strip() if mm else None
    initiator = after(r"Initiativtagare")
    reuse = after(r"## Återanvändbarhet")
    cm = re.search(r"## Komplexitet:?\s*([^\n]+)", t)
    links = []
    for u in re.findall(r'href="(https?://[^"]+)"', b):
        u = html.unescape(u).strip()
        host = (urllib.parse.urlsplit(u).hostname or "").lower()
        if host.endswith("dela.skr.se") or not host: continue
        if u not in links: links.append(u)
    body = t.split("## Detaljer", 1)[1] if "## Detaljer" in t else t
    return dict(initiator=initiator, reuse=reuse, complexity=cm.group(1).strip() if cm else None,
                links=links, text=t, body=body.strip())

OSS = re.compile(r"öppen källkod|open[ -]source|öppen programvara|fri programvara", re.I)
NEG = re.compile(r"\b(inte|ej|ingen|inga|saknar|utan)\b", re.I)
PROCURE = re.compile(r"upphandling|licens", re.I)
NOT_REPO_PATH = re.compile(r"/(issues|pull|discussions|wiki)\b")

def classify(d):
    """-> (is_software, reason, repo_urls, evidence sentence)."""
    repos = []
    for u in d["links"]:
        if looks_like_repo(u) and not NOT_REPO_PATH.search(u):
            k = norm_repo(u)
            if k and k not in repos: repos.append(k)
    oss_sent = None
    for s in re.split(r"(?<=[.!?])\s+|\n", d["text"]):
        if OSS.search(s) and not NEG.search(s):
            oss_sent = s.replace("##", "").strip()[:300]; break
    reuse = d.get("reuse") or ""
    if repos:
        return True, "A: repository link on the detail page", repos, oss_sent
    if oss_sent and not PROCURE.search(reuse):
        return True, "B: page states open source; reuse field does not require procurement/licence", repos, oss_sent
    if oss_sent:
        return False, "mentions open source but reuse field says: " + reuse, repos, oss_sent
    return False, "no repository link and no open-source statement (working method, service or procured product)", repos, None

def main(refresh=False):
    posts, page = [], 1
    while True:
        chunk = cached_json("losningar-p%d.json" % page, API + "losningar?per_page=100&page=%d" % page, refresh)
        posts.extend(chunk)
        if len(chunk) < 100: break
        page += 1
    terms = {}
    for tx in TAXONOMIES:
        terms[tx] = {t["id"]: t["name"] for t in cached_json("tax-%s.json" % tx, API + tx + "?per_page=100", refresh)}
    print("solutions in the REST collection:", len(posts))
    rows, report, failed = [], [], []
    for e in posts:
        slug = e["slug"]
        hp = cache_path(CID, "pages", slug + ".html")
        if refresh or not os.path.exists(hp) or os.path.getsize(hp) == 0:
            try: st, b = get(e["link"], "text/html")
            except RuntimeError as x:
                failed.append({"url": e["link"], "reason": str(x)}); continue
            if st != 200:
                failed.append({"url": e["link"], "reason": "HTTP %s" % st}); continue
            with open(hp, "wb") as f: f.write(b)
        d = parse_detail(open(hp, encoding="utf-8", errors="replace").read())
        name = html.unescape(re.sub(r"<[^>]+>", "", e["title"]["rendered"])).strip()
        lead = text_of(e.get("excerpt", {}).get("rendered") or "")
        cats = {tx: [terms[tx].get(i, str(i)) for i in e.get(tx) or []] for tx in TAXONOMIES}
        ok, reason, repos, ev = classify(d)
        report.append(dict(id=e["id"], slug=slug, url=e["link"], name=name, initiator=d["initiator"], reuse=d["reuse"],
                           teknik=cats["teknik"], omrade=cats["omrade"], is_software=ok, reason=reason,
                           repos=repos, evidence=mask(ev)))
        if not ok: continue
        orgs = [u for u in d["links"] if re.match(r"https?://(www\.)?(github\.com|gitlab\.com|codeberg\.org)/[^/]+/?$", u)]
        other = [u for u in d["links"] if not looks_like_repo(u) and u not in orgs and "deladigitalt.se" not in u]
        # homepage only when the host carries a word of the title (else the links stay in extra.links)
        toks = [norm_name(w) for w in re.split(r"\W+", name) if len(w) >= 5]
        home = [u for u in other if any(t and t in norm_name(urllib.parse.urlsplit(u).hostname or "") for t in toks)]
        product = re.split(r"\s+[–-]\s+", name)[0].strip() if re.search(r"\s[–-]\s", name) else None
        ex = example_cats(name)
        rows.append(dict(
            catalogue_entry_id=slug, catalogue_entry_url=e["link"], name_as_listed=name,
            description_as_listed={"sv": lead or d["body"][:600]},
            repo_url=("https://" + repos[0]) if repos else None,
            homepage=home[0] if home else None,
            licence_as_listed=None,
            publisher_as_listed={"name": d["initiator"]} if d["initiator"] else None,
            categories_as_listed=cats["omrade"] + cats["teknik"] + cats["tema"],
            taxonomy_categories=ex, taxonomy_domains=sorted({c.split(".")[0] for c in ex}),
            used_in_sectors=cats["omrade"],
            metadata_format="own (WordPress REST + Municipio detail page)",
            metadata_file_url=API + "losningar/%s" % e["id"],
            status_as_listed=d["reuse"], last_update_as_listed=(e.get("modified") or "")[:10] or None,
            release_date=(e.get("date") or "")[:10] or None,
            country="SE",
            other_repos=["https://" + r for r in repos[1:6]], forge_orgs=orgs, links=other[:10], product_name=product,
            reuse_as_listed=d["reuse"], complexity_as_listed=d["complexity"],
            actor_type=cats["aktor"], effects=cats["effekt"],
            software_filter={"method": METHOD, "date": DATE, "rule": reason, "evidence": mask(ev)},
            raw_hash=sha({k: e.get(k) for k in ("id", "slug", "modified", "title", "excerpt") } | {"reuse": d["reuse"], "links": d["links"]}),
        ))
    save_json(cache_path(CID, "filter-report.json"),
              dict(catalogue=CID, date=DATE, method=METHOD, total=len(posts), read=len(report), software=len(rows),
                   failed=failed, items=report))
    for f in failed: add_unreadable(f["url"], f["reason"], "DELA solution detail page (software filter)", "SE")
    print("read %d/%d detail pages, %d pass the software filter, %d failed, %d requests" % (len(report), len(posts), len(rows), len(failed), _n[0]))
    write_listings(CID, rows)

if __name__ == "__main__":
    main("--refresh" in sys.argv)
