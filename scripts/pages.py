"""Page types besides the language editions: country analyses, changelog, call-to-action block."""
from __future__ import annotations

import json
import re

from common import BASE, CONFIG, LICENSE, REPO, ROOT, e, md_inline, paras, table
from seo import dataset_node, graph, head_meta

SECTION_LABELS = [
    ("scope_and_addressees", "Scope and addressees"), ("core_obligation", "Core obligation"),
    ("binding_force", "Binding force"), ("justification_and_exceptions", "Justification and exceptions"),
    ("oversight_and_enforcement", "Oversight and enforcement"),
    ("interplay_with_procurement_law", "Interplay with procurement law"),
    ("regional_and_local_level", "Regional and local level"), ("practice_and_evidence", "Practice and evidence"),
]
LEGAL_FORCE = {"in-force": "InForce", "repealed": "NotInForce", "pending": "NotInForce", "not-yet-in-force": "NotInForce"}


def cta(t: dict, up: str = "") -> str:
    """Call-to-action block: contribute on GitHub, with your AI agent, join Telegram, changelog."""
    c = t["cta"]
    tg = (f'<a class="btn tg" href="{e(CONFIG["telegram_url"])}" rel="noopener me">✈ {e(c["telegram"])}</a>'
          if CONFIG.get("telegram_url") else "")
    needs = f'<h3>{e(c["needs_h"])}</h3><ul class="needs">' + "".join(f"<li>{e(x)}</li>" for x in c["needs"]) + "</ul>"
    return (f'<section id="contribute" class="cta"><h2>{e(c["h"])}</h2><p>{e(c["p"])}</p>{needs}<div class="btns">'
            f'<a class="btn pri" href="{REPO}" rel="noopener">{e(c["github"])}</a>'
            f'<a class="btn" href="{REPO}/blob/main/AGENTS.md" rel="noopener">{e(c["agents"])}</a>{tg}'
            f'<a class="btn" href="{up}en/changelog/" hreflang="en">{e(c["changelog"])}</a></div></section>')


def shell(title: str, desc: str, url: str, depth: int, body: str, t: dict, avail: list[str], ld: dict, md_href: str = "index.md") -> str:
    """Minimal English page chrome (header, main, footer) for country and changelog pages."""
    up = "../" * depth
    head = head_meta("en", title, desc, url, avail, ld, md_href, og_lang_alts=False)
    return f"""<!doctype html>
<html lang="en" dir="ltr">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">{head}
<link rel="icon" href="{up}assets/favicon.svg"><link rel="stylesheet" href="{up}assets/style.css">
</head>
<body>
<a class="skip" href="#main">{e(t['site']['skip'])}</a>
<header class="top"><div class="wrap row">
<a class="brand" href="{up}en/"><span class="logo">OS<sup>1st</sup></span><span>{e(t['site']['title'])}</span></a>
<nav class="topnav"><a href="{up}en/#matrix">Matrix</a><a href="{up}en/catalogues/">Catalogues</a><a href="{up}en/mapping/">Mapping</a><a href="{up}en/software/">Explore</a><a href="{up}en/stakeholders/">Stakeholders</a><a href="{up}en/health/">Health</a><a href="{up}en/catalogue-health/">Catalogue health</a><a href="{up}en/eu-oss/">EU OSS</a><a href="{up}en/changelog/">Changelog</a><a href="{up}en/#contribute">Contribute</a></nav>
</div></header>
<main id="main" class="wrap">
{body}
{cta(t, up)}
</main>
<footer class="foot"><div class="wrap">{e(t['site']['footer'])} · <a href="{REPO}">GitHub</a> · <a href="{up}en/changelog/">Changelog</a></div></footer>
</body></html>"""


def source_index(data: dict, en: dict) -> dict[str, tuple[str, str, str]]:
    """Map source id -> (type label, title, url) from data.json and en.json."""
    urls = dict(data["refs"])
    return {k: (v[0], v[1], urls[k]) for k, v in en["refs"]["items"].items() if k in urls}


