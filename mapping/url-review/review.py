#!/usr/bin/env python3
"""Automated review of the LLM-sweep URLs (#21): scraper + LLM reading, no human step.

For every reachable URL in mapping/data/llm-sweep-candidates.jsonl:
  1. fetch the page politely (>=5 s per host, robots.txt, datacenter then residential line), extract
     title, visible text and links; follow up to FOLLOW same-site links that look like software/catalogue
     pages; for forge organisations/groups/repos read the forge API (GitHub via gh, GitLab v4);
  2. ask an LLM (claude -p, JSON schema) what the URL is, whether it leads to open-source software
     published or reused by public administrations, which software, what it does, who publishes and
     who reuses it, each with an evidence quote;
  3. check the answer in code: every quote must occur in the fetched text, every repository URL must
     occur in the fetched links or be confirmed by the forge API; e-mails are masked. Items that fail are
     kept with `checks` saying why and are not exported as software.

Output (one row per URL, resumable): mapping/data/url-review.jsonl. Raw text cache (git-ignored):
mapping/url-review/raw/. Run: python3 mapping/url-review/review.py [--limit N] [--only-new] [--workers 3]
Env: URLREVIEW_MODEL (default claude-sonnet-5-5).
"""
import argparse, collections, hashlib, html.parser, json, os, re, subprocess, sys, threading, time, unicodedata
import urllib.parse, urllib.robotparser
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "mapping", "software", "harvest"))
import common  # noqa: E402  (fetch with per-host pacing, residential line, norm_repo, looks_like_repo)

CAND = os.path.join(ROOT, "mapping", "data", "llm-sweep-candidates.jsonl")
OUT = os.path.join(ROOT, "mapping", "data", "url-review.jsonl")
RAW = os.path.join(HERE, "raw")
MODEL = os.environ.get("URLREVIEW_MODEL", "claude-sonnet-5-5")
TODAY = time.strftime("%Y-%m-%d")
FOLLOW = 3
MAX_TEXT = 18000          # characters of text per page given to the model
MAX_LINKS = 250
MAX_MATERIAL = 60000     # characters in total (cost cap per URL)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")
PHONE = re.compile(r"(?<!\d)(\+?\d[\d ()./-]{8,}\d)(?!\d)")
KEYWORDS = re.compile(r"software|open.?source|opensource|source.?code|repositor|catalog|riuso|reuse|re-use|solution|product|project|"
                      r"github|gitlab|forge|download|logiciel|libre|codice|código|codigo|quell|programm|ohjelm|oprogram|program|"
                      r"applica|tool|service|apps|platform|plattform|piattaforma|plateforme|component|module|kod|koodi|code", re.I)
SKIP_EXT = re.compile(r"\.(pdf|zip|gz|tgz|docx?|xlsx?|pptx?|odt|ods|jpg|jpeg|png|gif|svg|mp4|mp3|exe|msi|dmg|iso)(\?|$)", re.I)

_lock = threading.Lock()
_host_locks = collections.defaultdict(threading.Lock)
_robots = {}


# ------------------------------------------------------------------ fetch + extract
class Extract(html.parser.HTMLParser):
    SKIP = {"script", "style", "noscript", "svg", "template", "head"}

    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base, self.title, self.parts, self.links, self._skip, self._in_title, self._a = base, "", [], [], 0, False, None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "body": self._skip = 0          # an unclosed <head>/<script> must not hide the whole body
        if tag in self.SKIP: self._skip += 1
        if tag == "title": self._in_title = True
        if tag == "a" and a.get("href"):
            href = a["href"].strip()
            if not href.startswith(("mailto:", "tel:", "javascript:", "#")):
                self._a = [urllib.parse.urljoin(self.base, href).split("#")[0], ""]
        if tag in ("p", "div", "li", "br", "tr", "h1", "h2", "h3", "h4", "section", "article"): self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP and self._skip: self._skip -= 1
        if tag == "title": self._in_title = False
        if tag == "a" and self._a:
            self.links.append((self._a[0], re.sub(r"\s+", " ", self._a[1]).strip()[:120])); self._a = None

    def handle_data(self, d):
        if self._in_title: self.title += d
        if self._skip: return
        self.parts.append(d)
        if self._a is not None: self._a[1] += d

    def text(self):
        t = re.sub(r"[ \t\r\f\v]+", " ", "".join(self.parts))
        return re.sub(r"\n\s*\n+", "\n", t).strip()


