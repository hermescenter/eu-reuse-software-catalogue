"""Page chrome (header, nav, footer, call to action) and the catalogue/mapping pages.

The two page builders after the marker are taken verbatim from opensource1st's scripts/pages.py at import time
(migration/post_import.py), then rebranded.
"""
from __future__ import annotations

import json
import re

from common import BASE, CONFIG, LEGAL_SITE, LICENSE, REPO, ROOT, SITE_NAME, e, md_inline, paras, table
from seo import graph, head_meta

# Navigation (#33): 5 sections in the top bar; inside a section, tabs for its pages. Every page keeps its URL.
SECTIONS = [
    ("Software", [("Explore", "en/software/"), ("Reuse evidence", "en/reuse/"), ("Improvements in forks", "en/upstreaming/"), ("What changed", "en/changes/")]),
    ("Who", [("Stakeholders", "en/stakeholders/"), ("Countries", "en/countries/"), ("In-house IT companies", "en/in-house/"), ("Who publishes", "en/mapping/")]),
    ("Sources", [("Catalogues", "en/catalogues/"), ("Catalogue health", "en/catalogue-health/"), ("EU OSS Catalogue", "en/eu-oss/"), ("Federation profile", "en/federation/"), ("Data and schemas", "en/data/")]),
    ("Rules", [("Before procurement", "en/legal/")]),
    ("Project", [("Roadmap", "en/roadmap/"), ("Report", "en/report/"), ("Contribute", "en/contribute/"), ("Reproduce", "en/reproduce/"), ("Activity log", "en/log/"),
                 ("Research progress", "en/health/"), ("Statistics", "en/stats/")]),
]
NAV = [(name, pages[0][1]) for name, pages in SECTIONS]


def nav_html(url: str, up: str) -> tuple[str, str]:
    """Top bar links and, when the page belongs to a section with several pages, the section tabs."""
    path = url.replace(BASE + "/", "", 1)
    cur = next((s for s in SECTIONS for _, h in s[1] if path.startswith(h)), SECTIONS[1] if path.startswith("en/publishers/") else None)
    from common import OUT, ROOT   # optional pages (upstreaming, changes) appear in the tabs only when their data exists
    opt = {"en/upstreaming/": ROOT / "mapping" / "upstreaming" / "summary.json", "en/changes/": ROOT / "mapping" / "software" / "changefeed" / "latest.json"}
    live = lambda h: h not in opt or opt[h].exists()
    top = "".join(f'<a href="{up}{p[0][1]}"' + (' aria-current="true"' if cur and cur[0] == n else "") + f'>{e(n)}</a>' for n, p in SECTIONS)
    top += f'<a class="join" href="{up}en/join/">Join</a>'
    tabs = ""
    if cur and len(cur[1]) > 1:
        tabs = ('<nav class="tabs wrap" aria-label="' + e(cur[0]) + '">' + "".join(
            f'<a href="{up}{h}"' + (' aria-current="page"' if path.startswith(h) else "") + f'>{e(n)}</a>' for n, h in cur[1] if live(h)) + "</nav>")
    return top, tabs


def stats_snippet() -> str:
    """Self-hosted, cookieless GoatCounter (#4); empty when site.json has no counter."""
    gc = CONFIG.get("goatcounter", "")
    return (f'<script data-goatcounter="{e(gc)}" async src="{e(gc.replace("/count", "/count.js"))}"></script>' if gc else "")


def cta(t: dict, up: str = "") -> str:
    """Call-to-action block: contribute on GitHub, with your AI agent, join Telegram, legal research."""
    c = t["cta"]
    tg = (f'<a class="btn tg" href="{e(CONFIG["telegram_url"])}" rel="noopener me">✈ {e(c["telegram"])}</a>'
          if CONFIG.get("telegram_url") else "")
    needs = f'<h3>{e(c["needs_h"])}</h3><ul class="needs">' + "".join(f"<li>{e(x)}</li>" for x in c["needs"]) + "</ul>"
    return (f'<section id="contribute" class="cta"><h2>{e(c["h"])}</h2><p>{e(c["p"])}</p>{needs}<div class="btns">'
            f'<a class="btn pri" href="{REPO}" rel="noopener">{e(c["github"])}</a>'
            f'<a class="btn" href="{REPO}/blob/main/AGENTS.md" rel="noopener">{e(c["agents"])}</a>{tg}'
            f'<a class="btn" href="{LEGAL_SITE}/" rel="noopener">{e(c["changelog"])}</a></div></section>')