def country_page(c: dict, data: dict, en: dict, avail: list[str], modified: str, order: list[dict]) -> tuple[str, str, str, dict]:
    """Render one country analysis. Returns (html, title, description, record for the API)."""
    code, name, lc = c["code"], c["name"], c["code"].lower()
    url = f"{BASE}/en/country/{lc}/"
    mx = en["matrix"]["countries"].get(code)
    cat = en["matrix"]["cat"]
    srcs = source_index(data, en)
    title = f"{name} — pre-market software evaluation in public procurement: legal analysis | Open Source First"
    desc = c["summary"] if len(c["summary"]) <= 300 else c["summary"][:297].rstrip() + "…"
    reviewed = c["status"] == "human-reviewed"
    banner = ("" if reviewed else
              '<p class="note"><strong>Agent-drafted analysis, not yet human-reviewed.</strong> Every claim is tied to an official '
              'source below; please check against the primary text before relying on it. This is a preliminary legal mapping, not legal advice.</p>')
    mcats = next((x["cats"] for x in data["countries"] if x["code"] == code), c["categories"])
    tags = "".join(f'<span class="tag t{x}" title="{e(cat[x])}">{x}</span>' for x in mcats)
    proposed_cats = ("" if sorted(mcats) == sorted(c["categories"]) else
                     " <span class=small>(analysis suggests: " + "".join(f'<span class="tag t{x}">{x}</span>' for x in c["categories"]) + ", pending review)</span>")
    facts = (f'<dl class="facts"><div><dt>Category</dt><dd>{tags} {e(" · ".join(cat[x] for x in mcats))}{proposed_cats}</dd></div>'
             + (f'<div><dt>Binding force (matrix)</dt><dd>{e(mx["force"])}</dd></div>' if mx else "")
             + f'<div><dt>Confidence</dt><dd>{e(c["confidence"])}</dd></div>'
             f'<div><dt>Status</dt><dd>{e(c["status"])}</dd></div>'
             f'<div><dt>Last verified</dt><dd><time datetime="{c["last_verified"]}">{c["last_verified"]}</time></dd></div></dl>')
    matrix_row = (f'<h2>Matrix entry</h2><p>{e(mx["req"])}</p><p class="small">Evidence: {e(mx["evidence"])}. '
                  f'Review result: <strong>{e(c["existing_entry_check"]["verdict"])}</strong>. {md_inline(c["existing_entry_check"]["notes"])}</p>'
                  if mx else f'<h2>Matrix entry</h2><p class="small">{md_inline(c["existing_entry_check"]["notes"])}</p>')
    prop = c["existing_entry_check"].get("proposed_text")
    if prop:
        matrix_row += (f'<p class="note"><strong>Proposed matrix text (pending human review):</strong> {md_inline(prop)}</p>')
    secs = "".join(f'<section id="{k}"><h2>{lab}</h2>{paras(c["analysis"][k])}</section>' for k, lab in SECTION_LABELS)
    ins_rows = "".join(
        f'<tr id="i-{e(i["id"])}"><td><a href="{e(i["url"])}" rel="noopener" hreflang="{e(i["official_language"])}">{md_inline(i["title"])}</a>'
        f'<br><span class="small">{md_inline(i["citation"])}</span></td><td>{e(i["type"])}</td><td>{e(i["binding"])}</td>'
        f'<td>{e(i["status"])}{(" · " + e(i["in_force_from"])) if i.get("in_force_from") else ""}</td><td>{paras(i["provision"])}</td></tr>'
        for i in c["instruments"])
    ins = ('<section id="instruments"><h2>Legal instruments</h2><div class="tw"><table class="ins"><thead><tr><th scope=col>Instrument</th>'
           '<th scope=col>Type</th><th scope=col>Binding</th><th scope=col>Status · in force</th><th scope=col>What it provides</th></tr></thead>'
           f'<tbody>{ins_rows}</tbody></table></div></section>')
    oq = "".join(f"<li>{md_inline(q)}</li>" for q in c["open_questions"])
    used = [s for s in c.get("sources", []) if s in srcs]
    src_items = "".join(f'<li id="ref-{s}"><span class="rid">{s}</span> {e(srcs[s][0])}: <a href="{e(srcs[s][2])}" rel="noopener">{e(srcs[s][1])} ↗</a></li>' for s in used)
    src_items += "".join(f'<li id="ref-{e(n["id"])}"><span class="rid">{e(n["id"])}</span> {e(n.get("type", "Source"))}: '
                         f'<a href="{e(n["url"])}" rel="noopener">{e(n["title"])} ↗</a> <span class="small">(consulted {e(n["consulted"])})</span></li>'
                         for n in c.get("new_sources", []))
    i = next(k for k, x in enumerate(order) if x["code"] == code)
    prev_c, next_c = order[i - 1], order[(i + 1) % len(order)]
    nav = (f'<nav class="pn" aria-label="Country navigation"><a href="../{prev_c["code"].lower()}/">← {e(prev_c["name"])}</a> '
           f'<a href="../../#matrix">All jurisdictions</a> <a href="../{next_c["code"].lower()}/">{e(next_c["name"])} →</a></nav>')
    issue = f'{REPO}/issues/new?title={re.sub(r"[^A-Za-z0-9]+", "+", f"[{code}] correction: ")}'
    rel = analyses_for(code)
    related = ("" if not rel else '<section id="related"><h2>Related analyses</h2><ul>' + "".join(
        f'<li><a href="../../../{x["path"]}" hreflang="{x["lang"]}" lang="{x["lang"]}">{e(x["title"])}</a> <span class="small">({x["lang"]}, {x["date"]}; {e(x["status"])})</span></li>' for x in rel) + "</ul></section>")
    contrib = (f'<section id="improve"><h2>Improve this analysis</h2><p>Found an error or a newer text? '
               f'<a href="{issue}" rel="noopener">Open an issue</a> or <a href="{REPO}/edit/main/countries/{code}.json" rel="noopener">edit the data file</a>. '
               f'AI agents: follow <a href="{REPO}/blob/main/AGENTS.md" rel="noopener">AGENTS.md</a> and the '
               f'<a href="{REPO}/blob/main/research/prompts/country-agent.md" rel="noopener">country prompt</a>. '
               f'Machine-readable: <a href="{BASE}/api/countries/{lc}.json">JSON</a> · <a href="index.md">Markdown</a>.</p></section>')
    body = (f'<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">Open Source First</a> › <a href="../../#matrix">Country analyses</a> › {e(name)}</nav>'
            f'<article class="country"><header><p class="kick">Legal analysis · {e(code)}</p><h1>{e(name)}: what must be assessed before buying software</h1>'
            f'<p class="lead">{e(c["summary"])}</p>{facts}{banner}</header>{matrix_row}{secs}{ins}'
            f'<section id="open-questions"><h2>Open research questions</h2><ul>{oq}</ul></section>'
            f'<section id="sources"><h2>Sources</h2><ol class="refs">{src_items}</ol></section>{related}{contrib}</article>{nav}')
    leg = [{"@type": "Legislation", "@id": f"{url}#{x['id']}", "name": x["title"], "legislationIdentifier": x["citation"],
            "legislationType": x["type"], "url": x["url"], "inLanguage": x["official_language"],
            "legislationLegalForce": LEGAL_FORCE[x["status"]],
            **({"legislationDate": x["in_force_from"]} if x.get("in_force_from") else {})} for x in c["instruments"]]
    crumbs = [("Open Source First", f"{BASE}/en/"), ("Country analyses", f"{BASE}/en/#matrix"), (name, url)]
    ld = graph("en", title, desc, url, c["last_verified"], "Article", crumbs, avail, extra=leg,
               page_extra={"mentions": [{"@id": x["@id"]} for x in leg], "datePublished": data["snapshot"],
                           "spatialCoverage": {"@type": "Place", "name": name}, "articleSection": "Legal analysis",
                           "keywords": [name, "public procurement", "open source", "software reuse", "ICT approval"],
                           "citation": [x["url"] for x in c["instruments"]]})
    return shell(title, desc, url, 3, body, en, avail, ld), title, desc, c