def clean(s):
    return PHONE.sub("[phone removed]", EMAIL.sub("[email removed]", s or ""))


def allowed(url):
    p = urllib.parse.urlsplit(url); key = f"{p.scheme}://{p.netloc}"
    with _lock:
        rp = _robots.get(key)
    if rp is None:
        rp = urllib.robotparser.RobotFileParser()
        st, body = common.fetch(key + "/robots.txt", accept="text/plain", timeout=20, retries=1)
        rp.parse(body.decode("utf-8", "ignore").splitlines() if st == 200 else [])
        with _lock: _robots[key] = rp
    return rp.can_fetch(common.UA, url)


def get_page(url, residential_first=False, _hops=0):
    """Returns dict(url, status, via, title, text, links) or dict with error. Follows a meta-refresh or
    script redirect once, so relative links resolve against the real page (e.g. dev.egov.bg/ -> /PDev/)."""
    if not allowed(url):
        return {"url": url, "status": "robots_disallow"}
    host = urllib.parse.urlsplit(url).hostname
    order = (True, False) if residential_first else (False, True)
    last = None
    with _host_locks[host]:
        for res in order:
            st, body = common.fetch(url, residential=res, accept="text/html,application/xhtml+xml;q=0.9,*/*;q=0.5", timeout=40, retries=2)
            last = st
            if 200 <= st < 300 and body:
                break
        else:
            return {"url": url, "status": last}
    doc = doc_text(body)
    if doc is not None:     # PDF, DOCX or ODT: text only; links are the URLs written in it
        links = [(u.rstrip(".,;)"), "") for u in re.findall(r"https?://[^\s<>\"']+", doc)]
        return {"url": url, "status": st, "via": ("residential" if res else "datacenter") + "+document", "title": "",
                "text": clean(doc)[:200000], "links": links}
    raw = body.decode("utf-8", "ignore")
    m = re.search(r"<meta[^>]+http-equiv=[\"\x27]?refresh[\"\x27]?[^>]*url=([^\"\x27>\s]+)", raw, re.I) or \
        re.search(r"window\.location(?:\.href)?\s*=\s*[\"\x27]([^\"\x27]+)[\"\x27]", raw)
    if m and _hops < 2 and len(raw) < 3000:
        nxt = urllib.parse.urljoin(url, m.group(1).strip())
        if nxt != url:
            return get_page(nxt, residential_first, _hops + 1)
    e = Extract(url)
    try: e.feed(raw)
    except Exception: pass
    rendered = False
    if len(e.text()) < 300 and not res:      # JavaScript-built page: render once with headless Chrome (datacenter)
        dom = render(url)
        if dom:
            e2 = Extract(url)
            try: e2.feed(dom)
            except Exception: pass
            if len(e2.text()) > len(e.text()): e, rendered = e2, True
    return {"url": url, "status": st, "via": ("residential" if res else "datacenter") + ("+rendered" if rendered else ""), "title": clean(e.title.strip())[:200],
            "text": clean(e.text()), "links": [(u, clean(t)) for u, t in e.links if u.startswith("http")]}


def doc_text(body):
    """Text of a PDF (pdftotext), DOCX or ODT body; None when the body is not such a document."""
    if body[:5] == b"%PDF-":
        try:
            r = subprocess.run(["pdftotext", "-layout", "-l", "60", "-", "-"], input=body, capture_output=True, timeout=120)
            return r.stdout.decode("utf-8", "ignore")
        except Exception:
            return ""
    if body[:2] == b"PK":
        import io, zipfile
        try:
            z = zipfile.ZipFile(io.BytesIO(body))
            name = next((n for n in ("word/document.xml", "content.xml") if n in z.namelist()), None)
            if not name: return None
            x = z.read(name).decode("utf-8", "ignore")
            x = re.sub(r"</(w:p|text:p|text:h)>", "\n", x)
            return html.unescape(re.sub(r"<[^>]+>", "", x))
        except Exception:
            return None
    return None


CHROME = "/usr/bin/google-chrome"


def render(url):
    host = urllib.parse.urlsplit(url).hostname
    common.wait(host)
    try:
        r = subprocess.run([CHROME, "--headless=new", "--no-sandbox", "--disable-gpu", "--user-agent=" + common.UA,
                            "--virtual-time-budget=15000", "--dump-dom", url], capture_output=True, text=True, timeout=60)
        return r.stdout
    except Exception:
        return ""


