#!/usr/bin/env python3
"""Build the EU Reuse Software Catalogue static site into ``_site/``.

Reads the catalogue data (``catalogues/``, ``mapping/``, ``research/queue/``, ``docs/EU-OSS-IMPROVEMENT-PLAN.md``) and
``i18n/en.json`` (page chrome) and writes:

* ``index.html`` (home, also served at ``en/``), ``en/catalogues/``, ``en/mapping/``;
* the data views ``en/software/``, ``en/stakeholders/``, ``en/health/``, ``en/catalogue-health/``, ``en/eu-oss/`` (+ ``plan/``)
  with their JSON/CSV downloads (scripts/views.py, catalogue_health.py, eu_oss.py);
* ``api/catalogues.{json,csv}``, ``api/mapping.json``, ``sitemap.xml``, ``robots.txt``, ``llms.txt``, ``.nojekyll``.

Every page keeps the URL it had under opensource1st (``/en/software/`` …) so old links redirect one to one.
Standalone: no file of the legal research (countries/, data.json, i18n/<lang>) is needed.
"""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import BASE, CONFIG, DOMAIN, LEGAL_SITE, OUT, REPO, ROOT, SITE_NAME, e, html_to_text, last_modified  # noqa: E402
from pages import catalogues_page, mapping_page, shell  # noqa: E402
from seo import graph, llms_txt, robots, sitemap  # noqa: E402
from views import build_views  # noqa: E402
from legal import legal_view  # noqa: E402
from community import join_view, stats_view  # noqa: E402
from activity_log import log_view  # noqa: E402
from reuse import reuse_view  # noqa: E402


def home(en: dict, avail: list[str], modified: str, cards: list[tuple[str, str, str]], numbers: list[tuple[str, object]]) -> str:
    """Home page: what the catalogue is, the views, the link to the legal research."""
    s = en["site"]
    items = "".join(f'<article class="card"><h3><a href="{h}">{e(t)}</a></h3><p>{e(d)}</p></article>' for t, h, d in cards)
    tiles = "".join(f"<div><b>{v}</b>{e(k)}</div>" for k, v in numbers if v)
    tg = CONFIG.get("telegram_url")
    body = (f'<section class="hero"><h1><img class="logotype" src="assets/logotype.svg" alt="{e(s["title"])}" width="420" height="77"></h1>'
            f'<p class="lead">{e(s["tagline"])}</p><p>{e(en["hero"]["lead"])}</p><div class="stats">{tiles}</div>'
            f'<p><a class="btn pri" href="en/software/">Explore software</a> <a class="btn" href="en/legal/">How to buy software in your country</a> '
            f'<a class="btn" href="en/join/">Join</a>' + (f' <a class="btn tg" href="{e(tg)}" rel="noopener">✈ Telegram</a>' if tg else "") + '</p></section>'
            f'<section><h2>Views</h2><div class="grid">{items}</div></section>'
            f'<section><h2>Two projects, one goal</h2><p>The rules on evaluating software before procurement '
            f'(reuse first, comparative assessment, market consultation) are researched country by country in '
            f'<a href="{LEGAL_SITE}/" rel="noopener">Open Source First</a>; this catalogue shows what can be reused. '
            f'Country procedures will be shown here once reviewed by a national expert; they are guidance, not legal advice.</p></section>')
    ld = graph("en", s["doc_title"], s["description"], f"{BASE}/", modified, "WebPage", [(SITE_NAME, f"{BASE}/")], avail)
    return shell(s["doc_title"], s["description"], f"{BASE}/", 0, body, en, avail, ld)


def numbers() -> list[tuple[str, object]]:
    """Headline counts for the home page, read from the built JSON (missing files are skipped)."""
    def n(rel, key):
        try:
            d = json.loads((OUT / rel).read_text("utf-8"))
        except (OSError, ValueError):
            return None
        v = d.get(key) if isinstance(d, dict) else d
        return f"{len(v):,}" if isinstance(v, list) else None
    return [("software records", n("api/software.json", "items")), ("catalogues", n("api/catalogues.json", "catalogues")),
            ("public bodies and organisations", n("api/stakeholders.json", "records")),
            ("jurisdictions (legal rules)", n("api/legal.json", "countries"))]


