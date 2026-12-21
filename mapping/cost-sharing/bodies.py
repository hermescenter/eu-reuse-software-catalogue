#!/usr/bin/env python3
"""Cost-sharing bodies and public in-house IT companies (#30): automated reading of every lead, no hand edits.

Leads (mapping/cost-sharing/leads-*.jsonl, built by leads.py):
  * leads-it-mef.jsonl   Italian publicly controlled IT bodies from the MEF census of public holdings (mef_it.py);
  * leads-existing.jsonl in-house IT providers and IT/procurement associations already in mapping/data (tracks E, A);
  * leads-seed.jsonl     bodies proposed by the agent (LLM lead, logged in mapping/data/llm-log/cost-sharing-seed-*.json).

For every lead:
  1. website: the lead's URL, else a web-search lookup by an LLM (claude -p + WebSearch, small model). A located site is
     accepted only if its home page shows the tax code or most words of the registered name (check in code);
  2. fetch the home page and up to FOLLOW same-site pages about the body (about / members / owners / statute /
     transparency) with the URL-review scraper (robots.txt, >=5 s per host, residential line only when blocked,
     e-mails and phone numbers masked);
  3. an LLM reads only that material (claude -p, JSON schema, no tools) and answers: is it a public body, does it
     develop / maintain / host IT for public administrations, is it shared by several public bodies, subtype, legal
     form, members, scope, forges; every answer carries a verbatim quote;
  4. checks in code: each quote must occur in the fetched text (normalised), forge URLs must be among the fetched
     links. A fact whose quote is not found is dropped (kept in the row with `checks`).

Output (resumable, one row per lead): mapping/cost-sharing/review.jsonl. Raw material: mapping/cost-sharing/raw/
(git-ignored). Export: export.py. Run:
  python3 mapping/cost-sharing/bodies.py [--country IT] [--limit N] [--workers 3]
Env: COSTSHARING_MODEL (reader, default claude-sonnet-5-5), COSTSHARING_LOCATE_MODEL (default claude-haiku-5-5).
"""
import argparse, hashlib, importlib.util, json, os, re, subprocess, sys, threading, time, unicodedata, urllib.parse
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
_spec = importlib.util.spec_from_file_location("urlreview", os.path.join(ROOT, "mapping", "url-review", "review.py"))
UR = importlib.util.module_from_spec(_spec); _spec.loader.exec_module(UR)   # get_page, clean, norm_txt, forge helpers
common = UR.common

OUT = os.path.join(HERE, "review.jsonl")
RAW = os.path.join(HERE, "raw")
CWD = os.path.expanduser("~/.cache/eu-reuse-claude-cwd")      # empty dir: claude -p in /tmp took 6.6 GB of RAM
MODEL = os.environ.get("COSTSHARING_MODEL", "claude-sonnet-5-5")
LOCATE_MODEL = os.environ.get("COSTSHARING_LOCATE_MODEL", "claude-haiku-5-5")
TODAY = time.strftime("%Y-%m-%d")
FOLLOW = 5
MAX_TEXT = 12000
MAX_MATERIAL = 40000
ABOUT = re.compile(
    r"chi.?siamo|soci\b|compagine|azionist|statuto|societ.{1,3}trasparente|amministrazione.?trasparente|governance|partecipa|chi_siamo|"
    r"about|who.?we.?are|members|membership|owners|shareholder|organisation|organization|statute|"
    r"qui.?sommes|a.?propos|adh[ée]rent|membres|statuts|gouvernance|"
    r"[üu]ber.?uns|mitglied|tr[äa]ger|gesellschafter|satzung|verbandsmitglied|"
    r"over.?ons|leden|deelnemer|aangesloten|"
    r"qui[ée]nes.?somos|socios|miembros|entidades|estatutos|qui.?som|"
    r"sobre|associados|quem.?somos|"
    r"om.?oss|om.?os|medlem|[äa]gare|ejer|"
    r"tietoa|meist[äa]|omistaj|j[äa]sen|"
    r"o.?nas|cz[łl]onk|o.?n[áa]s|[čc]lenov|[čc]len|r[óo]lunk|tagja|tagok|"
    r"despre|membri|za.?nas|[čc]lanov|apie.?mus|nariai|par.?mums|biedri|meist|liikmed|"
    r"σχετικά|μέλη|за.?нас|членове|"
    r"impressum|imprint|legal.?notice|mentions.?l[ée]gales|aviso.?legal|colofon|note.?legali|informazioni.?societarie", re.I)