def forge_read(url):
    """Forge API: GitHub org/user/repo via gh; GitLab group/project via v4. Returns (kind, list of repo dicts) or None."""
    p = urllib.parse.urlsplit(url); host = (p.hostname or "").lower().removeprefix("www.")
    segs = [s for s in p.path.split("/") if s]
    if host == "github.com" and segs and segs[0] not in ("orgs", "topics", "search", "explore"):
        try:
            if len(segs) >= 2:
                r = common.gh_api(f"repos/{segs[0]}/{segs[1]}")
                rd = subprocess.run(["gh", "api", f"repos/{segs[0]}/{segs[1]}/readme", "-H", "Accept: application/vnd.github.raw"],
                                    capture_output=True, text=True, timeout=60).stdout[:8000]
                return "repo", [gh_row(r, clean(rd))]
            rows = common.gh_api(f"users/{segs[0]}/repos?per_page=100&sort=pushed")
            return "org", [gh_row(r) for r in rows[:300]]
        except Exception as ex:
            return "error", [{"error": str(ex)[:200]}]
    if ("gitlab" in host or host in ("code.europa.eu", "gitlab.opencode.de")) and segs:
        path = "/".join(s for s in segs if s != "-")
        path = re.split(r"/-/", "/".join(segs))[0]
        base = f"{p.scheme}://{p.netloc}"
        enc = urllib.parse.quote(path, safe="")
        st, b = common.fetch(f"{base}/api/v4/groups/{enc}/projects?include_subgroups=true&per_page=100&order_by=last_activity_at", timeout=40, retries=1)
        if st == 200:
            try: return "org", [gl_row(r) for r in json.loads(b)]
            except Exception: pass
        st, b = common.fetch(f"{base}/api/v4/projects/{enc}?license=true", timeout=40, retries=1)
        if st == 200:
            try: return "repo", [gl_row(json.loads(b))]
            except Exception: pass
    return None


def gh_row(r, readme=""):
    d = {"repo_url": r.get("html_url"), "name": r.get("name"), "description": clean(r.get("description") or "")[:300],
         "licence": (r.get("license") or {}).get("spdx_id"), "archived": r.get("archived"), "fork": r.get("fork"),
         "pushed": (r.get("pushed_at") or "")[:10], "topics": r.get("topics") or [], "homepage": r.get("homepage") or ""}
    if readme: d["readme"] = readme
    return d


def gl_row(r):
    return {"repo_url": r.get("web_url"), "name": r.get("name"), "description": clean(r.get("description") or "")[:300],
            "licence": (r.get("license") or {}).get("key") if isinstance(r.get("license"), dict) else None,
            "archived": r.get("archived"), "pushed": (r.get("last_activity_at") or "")[:10], "topics": r.get("topics") or r.get("tag_list") or []}


def pick_follow(page, start):
    """Up to FOLLOW same-site links that look like software/catalogue pages."""
    sh = urllib.parse.urlsplit(start).hostname
    seen, out = {start.rstrip("/")}, []
    for u, t in page.get("links", []):
        if urllib.parse.urlsplit(u).hostname != sh or SKIP_EXT.search(u) or u.rstrip("/") in seen: continue
        seen.add(u.rstrip("/"))
        if KEYWORDS.search(urllib.parse.unquote(u) + " " + t): out.append(u)
        if len(out) >= FOLLOW: break
    return out


def gather(c):
    url = c["url"]
    pages, forge = [], None
    f = forge_read(url)
    if f: forge = {"kind": f[0], "repos": f[1]}
    if not f or f[0] == "error":
        p0 = get_page(url, residential_first=c.get("access_scope") == "datacenter_blocked")
        pages.append(p0)
        if p0.get("text") is not None:
            for u in pick_follow(p0, url):
                pages.append(get_page(u, residential_first=(p0.get("via") or "").startswith("residential")))
            # one external forge organisation linked from the page: read its repository list too
            orgs = []
            for u, _ in p0.get("links", []):
                k = common.norm_repo(u)
                if k and k.startswith(("github.com/", "gitlab.com/")) and k.count("/") == 1 and k not in orgs: orgs.append(k)
            if len(orgs) == 1:
                g = forge_read("https://" + orgs[0])
                if g and g[0] != "error": forge = {"kind": g[0], "repos": g[1], "from_link": "https://" + orgs[0]}
    return {"pages": pages, "forge": forge}