def main() -> int:
    en = json.loads((ROOT / "i18n" / "en.json").read_text("utf-8"))
    avail = ["en"]
    modified = last_modified("2026-12-14")
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    (OUT / "api").mkdir(parents=True)
    pages: list[dict] = [{"loc": f"{BASE}/", "lastmod": modified, "priority": "1.0", "freq": "weekly"}]
    llms: list[str] = []

    cat = json.loads((ROOT / "catalogues" / "catalogues.json").read_text("utf-8"))
    (OUT / "en" / "catalogues").mkdir(parents=True)
    khtml, ktitle, kdesc, kurl = catalogues_page(cat, en, avail, modified)
    (OUT / "en" / "catalogues" / "index.html").write_text(khtml, "utf-8")
    (OUT / "en" / "catalogues" / "index.md").write_text(f"# {ktitle}\n\nURL: {kurl} · Language: en · Consulted: {cat['consulted']}\n\n{html_to_text(khtml)}\n", "utf-8")
    shutil.copy(ROOT / "catalogues" / "catalogues.json", OUT / "api" / "catalogues.json")
    shutil.copy(ROOT / "catalogues" / "catalogues.csv", OUT / "api" / "catalogues.csv")
    pages.append({"loc": kurl, "lastmod": cat["consulted"], "priority": "0.8"})
    llms.append(f"- [Catalogues]({kurl}) · [Markdown]({kurl}index.md) · [JSON]({BASE}/api/catalogues.json) · [CSV]({BASE}/api/catalogues.csv): {kdesc}")

    ents = [json.loads(l) for f in sorted((ROOT / "mapping" / "data").glob("entities-*.jsonl"))
            for l in f.read_text("utf-8").splitlines() if l.strip()]
    if ents:
        (OUT / "en" / "mapping").mkdir(parents=True)
        mhtml, mtitle, mdesc, murl = mapping_page(ents, en, avail, modified)
        (OUT / "en" / "mapping" / "index.html").write_text(mhtml, "utf-8")
        (OUT / "en" / "mapping" / "index.md").write_text(f"# {mtitle}\n\nURL: {murl} · Language: en\n\n{html_to_text(mhtml)}\n", "utf-8")
        (OUT / "api" / "mapping.json").write_text(json.dumps({"license": "CC BY 4.0", "entities": ents}, ensure_ascii=False), "utf-8")
        pages.append({"loc": murl, "lastmod": modified, "priority": "0.7"})
        llms.append(f"- [Who publishes open source]({murl}) · [Markdown]({murl}index.md) · [JSON]({BASE}/api/mapping.json): {mdesc}")

    views = build_views(en, avail, modified)
    lv = legal_view(en, avail, modified)
    rv = reuse_view(en, avail, modified)
    views += ([rv] if rv else []) + ([lv] if lv else []) + [join_view(en, avail, modified), stats_view(en, avail, modified), log_view(en, avail, modified)]
    pages += [v["page"] for v in views]
    llms += [v["llms"] for v in views]

    cards = [("Explore software", "en/software/", "Every software listed by the catalogues, matched across them: duplicates, mirrors, forks, variants."),
             ("Reuse evidence", "en/reuse/", "Open-source software and the public bodies that reuse it, found by reading every lead URL, each with its evidence quote."),
             ("Stakeholders", "en/stakeholders/", "Public bodies, in-house IT companies and associations that publish or use the software."),
             ("Catalogues", "en/catalogues/", "Where administrations publish software for reuse, and how to reach it."),
             ("Mapping", "en/mapping/", "Regions, cities and in-house IT companies with verified open-source publication."),
             ("How to buy software in your country", "en/legal/", "The rules before procurement in each EU country (reuse first, comparative assessment), summarised from Open Source First."),
             ("Catalogue health", "en/catalogue-health/", "How easy each catalogue is to crawl and keep up to date."),
             ("EU OSS Catalogue", "en/eu-oss/", "What the EU OSS Catalogue covers, what is missing and why."),
             ("Research health", "en/health/", "Operations log, access failures and open issues.")]
    cards = [c for c in cards if (OUT / c[1] / "index.html").exists()]
    html = home(en, avail, modified, cards, numbers())
    (OUT / "index.html").write_text(html, "utf-8")
    (OUT / "index.md").write_text(f"# {SITE_NAME}\n\nURL: {BASE}/ · Updated: {modified}\n\n{html_to_text(html)}\n", "utf-8")
    (OUT / "en").mkdir(exist_ok=True)
    (OUT / "en" / "index.html").write_text(  # /en/ existed under opensource1st breadcrumbs; keep it as an alias of home
        f'<!doctype html><meta charset="utf-8"><title>{e(SITE_NAME)}</title><link rel="canonical" href="{BASE}/">'
        f'<meta http-equiv="refresh" content="0; url=../"><a href="../">{e(SITE_NAME)}</a>', "utf-8")

    if CONFIG.get("indexnow_key"):
        (OUT / f"{CONFIG['indexnow_key']}.txt").write_text(CONFIG["indexnow_key"] + "\n")
    if DOMAIN:
        (OUT / "CNAME").write_text(DOMAIN + "\n")
    (OUT / ".nojekyll").write_text("")
    (OUT / "sitemap.xml").write_text(sitemap(pages), "utf-8")
    (OUT / "robots.txt").write_text(robots(), "utf-8")
    (OUT / "llms.txt").write_text(llms_txt(en, modified, llms), "utf-8")
    print(f"built {len(pages)} pages into {OUT.relative_to(ROOT)}/ ({REPO})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