WALL = re.compile(r"incapsula|captcha|cloudflare|access denied|request unsuccessful|are you a robot|attention required|"
                  r"just a moment|enable javascript and cookies|bot protection|ddos protection", re.I)
_lock = threading.Lock()


# ------------------------------------------------------------------ helpers
def norm(s):
    s = unicodedata.normalize("NFKD", s or "")
    return "".join(c for c in s if not unicodedata.combining(c)).lower()


STOP = set("spa s.p.a srl s.r.l scarl scrl soc cons consortile societa societa' per azioni a r.l. r.l. responsabilita limitata di del della dei delle "
           "e la il lo per in con unico socio sigla breve o gmbh ag eg aor ev the of and und de du des le les et y el los da do das van het een "
           "ab oy as a/s sa s.a. bv nv vzw asbl gip".split())


def name_tokens(name):
    t = re.findall(r"[a-z0-9]{3,}", norm(re.sub(r"[-.]", " ", re.sub(r"(?<=\w)['’](?=\w)", "", name))))
    return [w for w in t if w not in STOP]


def site_matches(lead, page):
    """Does the fetched home page belong to this lead? Tax code, or most words of the name, or the acronym."""
    txt = norm((page.get("title") or "") + " " + (page.get("text") or ""))
    cf = (lead.get("tax_code") or "").strip()
    if cf and len(cf) >= 8 and cf in re.sub(r"\s", "", txt):
        return "tax_code"
    toks = name_tokens(lead["name"])
    if toks:
        hit = sum(1 for w in toks if re.search(r"\b" + re.escape(w), txt))
        if hit / len(toks) >= 0.6:
            return f"name {hit}/{len(toks)}"
    host = (urllib.parse.urlsplit(page.get("url", "")).hostname or "").removeprefix("www.")
    hc = host.replace("-", "").replace(".", "")
    if toks and any(len(w) >= 4 and w in hc for w in toks):
        return "host"
    # dotted acronyms (IN.VA., C.S.A.): letters before the legal form, compacted, in the host or the text
    head = re.split(r"\s[-–]\s|\bS\.?P\.?A\b|\bS\.?R\.?L\b|\bSOC", lead["name"], flags=re.I)[0]
    acr = re.sub(r"[^a-z0-9]", "", norm(head))
    acr_re = r"\b" + r"[.\s-]*".join(map(re.escape, acr)) + r"\b" if acr else None
    if 2 <= len(acr) <= 8 and hc.startswith(acr) and re.search(acr_re, txt):
        return "acronym+host"
    if 4 <= len(acr) <= 8 and (acr in hc or re.search(acr_re, txt)):
        return "acronym"
    return None


def claude(prompt, schema, model, tools=""):
    os.makedirs(CWD, exist_ok=True)
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(schema), "--model", model, "--tools", tools]
    if tools: cmd += ["--allowedTools", tools]
    err = ""
    for attempt in range(3):
        try:
            r = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=900, cwd=CWD)
            d = json.loads(r.stdout)
            if not d.get("is_error") and d.get("structured_output") is not None:
                return d["structured_output"], d.get("total_cost_usd") or 0
            err = str(d.get("result"))[:300]
        except Exception as ex:
            err = str(ex)[:300]
        if re.search(r"usage limit|rate limit|quota|overloaded", err, re.I):
            time.sleep(600)
        else:
            time.sleep(30 * (attempt + 1))
    raise RuntimeError("LLM failed: " + err)


# ------------------------------------------------------------------ 1. website
LOCATE_SCHEMA = {"type": "object", "properties": {
    "website": {"type": ["string", "null"], "description": "homepage of the body's own official site"},
    "alternatives": {"type": "array", "items": {"type": "string"}, "description": "other plausible official homepages"}},
    "required": ["website", "alternatives"]}


def locate(lead):
    where = ", ".join(x for x in (lead.get("municipality"), lead.get("region"), lead["country"]) if x)
    prompt = (f"Find the official website of this public body: \"{lead['name']}\""
              + (f" (tax code {lead['tax_code']})" if lead.get("tax_code") else "") + f", {where}. Use web search. "
              "Answer with the homepage URL of the body's own official site, not a company register, directory, news site or the site of "
              "one of its owners. If it was merged or renamed, give the site of the successor and say so in alternatives. "
              "Use null if you cannot find it.")
    ans, cost = claude(prompt, LOCATE_SCHEMA, LOCATE_MODEL, tools="WebSearch")
    urls = []
    for u in [ans.get("website")] + list(ans.get("alternatives") or []):
        m = re.match(r"https?://[^\s()<>\"']+", (u or "").strip())
        if m and m.group(0) not in urls: urls.append(m.group(0))
    return urls[:3], cost