def parse_changelog(md: str, fallback_date: str) -> list[dict]:
    """Parse research/CHANGELOG.md (## heading per release, bullets beneath) into entries."""
    out = []
    for blk in re.split(r"(?m)^## ", md)[1:]:
        head, _, rest = blk.partition("\n")
        m = re.search(r"\d{4}-\d{2}-\d{2}", head)
        slug = re.sub(r"[^a-z0-9]+", "-", head.lower()).strip("-")
        items = [ln[2:].strip() for ln in rest.split("\n") if ln.startswith("- ")]
        html = "<ul>" + "".join(f"<li>{md_inline(x)}</li>" for x in items) + "</ul>"
        out.append({"id": slug, "title": head.strip(), "date": m[0] if m else fallback_date, "html": html})
    return out


def changelog_page(entries: list[dict], en: dict, data: dict, avail: list[str], modified: str) -> tuple[str, str, str]:
    """Render the changelog page."""
    url = f"{BASE}/en/changelog/"
    title = "Changelog — Open Source First"
    desc = "What changed in the Open Source First research: new jurisdictions, corrected entries, added sources and translations."
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">Open Source First</a> › Changelog</nav>'
            f'<h1>Changelog</h1><p class="lead">Every change to the research, data and translations. Subscribe: <a href="{BASE}/changelog.atom">Atom feed</a>. '
            f'Full history: <a href="{REPO}/commits/main" rel="noopener">git log</a>.</p>'
            + "".join(f'<section id="{x["id"]}"><h2>{e(x["title"])}</h2>{x["html"]}</section>' for x in entries))
    ld = graph("en", title, desc, url, modified, "CollectionPage", [("Open Source First", f"{BASE}/en/"), ("Changelog", url)], avail)
    return shell(title, desc, url, 2, body, en, avail, ld), title, desc