# ------------------------------------------------------------------ LLM
SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["page_type", "summary", "operator", "leads_to_open_source", "software", "catalogue", "notes"],
    "properties": {
        "page_type": {"type": "string", "enum": ["catalogue", "forge_organisation", "software_page", "software_repository",
                                                  "initiative_or_policy", "organisation_home", "news_or_article", "community_or_association",
                                                  "error_or_empty", "other"]},
        "summary": {"type": "string", "description": "What the URL is, in English, max 40 words"},
        "operator": {"type": "object", "additionalProperties": False, "required": ["name", "type", "country"],
                     "properties": {"name": {"type": "string"}, "country": {"type": "string"},
                                    "type": {"type": "string", "enum": ["public_body", "inhouse_company", "eu_institution", "association_of_public_bodies",
                                                                        "ngo_or_community", "private_company", "unknown"]}}},
        "leads_to_open_source": {"type": "string", "enum": ["yes", "no", "unclear"]},
        "software": {"type": "array", "maxItems": 40, "items": {
            "type": "object", "additionalProperties": False,
            "required": ["name", "what_it_does", "repo_url", "homepage_url", "licence", "publisher", "publisher_type",
                         "is_open_source", "open_source_evidence", "reusers", "evidence_quote", "evidence_url"],
            "properties": {
                "name": {"type": "string"},
                "what_it_does": {"type": "string", "description": "English, max 30 words, what the software does for a public administration"},
                "repo_url": {"type": "string", "description": "Source code URL exactly as found in the material, or empty"},
                "homepage_url": {"type": "string"},
                "licence": {"type": "string", "description": "SPDX id if stated, else empty"},
                "publisher": {"type": "string", "description": "Organisation that publishes/maintains it (never a person)"},
                "publisher_type": {"type": "string", "enum": ["public_body", "inhouse_company", "eu_institution", "association_of_public_bodies",
                                                               "ngo_or_community", "private_company", "unknown"]},
                "is_open_source": {"type": "string", "enum": ["yes", "no", "unclear"]},
                "open_source_evidence": {"type": "string", "description": "Verbatim quote (licence, 'open source', source link), or empty"},
                "reusers": {"type": "array", "maxItems": 30, "items": {
                    "type": "object", "additionalProperties": False,
                    "required": ["organisation", "country", "role", "evidence_quote", "evidence_url"],
                    "properties": {"organisation": {"type": "string"}, "country": {"type": "string"},
                                   "role": {"type": "string", "enum": ["user", "co-developer", "maintainer", "funder", "member_of_community"]},
                                   "evidence_quote": {"type": "string"}, "evidence_url": {"type": "string"}}}},
                "evidence_quote": {"type": "string", "description": "Verbatim quote from the material naming the software"},
                "evidence_url": {"type": "string"}}}},
        "catalogue": {"type": "object", "additionalProperties": False, "required": ["is_catalogue", "approx_items", "listing_url", "machine_readable"],
                      "properties": {"is_catalogue": {"type": "boolean"}, "approx_items": {"type": ["integer", "null"]},
                                     "listing_url": {"type": "string"},
                                     "machine_readable": {"type": "string", "enum": ["api", "json_or_csv_export", "forge_api", "html_only", "unknown"]}}},
        "notes": {"type": "string", "description": "Limits of what was read, max 40 words"}}}

SYSTEM = """You review one URL for a public database of open-source software published or reused by public administrations in Europe.
You get the candidate as proposed by another LLM (a lead, possibly wrong), the text and links of the page(s) we fetched, and, when available, the repository list from the forge API.
Answer ONLY from this material. Do not use prior knowledge to add software, repositories, licences or reusers that the material does not show.
- software: every distinct software product the material shows as published, maintained, co-developed or reused by public bodies, publicly owned companies, EU institutions or associations of public bodies. Up to 40; if there are more (large catalogue or forge organisation), list the 15 most prominent and describe the rest under catalogue.
- Skip generic third-party tools merely mentioned (e.g. WordPress used for the site) unless the page says a public body develops or reuses them as a product.
- is_open_source: "yes" only if the material shows a licence, a public source-code link or says it is open source.
- reusers: organisations (never persons) that the material says use, co-develop, fund or maintain it, with a verbatim evidence_quote. Not the publisher itself unless that is the only info.
- Quotes must be copied verbatim (exact characters, max 200 chars) from the material; evidence_url is the page the quote comes from.
- repo_url and homepage_url: copy exactly from the material; empty if not present.
- No personal names, e-mail addresses or phone numbers anywhere in the answer.
- what_it_does and summary in English. If the page is an error page, login wall, cookie wall or empty, say so with page_type error_or_empty."""