def shell(title: str, desc: str, url: str, depth: int, body: str, t: dict, avail: list[str], ld: dict, md_href: str = "index.md",
          lang: str = "en", image: str | None = None, image_alt: str | None = None, alternates: list[tuple[str, str]] | None = None) -> str:
    """Page chrome (header, main, footer) shared by every page of the catalogue; English unless ``lang`` is given."""
    up = "../" * depth
    head = head_meta(lang, title, desc, url, avail, ld, md_href, og_lang_alts=bool(alternates), image=image or f"assets/og/{lang}.jpg",
                     image_alt=image_alt, alternates=alternates)
    nav, tabs = nav_html(url, up)
    tg = f' · <a href="{e(CONFIG["telegram_url"])}" rel="noopener">Telegram</a>' if CONFIG.get("telegram_url") else ""
    return f"""<!doctype html>
<html lang="{lang}" dir="ltr">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{url}">{head}
<link rel="icon" href="{up}assets/favicon.svg"><link rel="icon" href="{up}assets/favicon.ico" sizes="32x32"><link rel="stylesheet" href="{up}assets/style.css">
</head>
<body>
<a class="skip" href="#main">{e(t['site']['skip'])}</a>
<header class="top"><div class="wrap row">
<a class="brand" href="{up or './'}"><img src="{up}assets/symbol.svg" alt="" width="32" height="32"><span>{e(t['site']['title'])}</span></a>
<nav class="topnav" aria-label="Sections">{nav}</nav>
</div>{tabs}</header>
<main id="main" class="wrap">
{body}
{cta(t, up)}
</main>
<footer class="foot"><div class="wrap">{e(t['site']['footer'])} · <a href="{REPO}">GitHub</a>{tg} · <a href="{up}en/join/">Join</a> · <a href="{up}en/stats/">Statistics and privacy</a> · <a href="{LEGAL_SITE}/" rel="noopener">Open Source First (legal research)</a></div></footer>
{stats_snippet()}
</body></html>"""


# --- imported from opensource1st scripts/pages.py ---

def catalogues_page(cat: dict, en: dict, avail: list[str], modified: str) -> tuple[str, str, str, str]:
    """Render the catalogue map page; returns (html, markdown-friendly title, desc, url)."""
    url = f"{BASE}/en/catalogues/"
    rows = cat["catalogues"]
    title = "Catalogues of reusable open-source software in EU public administrations | EU Reuse Software Catalogue"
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
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › Catalogues</nav>'
            f'<h1>Catalogues of reusable open-source software</h1><p class="lead">Where EU, national, regional and local administrations publish software for reuse, and how to reach it. '
            f'Data: <a href="{BASE}/api/catalogues.json">JSON</a> · <a href="{REPO}/tree/main/catalogues" rel="noopener">report and CSV on GitHub</a>. '
            f'Counts are those returned by the cited API or page on {e(cat["consulted"])}; <em>n/v</em> means not verified. Compiled by an agent, pending human review. '
            f'How easy each harvested catalogue is to crawl and keep up to date: <a href="../catalogue-health/">catalogue health audit</a>.</p>'
            f'<h2>Summary</h2>{tbl}<h2>Gaps</h2><p>No catalogue was verified for AT, CY, CZ, GR, HR, HU, IE, LT, LV, LU, MT, RO, SK, SI; this is a research gap, not proof of absence. '
            f'Regional catalogues (Spanish autonomous communities, German Länder, Italian regions beyond Developers Italia) are largely unmapped. Help: <a href="{REPO}/issues" rel="noopener">open an issue or pull request</a>.</p>'
            f'<h2>Catalogues</h2>{cards}')
    ld = graph("en", title, desc, url, modified, "CollectionPage", [("EU Reuse Software Catalogue", f"{BASE}/en/"), ("Catalogues", url)], avail,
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
    title = "Who publishes open source? Regions, cities and in-house IT companies in the EU | EU Reuse Software Catalogue"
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
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › Mapping</nav>'
            '<h1>Who publishes open source for reuse?</h1><p class="lead">National governments, regions, the largest cities and publicly owned in-house IT companies in the EU, '
            f'with evidence of open-source publication. Data: <a href="{BASE}/api/mapping.json">JSON</a> · <a href="{REPO}/blob/main/mapping/METHODOLOGY.md" rel="noopener">methodology</a> (repeatable with other LLMs). '
            'Agent-compiled, pending human review. <em>No result</em> is a research gap, not proof of absence; LLM-proposed links count only after being opened and checked.</p>'
            f'<h2>Summary by country</h2>{tbl}<h2>Verified publishers</h2>{rows}'
            f'<h2>Limits</h2><p>Only ChatGPT (and DeepSeek in part) could be used so far; other LLMs are queued (<a href="{REPO}/blob/main/mapping/LLM-REVIEW-TODO.md" rel="noopener">task list</a>). '
            'City lists for some countries are estimates and need checking against official statistics.</p>')
    ld = graph("en", title, desc, url, modified, "CollectionPage", [("EU Reuse Software Catalogue", f"{BASE}/en/"), ("Mapping", url)], avail,
               extra=[{"@type": "Dataset", "@id": f"{url}#dataset", "name": "Open-source publication by EU public administrations and in-house IT companies",
                       "description": desc, "url": url, "license": LICENSE, "isAccessibleForFree": True, "creator": {"@id": f"{BASE}/#org"},
                       "publisher": {"@id": f"{BASE}/#org"}, "spatialCoverage": {"@type": "Place", "name": "European Union"},
                       "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/api/mapping.json"}]}])
    return shell(title, desc, url, 2, body, en, avail, ld), title, desc, url