def analyses_for(code: str) -> list[dict]:
    """Standalone analyses (``analyses/analyses.json``) that relate to one jurisdiction."""
    f = ROOT / "analyses" / "analyses.json"
    return [a for a in json.loads(f.read_text("utf-8")) if a["country"] == code] if f.exists() else []


def analysis_page(a: dict, avail: list[str], modified: str) -> tuple[str, str]:
    """Patch a self-contained analysis HTML for publication: canonical/OG absolute URLs, JSON-LD, robots, site bar.

    Returns (html, absolute url). The document body is left as authored.
    """
    src = (ROOT / "analyses" / a["slug"] / "index.html").read_text("utf-8")
    url = f"{BASE}/{a['path']}"
    img = f"{url}cover.jpg"
    leg = [{"@type": "Legislation", "@id": f"{url}#{i}", "name": x["name"], "legislationIdentifier": x["id"], "url": x["url"],
            "inLanguage": a["lang"], "legislationLegalForce": x["force"]} for i, x in enumerate(a.get("about", []))]
    ld = graph(a["lang"], a["title"], a["description"], url, a["date"], "Article",
               [("Open Source First", f"{BASE}/"), ("Italia", f"{BASE}/en/country/{a['country'].lower()}/"), (a["title"], url)], avail, extra=leg,
               page_extra={"mentions": [{"@id": x["@id"]} for x in leg], "datePublished": a["date"], "articleSection": "Analysis",
                           "image": {"@type": "ImageObject", "url": img, "width": 1200, "height": 630}})
    head = (f'<link rel="canonical" href="{url}"><meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">'
            f'<link rel="alternate" type="text/markdown" href="index.md" title="Markdown">'
            f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")}</script>')
    out = src.replace("</head>", head + "</head>", 1)
    out = out.replace('content="01_CAD_476_Analisi_open_source.html"', f'content="{url}"').replace('content="cover.jpg"', f'content="{img}"')
    bar = (f'<div style="background:#0f1f4d;color:#fff;font:14px system-ui,sans-serif;padding:8px 16px;display:flex;gap:16px;flex-wrap:wrap">'
           f'<a style="color:#ffd34d" href="../../../">Open Source First</a><a style="color:#dbe4ff" href="../../../en/country/{a["country"].lower()}/">Italia: analisi giuridica (EN)</a>'
           f'<a style="color:#dbe4ff" href="{REPO}" rel="noopener">Contribuisci su GitHub</a></div>')
    out = out.replace("<body>", "<body>" + bar, 1)
    return out, url


def catalogues_page(cat: dict, en: dict, avail: list[str], modified: str) -> tuple[str, str, str, str]:
    """Render the catalogue map page; returns (html, markdown-friendly title, desc, url)."""
    url = f"{BASE}/en/catalogues/"
    rows = cat["catalogues"]
    title = "Catalogues of reusable open-source software in EU public administrations | Open Source First"
    desc = (f"{len(rows)} catalogues, forges and registries of public-sector software reuse across EU, national, regional and local level: "
            "owners, access points (web, API, git, open data), entry counts and legal basis. Verified " + cat["consulted"] + ".")
    def has_api(r):
        return "yes" if any("API" in a for a in r["access"]) else "no"
    tbl = table(["Catalogue", "Country", "Level", "Entries", "API", "Status"],
                [[f'<a href="#{e(r["id"])}">{e(r["name"])}</a>', e(r["country"]), e(r["level"]), e(r["count"]), has_api(r), e(r["status"])] for r in rows])
    cards = "".join(
        f'<section id="{e(r["id"])}"><h3>{e(r["name"])}</h3><dl class="facts">'
        f'<div><dt>Owner</dt><dd>{e(r["owner"])}</dd></div><div><dt>Level / country</dt><dd>{e(r["level"])} · {e(r["country"])}</dd></div>'
        f'<div><dt>URL</dt><dd><a href="{e(r["url"])}" rel="noopener">{e(r["url"])}</a></dd></div>'
        f'<div><dt>Access points</dt><dd>{e("; ".join(r["access"]))}</dd></div><div><dt>Lists</dt><dd>{e(r["lists"])}</dd></div>'
        f'<div><dt>Entries</dt><dd>{e(r["count"])} <span class="small">({e(r["count_basis"])})</span></dd></div>'
        f'<div><dt>Metadata</dt><dd>{e(r["metadata"])}</dd></div><div><dt>Legal basis / policy</dt><dd>{e(r["policy"])}</dd></div>'
        f'<div><dt>Status</dt><dd>{e(r["status"])} <span class="small">(consulted {e(r["consulted"])})</span></dd></div></dl>'
        + (f'<p class="small">{e(r["notes"])}</p>' if r["notes"] else "") + "</section>" for r in rows)
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">Open Source First</a> › Catalogues</nav>'
            f'<h1>Catalogues of reusable open-source software</h1><p class="lead">Where EU, national, regional and local administrations publish software for reuse, and how to reach it. '
            f'Data: <a href="{BASE}/api/catalogues.json">JSON</a> · <a href="{REPO}/tree/main/catalogues" rel="noopener">report and CSV on GitHub</a>. '
            f'Counts are those returned by the cited API or page on {e(cat["consulted"])}; <em>n/v</em> means not verified. Compiled by an agent, pending human review. '
            f'How easy each harvested catalogue is to crawl and keep up to date: <a href="../catalogue-health/">catalogue health audit</a>.</p>'
            f'<h2>Summary</h2>{tbl}<h2>Gaps</h2><p>No catalogue was verified for AT, CY, CZ, GR, HR, HU, IE, LT, LV, LU, MT, RO, SK, SI; this is a research gap, not proof of absence. '
            f'Regional catalogues (Spanish autonomous communities, German Länder, Italian regions beyond Developers Italia) are largely unmapped. Help: <a href="{REPO}/issues" rel="noopener">open an issue or pull request</a>.</p>'
            f'<h2>Catalogues</h2>{cards}')
    ld = graph("en", title, desc, url, modified, "CollectionPage", [("Open Source First", f"{BASE}/en/"), ("Catalogues", url)], avail,
               extra=[{"@type": "Dataset", "@id": f"{url}#dataset", "name": "Catalogues of reusable open-source software in EU public administrations",
                       "description": desc, "url": url, "dateModified": cat["consulted"], "license": LICENSE, "isAccessibleForFree": True,
                       "creator": {"@id": f"{BASE}/#org"}, "publisher": {"@id": f"{BASE}/#org"},
                       "keywords": ["open source", "software reuse", "public sector", "code repository", "publiccode.yml", "EU"],
                       "spatialCoverage": {"@type": "Place", "name": "European Union"},
                       "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/api/catalogues.json"},
                                        {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": f"{BASE}/api/catalogues.csv"}]}])
    return shell(title, desc, url, 2, body, en, avail, ld), title, desc, url


def mapping_page(ents: list[dict], en: dict, avail: list[str], modified: str) -> tuple[str, str, str, str]:
    """Render the regional/city/in-house open-source publication map from mapping/data/entities-*.jsonl."""
    url = f"{BASE}/en/mapping/"
    title = "Who publishes open source? Regions, cities and in-house IT companies in the EU | Open Source First"
    by: dict[str, dict] = {}
    for x in ents:
        c = by.setdefault(x["country"], {"n": 0, "pub": 0, "cand": 0, "inh": 0, "inh_pub": 0})
        c["n"] += 1
        c["pub"] += x["oss_status"] == "publishes" and x["level"] != "inhouse"
        c["cand"] += x["oss_status"] == "candidate"
        if x["level"] == "inhouse":
            c["inh"] += 1
            c["inh_pub"] += x["oss_status"] == "publishes"
    tot = {k: sum(v[k] for v in by.values()) for k in ("n", "pub", "cand", "inh", "inh_pub")}
    desc = (f"{tot['n']} public bodies and in-house IT companies mapped across {len(by)} countries; {tot['pub']} administrations and {tot['inh_pub']} in-house companies "
            "with verified open-source publication. Method reproducible with any LLM; unverified claims are not published as fact.")
    tbl = table(["Country", "Entities", "Publish OSS (verified)", "Candidates", "In-house companies", "…publishing OSS"],
                [[e(k), v["n"], v["pub"], v["cand"], v["inh"], v["inh_pub"]] for k, v in sorted(by.items())] +
                [["<strong>Total</strong>", tot["n"], tot["pub"], tot["cand"], tot["inh"], tot["inh_pub"]]])
    pubs = sorted((x for x in ents if x["oss_status"] == "publishes"), key=lambda x: (x["country"], x["level"], x["name"]))
    def links(x):
        return " ".join(f'<a href="{e(u)}" rel="noopener">{e(u.split("//")[-1])}</a>' for u in x.get("forge_urls", [])[:3])
    rows = table(["Country", "Level", "Body", "Forge / catalogue"], [[e(x["country"]), e(x["level"]), e(x["name"]), links(x)] for x in pubs])
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">Open Source First</a> › Mapping</nav>'
            '<h1>Who publishes open source for reuse?</h1><p class="lead">National governments, regions, the largest cities and publicly owned in-house IT companies in the EU, '
            f'with evidence of open-source publication. Data: <a href="{BASE}/api/mapping.json">JSON</a> · <a href="{REPO}/blob/main/mapping/METHODOLOGY.md" rel="noopener">methodology</a> (repeatable with other LLMs). '
            'Agent-compiled, pending human review. <em>No result</em> is a research gap, not proof of absence; LLM-proposed links count only after being opened and checked.</p>'
            f'<h2>Summary by country</h2>{tbl}<h2>Verified publishers</h2>{rows}'
            f'<h2>Limits</h2><p>Only ChatGPT (and DeepSeek in part) could be used so far; other LLMs are queued (<a href="{REPO}/blob/main/mapping/LLM-REVIEW-TODO.md" rel="noopener">task list</a>). '
            'City lists for some countries are estimates and need checking against official statistics.</p>')
    ld = graph("en", title, desc, url, modified, "CollectionPage", [("Open Source First", f"{BASE}/en/"), ("Mapping", url)], avail,
               extra=[{"@type": "Dataset", "@id": f"{url}#dataset", "name": "Open-source publication by EU public administrations and in-house IT companies",
                       "description": desc, "url": url, "license": LICENSE, "isAccessibleForFree": True, "creator": {"@id": f"{BASE}/#org"},
                       "publisher": {"@id": f"{BASE}/#org"}, "spatialCoverage": {"@type": "Place", "name": "European Union"},
                       "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/api/mapping.json"}]}])
    return shell(title, desc, url, 2, body, en, avail, ld), title, desc, url