def material(c, g):
    parts = [f"CANDIDATE (lead from the LLM sweep): country={c['country']} kind={c['kind']} name={c['name']!r} url={c['url']} note={c.get('note')!r}"]
    for p in g["pages"]:
        if p.get("text") is None:
            parts.append(f"\n=== PAGE {p['url']} : NOT READ (status {p.get('status')})"); continue
        links = [f"{u} | {t}" for u, t in p["links"][:MAX_LINKS]]
        parts.append(f"\n=== PAGE {p['url']} (HTTP {p['status']}) TITLE: {p['title']}\n--- TEXT ---\n{p['text'][:MAX_TEXT]}\n--- LINKS (url | anchor) ---\n" + "\n".join(links))
    if g["forge"]:
        f = g["forge"]
        parts.append(f"\n=== FORGE API ({f['kind']}{', linked from the page: ' + f['from_link'] if f.get('from_link') else ''}) ===\n"
                     + "\n".join(json.dumps(r, ensure_ascii=False) for r in f["repos"][:150]))
    m = "\n".join(parts)
    return m if len(m) <= MAX_MATERIAL else m[:MAX_MATERIAL] + "\n[material truncated]"


def ask(prompt):
    # empty working dir: in /tmp (1.8 million entries) claude -p took 6.6 GB of RAM
    os.makedirs(os.path.join(RAW, "_cwd"), exist_ok=True)
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(SCHEMA), "--model", MODEL, "--tools", ""]
    err = ""
    for attempt in range(3):
        try:
            r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=900, cwd=os.path.join(RAW, "_cwd"))
            d = json.loads(r.stdout)
            if not d.get("is_error") and d.get("structured_output") is not None:
                return d["structured_output"], d.get("total_cost_usd")
            err = str(d.get("result"))[:300]
        except Exception as ex:
            err = str(ex)[:300]
        if re.search(r"usage limit|rate limit|quota|overloaded", err, re.I):
            time.sleep(600)
        else:
            time.sleep(30 * (attempt + 1))
    raise RuntimeError("LLM failed: " + err)


# ------------------------------------------------------------------ checks
def norm_txt(s):
    s = unicodedata.normalize("NFKC", s or "").lower()
    return re.sub(r"\s+", " ", re.sub(r"[‘’“”\"'`´]", "'", s)).strip()


def check(ans, g):
    corpus = []; link_keys = set()
    for p in g["pages"]:
        corpus.append((p.get("title") or "") + "\n" + (p.get("text") or ""))
        for u, t in p.get("links", []):
            corpus.append(t); k = common.norm_repo(u)
            if k: link_keys.add(k)
            link_keys.add(u.lower().rstrip("/"))
    if g["forge"]:
        for r in g["forge"]["repos"]:
            corpus.append(json.dumps(r, ensure_ascii=False))
            k = common.norm_repo(r.get("repo_url") or "")
            if k: link_keys.add(k)
    hay = norm_txt("\n".join(corpus))

    def quote_ok(q):
        q = norm_txt(q).strip(" .…")
        if not q: return False
        if q in hay: return True
        frags = [f for f in re.split(r"\s*(?:\.\.\.|…)\s*", q) if len(f) >= 12]   # elided quotes: each fragment must be there
        return bool(frags) and all(f in hay for f in frags)

    def url_ok(u):
        if not u: return True
        k = common.norm_repo(u)
        return (k in link_keys) or (u.lower().rstrip("/") in link_keys) or norm_txt(u) in hay

    def pii(s): return bool(EMAIL.search(s or ""))

    for s in ans.get("software", []):
        ch = []
        if not quote_ok(s.get("evidence_quote")): ch.append("evidence_quote_not_found")
        if s.get("open_source_evidence") and not quote_ok(s["open_source_evidence"]): ch.append("open_source_evidence_not_found")
        if not url_ok(s.get("repo_url")):
            k = common.norm_repo(s["repo_url"]) or ""
            ok = False
            if k.startswith("github.com/") and k.count("/") == 2:
                ok = subprocess.run(["gh", "api", "repos/" + k.split("/", 1)[1], "--jq", ".full_name"], capture_output=True, timeout=60).returncode == 0
            ch.append("repo_confirmed_by_api" if ok else "repo_url_not_in_material")
        if not url_ok(s.get("homepage_url")): ch.append("homepage_not_in_material")
        for ru in s.get("reusers", []):
            ru["evidence_ok"] = quote_ok(ru.get("evidence_quote"))
        if any(pii(v) for v in json.dumps(s, ensure_ascii=False).split('"')): ch.append("pii")
        s["checks"] = ch
        s["supported"] = not ({"evidence_quote_not_found", "repo_url_not_in_material", "pii"} & set(ch))
    return ans