# ------------------------------------------------------------------ 2. gather
def get_page(url, residential_first=False):
    """URL-review fetch; when it fails at connection level (status 0, typically a server that does not send its
    intermediate TLS certificate), read the public page once more with curl without chain verification, marked
    `tls-unverified` in `via`. Same pacing, robots.txt already honoured by the first attempt."""
    p = UR.get_page(url, residential_first)
    if p.get("status") not in (0, None) or p.get("text"):
        return p
    host = urllib.parse.urlsplit(url).hostname
    common.wait(host)
    try:
        r = subprocess.run(["curl", "-s", "-k", "-L", "--max-redirs", "5", "-m", "40", "-A", common.UA, "-w", "\n%{http_code} %{url_effective}", url],
                           capture_output=True, timeout=60)
        body, _, tail = r.stdout.rpartition(b"\n")
        code, _, eff = tail.decode(errors="ignore").partition(" ")
        st = int(code or 0)
    except Exception:
        return p
    if not (200 <= st < 300) or not body:
        return {**p, "status": st or p.get("status")}
    e = UR.Extract(eff or url)
    try: e.feed(body.decode("utf-8", "ignore"))
    except Exception: pass
    return {"url": url, "status": st, "via": "datacenter+tls-unverified", "title": UR.clean(e.title.strip())[:200],
            "text": UR.clean(e.text()), "links": [(u, UR.clean(t)) for u, t in e.links if u.startswith("http")]}


def pick_about(page, start):
    sh = (urllib.parse.urlsplit(start).hostname or "").removeprefix("www.")
    seen, scored = {start.rstrip("/")}, []
    for u, t in page.get("links", []):
        h = (urllib.parse.urlsplit(u).hostname or "").removeprefix("www.")
        if h != sh or UR.SKIP_EXT.search(u) or u.rstrip("/") in seen: continue
        seen.add(u.rstrip("/"))
        s = urllib.parse.unquote(u) + " " + t
        if ABOUT.search(s):
            pri = 0 if re.search(r"impressum|imprint|mentions.?l[ée]gales|aviso.?legal|colofon|soci|members|mitglied|leden|membres|socios|medlem|j[äa]sen|cz[łl]onk|compagine|azionist|gesellschafter|tr[äa]ger|owners|deelnemer|adh[ée]rent", s, re.I) else 1
            scored.append((pri, len(u), u))
    return [u for _, _, u in sorted(scored)[:FOLLOW]]


def gather(urls):
    pages = []
    for u in urls:
        p = get_page(u)
        pages.append(p)
        if p.get("text"):
            for v in pick_about(p, p["url"]):
                pages.append(get_page(v, residential_first=(p.get("via") or "").startswith("residential")))
            break
    return pages


# ------------------------------------------------------------------ 3. read
SUBTYPES = ["consortium", "inter-municipal-association", "in-house-shared-service-company", "single-owner-in-house-company",
            "co-development-community", "joint-procurement-body", "public-it-agency", "association-network", "not-applicable"]
SCOPES = ["development", "maintenance", "hosting-infrastructure", "network-connectivity", "procurement", "consulting-training", "data-services"]
Q = {"type": "string", "description": "verbatim quote from the material (copy exactly, 5-40 words)"}
READ_SCHEMA = {"type": "object", "properties": {
    "official_name": {"type": ["string", "null"]},
    "official_name_quote": Q,
    "is_public": {"type": "boolean", "description": "owned or controlled by public bodies, or itself a public body"},
    "is_public_quote": Q,
    "does_it_for_pa": {"type": "boolean", "description": "develops, maintains, hosts or procures IT/software/digital services for public administrations"},
    "does_it_for_pa_quote": Q,
    "shared_by_several_public_bodies": {"type": "boolean", "description": "several public bodies own, fund or govern it jointly (members, shareholders, partners)"},
    "shared_quote": Q,
    "subtype": {"type": "string", "enum": SUBTYPES},
    "legal_form": {"type": ["string", "null"], "description": "as written in the material, in the local language"},
    "legal_form_quote": Q,
    "member_count": {"type": ["integer", "null"], "description": "number of member/owner public bodies if stated"},
    "member_count_quote": Q,
    "member_kinds": {"type": "array", "items": {"type": "string"}, "description": "e.g. municipalities, region, provinces, universities, health agencies, ministries"},
    "member_bodies": {"type": "array", "items": {"type": "object", "properties": {"name": {"type": "string"}, "quote": Q}, "required": ["name", "quote"]},
                      "description": "named member/owner organisations (public bodies only, max 40); never persons"},
    "scope": {"type": "array", "items": {"type": "object", "properties": {"area": {"type": "string", "enum": SCOPES}, "quote": Q}, "required": ["area", "quote"]}},
    "region": {"type": ["string", "null"], "description": "region/state/province served, null if national"},
    "forges": {"type": "array", "items": {"type": "string"}, "description": "URLs of the body's own GitHub/GitLab/other forge accounts, only from the LINKS"},
    "successor_or_merged_into": {"type": ["string", "null"]},
    "summary_en": {"type": "string", "description": "one sentence in English: what the body does for public administrations"}},
    "required": ["is_public", "does_it_for_pa", "shared_by_several_public_bodies", "subtype", "scope", "summary_en"]}