# ------------------------------------------------------------------ main
def load_done():
    done = {}
    if os.path.exists(OUT):
        for l in open(OUT, encoding="utf-8"):
            if l.strip():
                r = json.loads(l); done[r["url"]] = r
    return done


MIN_FREE_GB = float(os.environ.get("URLREVIEW_MIN_FREE_GB", "3"))


def wait_memory():
    """Shared server: wait while available memory is low instead of adding a Chrome/LLM process."""
    while True:
        try:
            kb = int(re.search(r"MemAvailable:\s+(\d+)", open("/proc/meminfo").read()).group(1))
        except Exception:
            return
        if kb / 1048576 >= MIN_FREE_GB: return
        print(f"{time.strftime('%H:%M:%S')} low memory ({kb / 1048576:.1f} GB available), waiting", flush=True)
        time.sleep(120)


def review(c):
    wait_memory()
    t0 = time.time()
    g = gather(c)
    key = hashlib.sha1(c["url"].encode()).hexdigest()[:16]
    os.makedirs(RAW, exist_ok=True)
    with open(os.path.join(RAW, key + ".json"), "w", encoding="utf-8") as f: json.dump(g, f, ensure_ascii=False)
    fetched = [{"url": p["url"], "status": p.get("status"), "via": p.get("via")} for p in g["pages"]]
    row = {"url": c["url"], "country": c["country"], "lead_kind": c["kind"], "lead_name": c["name"], "proposed_by": c["proposed_by"],
           "known": c["known"], "reviewed": TODAY, "model": MODEL, "fetched": fetched,
           "forge_api": ({"kind": g["forge"]["kind"], "repos": len(g["forge"]["repos"]), "from_link": g["forge"].get("from_link")} if g["forge"] else None)}
    readable = any(p.get("text") for p in g["pages"]) or (g["forge"] and g["forge"]["kind"] != "error")
    if not readable:
        row.update({"status": "not_read", "reason": "; ".join(f"{p['url']}: {p.get('status')}" for p in g["pages"])})
    else:
        ans, cost = ask(SYSTEM + "\n\n────────\n\n" + material(c, g))
        row.update({"status": "reviewed", "cost_usd": cost, **check(ans, g)})
    row["seconds"] = round(time.time() - t0)
    with _lock:
        with open(OUT, "a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
    sw = row.get("software", [])
    print(f"{time.strftime('%H:%M:%S')} {c['country']} {row['status']} {row.get('page_type', '')} sw={len(sw)} ok={sum(s['supported'] for s in sw)} {c['url']}", flush=True)
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0); ap.add_argument("--only-new", action="store_true")
    ap.add_argument("--workers", type=int, default=3); ap.add_argument("--urls", nargs="*")
    ap.add_argument("--leads", help="a discovery leads file (mapping/discovery/leads-*.jsonl, #36) instead of the sweep candidates")
    a = ap.parse_args()
    if a.leads:
        cands = [{"url": l["url"], "country": l.get("country", "EU"), "kind": l.get("theme", "lead"), "name": l.get("claim", ""),
                  "proposed_by": [f"discovery:{l.get('model', '')}"], "known": bool(l.get("already_known")), "access_scope": "ok"}
                 for l in (json.loads(x) for x in open(a.leads, encoding="utf-8") if x.strip())]
    else:
        cands = [json.loads(l) for l in open(CAND, encoding="utf-8")]
    seen, todo = set(load_done()), []
    for c in sorted(cands, key=lambda c: (c["known"], -len(c["proposed_by"]), c["country"])):
        if c["access_scope"] not in ("ok", "datacenter_blocked") or c["url"] in seen: continue
        if a.only_new and c["known"]: continue
        if a.urls and c["url"] not in a.urls: continue
        seen.add(c["url"]); todo.append(c)
    if a.limit: todo = todo[:a.limit]
    print(f"{len(todo)} URLs to review with {MODEL}", flush=True)

    def safe(c):
        try: return review(c)
        except Exception as ex:
            print(f"ERR {c['url']}: {ex}", flush=True)
            if "LLM failed" in str(ex) and re.search(r"usage limit|quota", str(ex), re.I): raise
    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(safe, todo))


if __name__ == "__main__":
    main()