SYSTEM = """You read the official website of one organisation for a public map of the European bodies that public administrations use to build,
maintain, host or buy IT together: public in-house IT companies, IT consortia, inter-municipal IT associations, shared-service
companies, co-development communities and joint-procurement bodies.
Answer ONLY from the material below, never from memory. Every quote must be copied exactly from the material (it is checked by a
program; a quote that is not found deletes the fact). If the material does not say something, use null / false / [] and an empty quote.
Organisation level only: never write names of persons, e-mail addresses or phone numbers. member_bodies are organisations only.
subtype: consortium (consorzio, Zweckverband, syndicat mixte, consorci, kommunalförbund...), inter-municipal-association
(intercommunale, gemeenschappelijke regeling, association of municipalities that itself provides IT), in-house-shared-service-company
(company owned by several public bodies), single-owner-in-house-company (owned by one public body), co-development-community
(public bodies jointly developing software, e.g. OS2, Dimpact), joint-procurement-body, public-it-agency (a state/regional agency
or department providing IT), association-network (represents members but does not itself build, host or buy IT), not-applicable
(private company or not IT)."""


def material(lead, pages):
    head = f"LEAD: name={lead['name']!r} country={lead['country']} region={lead.get('region')!r} declared_legal_form={lead.get('legal_form_declared') or lead.get('legal_form')!r}"
    parts = [head]
    for p in pages:
        if not p.get("text"):
            parts.append(f"\n=== PAGE {p['url']} : NOT READ (status {p.get('status')})"); continue
        links = [f"{u} | {t}" for u, t in p["links"][:150]]
        parts.append(f"\n=== PAGE {p['url']} (HTTP {p['status']}) TITLE: {p['title']}\n--- TEXT ---\n{p['text'][:MAX_TEXT]}\n--- LINKS (url | anchor) ---\n" + "\n".join(links))
    m = "\n".join(parts)
    return m if len(m) <= MAX_MATERIAL else m[:MAX_MATERIAL] + "\n[material truncated]"


# ------------------------------------------------------------------ 4. check
def check(ans, pages):
    hay = UR.norm_txt(" ".join((p.get("title") or "") + " " + (p.get("text") or "") + " " + " ".join(t for _, t in p.get("links", [])) for p in pages))
    links = {u.rstrip("/").lower() for p in pages for u, _ in p.get("links", [])}
    found = lambda q: bool(q) and len(UR.norm_txt(q)) >= 8 and UR.norm_txt(q) in hay
    checks, out = {}, {"answer": ans}
    for k, qk in (("official_name", "official_name_quote"), ("is_public", "is_public_quote"), ("does_it_for_pa", "does_it_for_pa_quote"),
                  ("shared_by_several_public_bodies", "shared_quote"), ("legal_form", "legal_form_quote"), ("member_count", "member_count_quote")):
        checks[k] = found(ans.get(qk))
    checks["member_bodies"] = [found(m.get("quote")) for m in ans.get("member_bodies") or []]
    checks["scope"] = [found(s.get("quote")) for s in ans.get("scope") or []]
    checks["forges"] = [f.rstrip("/").lower() in links for f in ans.get("forges") or []]
    out["checks"] = checks
    return out


# ------------------------------------------------------------------ run
def load_done():
    done = {}
    if os.path.exists(OUT):
        for l in open(OUT, encoding="utf-8"):
            if l.strip():
                r = json.loads(l); done[r["lead_id"]] = r
    return done


def review(lead):
    UR.wait_memory()
    t0, cost = time.time(), 0.0
    row = {"lead_id": lead["lead_id"], "country": lead["country"], "name": lead["name"], "reviewed": TODAY, "model": MODEL}
    pages, match, urls = [], None, []

    def attempt(cands, given):
        nonlocal pages, match
        for u in cands:
            if u in urls: continue
            urls.append(u)
            ps = gather([u])
            home = next((p for p in ps if p.get("text")), None)
            if not home:
                pages += ps; continue
            match = "given" if given else site_matches(lead, home)
            if match:
                pages = ps; return
            pages += ps[:1]
    if lead.get("url"):
        attempt([lead["url"]], True)
    else:
        if lead.get("url_hint"):
            attempt([lead["url_hint"]], False)
        if not match:
            loc, c = locate(lead); cost += c
            row["located_by"] = LOCATE_MODEL
            attempt(loc, False)
    row["candidate_urls"] = urls
    key = hashlib.sha1(lead["lead_id"].encode()).hexdigest()[:16]
    os.makedirs(RAW, exist_ok=True)
    with open(os.path.join(RAW, key + ".json"), "w", encoding="utf-8") as f: json.dump(pages, f, ensure_ascii=False)
    row["fetched"] = [{"url": p["url"], "status": p.get("status"), "via": p.get("via")} for p in pages]
    home = next((p for p in pages if p.get("text")), None)
    if match and home and len(home["text"]) < 2500 and WALL.search(home.get("title", "") + " " + home["text"]):
        match = None
        row["bot_wall"] = True
    if not match:
        row["status"] = ("not_read" if row.get("bot_wall") else "site_not_found" if not urls else "site_not_matched" if any(p.get("text") for p in pages) else "not_read")
        row["reason"] = "bot wall (anti-robot page), not bypassed" if row.get("bot_wall") else "no candidate site" if not urls else "; ".join(f"{p['url']}: {p.get('status') if not p.get('text') else 'read, does not match the lead'}" for p in pages)
    else:
        row["website"] = next(p["url"] for p in pages if p.get("text"))
        row["site_match"] = match
        ans, c = claude(SYSTEM + "\n\n────────\n\n" + material(lead, pages), READ_SCHEMA, MODEL); cost += c
        row.update({"status": "reviewed", **check(ans, pages)})
    row["cost_usd"] = round(cost, 4)
    row["seconds"] = round(time.time() - t0)
    with _lock:
        with open(OUT, "a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
    a = row.get("answer") or {}
    print(f"{time.strftime('%H:%M:%S')} {lead['country']} {row['status']} {a.get('subtype', '')} {lead['name'][:50]} {row.get('website', '')}", flush=True)
    return row


def load_leads():
    leads, seen = [], set()
    hints = {}
    hp = os.path.join(HERE, "hints-it-mef.jsonl")
    if os.path.exists(hp):
        hints = {h["lead_id"]: h for h in map(json.loads, filter(str.strip, open(hp, encoding="utf-8")))}
    for fn in ("leads-it-mef.jsonl", "leads-seed.jsonl", "leads-existing.jsonl"):
        p = os.path.join(HERE, fn)
        if not os.path.exists(p): continue
        for l in open(p, encoding="utf-8"):
            if l.strip():
                x = json.loads(l)
                if x["lead_id"] not in seen and not x.get("duplicate_of"):
                    h = hints.get(x["lead_id"]) or {}
                    if h.get("url_hint"): x["url_hint"] = h["url_hint"]
                    if h.get("related_ids"): x["related_ids"] = h["related_ids"]
                    seen.add(x["lead_id"]); leads.append(x)
    return leads


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--country", nargs="*"); ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=3); ap.add_argument("--ids", nargs="*")
    ap.add_argument("--retry", action="store_true", help="re-run leads whose last row is not 'reviewed'")
    ap.add_argument("--force", action="store_true", help="with --ids: re-run those leads even if reviewed")
    a = ap.parse_args()
    done = load_done()
    todo = [x for x in load_leads() if (not a.country or x["country"] in a.country) and (not a.ids or x["lead_id"] in a.ids)
            and (x["lead_id"] not in done or (a.retry and done[x["lead_id"]]["status"] != "reviewed") or (a.force and a.ids))]
    todo.sort(key=lambda x: (x["country"] != "IT", x["country"]))
    if a.limit: todo = todo[:a.limit]
    print(f"{len(todo)} leads to review with {MODEL}", flush=True)

    def safe(x):
        try: return review(x)
        except Exception as ex:
            print(f"ERR {x['lead_id']}: {ex}", flush=True)
            if "LLM failed" in str(ex) and re.search(r"usage limit|quota", str(ex), re.I): raise
    with ThreadPoolExecutor(a.workers) as ex:
        list(ex.map(safe, todo))
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
