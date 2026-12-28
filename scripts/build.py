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

import json, time
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import BASE, CONFIG, DOMAIN, LEGAL_SITE, OUT, REPO, ROOT, SITE_NAME, e, html_to_text, last_modified, merge  # noqa: E402
from pages import catalogues_page, mapping_page, shell  # noqa: E402
LANG_NAMES = {"bg": "Български", "cs": "Čeština", "da": "Dansk", "de": "Deutsch", "el": "Ελληνικά", "en": "English", "es": "Español", "et": "Eesti", "fi": "Suomi", "fr": "Français", "ga": "Gaeilge", "hr": "Hrvatski", "hu": "Magyar", "it": "Italiano", "lt": "Lietuvių", "lv": "Latviešu", "mt": "Malti", "nl": "Nederlands", "pl": "Polski", "pt": "Português", "ro": "Română", "sk": "Slovenčina", "sl": "Slovenščina", "sv": "Svenska"}
from seo import graph, llms_txt, robots, sitemap  # noqa: E402
from views import build_views  # noqa: E402
from legal import legal_view  # noqa: E402
from docs_pages import docs_views  # noqa: E402
from community import join_view, stats_view  # noqa: E402
from activity_log import log_view  # noqa: E402
from reuse import reuse_view  # noqa: E402
from extra_pages import changes_view, upstreaming_view  # noqa: E402
from country_pages import country_views  # noqa: E402


CARD_PATHS = [("software", "en/software/"), ("reuse", "en/reuse/"),            # Software
              ("stakeholders", "en/stakeholders/"), ("mapping", "en/mapping/"),  # Who
              ("catalogues", "en/catalogues/"), ("catalogue-health", "en/catalogue-health/"), ("eu-oss", "en/eu-oss/"),  # Sources
              ("legal", "en/legal/"), ("health", "en/health/")]                # Rules, Project (same order as the menu, #33)


def home_url(lang: str) -> str:
    return f"{BASE}/" if lang == "en" else f"{BASE}/{lang}/"


DOORS = [   # the three doors of the home (#33): key in i18n home.doors, main page, secondary links (card key or i18n key, path)
    ("find", "en/software/", [("cards.reuse", "en/reuse/"), ("cards.legal", "en/legal/"), ("links.changes", "en/changes/")]),
    ("who", "en/stakeholders/", [("cards.catalogues", "en/catalogues/"), ("cards.catalogue-health", "en/catalogue-health/"),
                                 ("cards.eu-oss", "en/eu-oss/"), ("links.upstreaming", "en/upstreaming/")]),
    ("contribute", "en/contribute/", [("links.federation", "en/federation/"), ("links.data", "en/data/"), ("btn_join", "en/join/")]),
]


def _label(h: dict, key: str) -> str:
    """Label of a secondary link: 'cards.<k>' (title of the card), 'links.<k>' or a plain key of home."""
    a, _, b = key.partition(".")
    v = h.get(a, {}).get(b) if b else h.get(a)
    return (v[0] if isinstance(v, list) else v) or key


def doors(h: dict, up: str, nums: dict, fallback: bool) -> str:
    """Three task-based entry points; the numbers in the sentences come from the built data (numbers/current.json), never typed in."""
    out = []
    for key, path, more in DOORS:
        if not (OUT / path / "index.html").exists():
            continue
        title, text, go = h["doors"][key]
        links = " · ".join(f'<a href="{up}{p}">{e(_label(h, k))}</a>' for k, p in more if (OUT / p / "index.html").exists())
        out.append(f'<article class="card door"><h3><a href="{up}{path}">{e(title)}</a></h3><p>{e(text.format(**nums_raw(nums)))}</p>'
                   f'<p><a class="btn pri" href="{up}{path}">{e(go)}</a></p>' + (f'<p class="small">{links}</p>' if links else "") + '</article>')
    return (f'<section class="doors"{" lang=en" if fallback else ""} aria-labelledby="doors-h"><h2 id="doors-h">{e(h["doors_h"])}</h2>'
            f'<div class="grid">{"".join(out)}</div></section>') if out else ""


def home(t: dict, lang: str, langs: list[str], modified: str, nums: dict, fallback: bool = False) -> str:
    """Home page in one language: what the catalogue is, three doors by task (#33), headline numbers, every view, the legal companion."""
    s, h = t["site"], t["home"]
    up = "" if lang == "en" else "../"
    cards = [(h["cards"][k][0], up + path, h["cards"][k][1]) for k, path in CARD_PATHS if (OUT / path / "index.html").exists()]
    items = "".join(f'<article class="card"><h3><a href="{href}">{e(ti)}</a></h3><p>{e(d)}</p></article>' for ti, href, d in cards)
    nums = localize(nums, lang)
    tiles = "".join(f"<div><b>{v}</b>{e(h['numbers'][k])}</div>" for k, v in nums.items() if v and k in h["numbers"])
    tg = CONFIG.get("telegram_url")
    note = f'<p class="note">{e(h["lang_note"])}</p>' if lang != "en" else ""
    switch = '<p class="small langs">' + " · ".join(
        f'<a href="{up}{"" if l == "en" else l + "/"}" hreflang="{l}" lang="{l}">{LANG_NAMES[l]}</a>' for l in langs) + "</p>"
    body = (f'<section class="hero"><h1><img class="logotype" src="{up}assets/logotype.svg" alt="{e(s["title"])}" width="420" height="77"></h1>'
            f'<p class="lead">{e(s["tagline"])}</p>{note}<p>{e(t["hero"]["lead"])}</p></section>'
            + doors(h, up, nums, fallback)
            + f'<section><div class="stats">{tiles}</div>'
            f'<p><a class="btn" href="{up}en/legal/">{e(h["btn_legal"])}</a> '
            f'<a class="btn" href="{up}en/join/">{e(h["btn_join"])}</a>' + (f' <a class="btn tg" href="{e(tg)}" rel="noopener">✈ Telegram</a>' if tg else "") + '</p></section>'
            f'<section><h2>{e(h["views_h"])}</h2><div class="grid">{items}</div></section>'
            f'<section><h2>{e(h["two_h"])}</h2><p>{e(h["two_p"]).replace("Open Source First", f"<a href=\"{LEGAL_SITE}/\" rel=\"noopener\">Open Source First</a>", 1)}</p></section>'
            + switch)
    url = home_url(lang)
    alts = [(l, home_url(l)) for l in langs] + [("x-default", home_url("en"))]
    ld = graph(lang, s["doc_title"], s["description"], url, modified, "WebPage", [(SITE_NAME, url)], langs, image=f"assets/og/{lang}.jpg")
    return shell(s["doc_title"], s["description"], url, 0 if lang == "en" else 1, body, t, langs, ld, lang=lang,
                 image=f"assets/og/{lang}.jpg", image_alt=h["og"]["line"].format(**nums_raw(nums)), alternates=alts)


SEP = {"en": ",", "ga": ",", "mt": ",", "de": ".", "it": ".", "es": ".", "nl": ".", "da": ".", "el": ".", "pt": "\u00a0", "ro": ".",
       "hr": ".", "sl": ".", "fr": "\u202f", "sv": "\u00a0", "fi": "\u00a0", "cs": "\u00a0", "sk": "\u00a0", "pl": "\u00a0",
       "hu": "\u00a0", "bg": "\u00a0", "et": "\u00a0", "lv": "\u00a0", "lt": "\u00a0"}


def localize(nums: dict, lang: str) -> dict:
    """Thousands separator of the language (34,867 · 34.867 · 34 867)."""
    return {k: (v.replace(",", SEP.get(lang, ",")) if v else v) for k, v in nums.items()}


def nums_raw(nums: dict) -> dict:
    return {k: (v or "") for k, v in nums.items()}


def numbers() -> dict:
    """Headline counts for the home page and the social cards, read from the built JSON (missing files are skipped)."""
    def n(rel, key):
        try:
            d = json.loads((OUT / rel).read_text("utf-8"))
        except (OSError, ValueError):
            return None
        v = d.get(key) if isinstance(d, dict) else d
        return v if isinstance(v, list) else None
    sw, cats, st, lg = n("api/software.json", "items"), n("api/catalogues.json", "catalogues"), n("api/stakeholders.json", "records"), n("api/legal.json", "countries")
    eu27 = {"AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "ES", "FI", "FR", "GR", "HR", "HU", "IE", "IT", "LT", "LU", "LV", "MT",
            "NL", "PL", "PT", "RO", "SE", "SI", "SK"}
    countries = len({cc for s in sw or [] for cc in (s.get("c") or s.get("countries") or []) if cc in eu27})
    try:   # catalogues and forges actually harvested (Track S), not only the curated list
        harvested = len([c for c in json.loads((ROOT / "mapping" / "software" / "build-stats.json").read_text("utf-8"))["listings_per_catalogue"]
                         if not c.startswith("url-review")])   # url-review*: automated page reading and the forge orgs it found, not catalogues
    except (OSError, ValueError, KeyError):
        harvested = 0
    f = lambda v: f"{len(v):,}" if v else None
    return {"software": f(sw), "catalogues": f"{max(harvested, len(cats or [])):,}" if (harvested or cats) else None,
            "bodies": f(st), "legal": f(lg), "countries": str(countries) if countries else None}


NUM_DEFS = {   # the headline numbers: one definition each, used by the home, the social cards and the pinned Telegram post
    "software": "software records in mapping/software/software.jsonl (one per software, listings in several catalogues merged)",
    "catalogues": "catalogues and forges actually harvested (Track S), or the curated list if longer; url-review* not counted",
    "bodies": "public bodies, in-house companies and associations in the stakeholder register",
    "legal": "jurisdictions with a legal summary imported from Open Source First",
    "countries": "EU Member States with at least one software record",
}


def record_numbers(nums: dict, modified: str) -> None:
    """numbers/current.json (raw integers + definitions) and numbers/history.jsonl (one line per change).
    The single place the headline numbers live; brand/og.py and tools/telegram_pinned.py read it."""
    d = ROOT / "numbers"; d.mkdir(exist_ok=True)
    raw = {k: int(str(v).replace(",", "")) if v else None for k, v in nums.items()}
    cur = {"updated": modified, "numbers": raw, "definitions": NUM_DEFS, "site": "https://eureuse.eu/api/numbers.json"}
    hist = d / "history.jsonl"
    last = None
    if hist.exists():
        lines = [l for l in hist.read_text("utf-8").splitlines() if l.strip()]
        last = json.loads(lines[-1])["numbers"] if lines else None
    if raw != last:
        with hist.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"date": time.strftime("%Y-%m-%d"), "numbers": raw}) + "\n")
    (d / "current.json").write_text(json.dumps(cur, indent=1) + "\n", "utf-8")
    shutil.copy(hist, OUT / "api" / "numbers-history.jsonl")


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
    (OUT / "schemas").mkdir(exist_ok=True)   # data dictionary (#28): JSON Schemas served at their $id
    for f in (ROOT / "schemas").glob("*.schema.json"):
        shutil.copy(f, OUT / "schemas" / f.name)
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
    for extra in (upstreaming_view, changes_view):   # optional pages: skipped when their data is missing or unreadable
        try:
            v = extra(en, avail, modified)
            if v:
                views.append(v)
        except Exception as ex:
            import traceback
            traceback.print_exc()
            print(f"{extra.__name__} skipped: {ex}")
    try:
        views += country_views(en, avail, modified)   # countries, publishers, in-house bodies (#45)
    except Exception:
        import traceback
        traceback.print_exc()
        print("country_views skipped")
    views += (rv if isinstance(rv, list) else [rv] if rv else []) + ([lv] if lv else []) + [join_view(en, avail, modified), stats_view(en, avail, modified), log_view(en, avail, modified)] + docs_views(en, avail, modified)
    pages += [v["page"] for v in views]
    llms += [v["llms"] for v in views if v.get("llms")]

    langs = ["en"] + sorted(p.stem for p in (ROOT / "i18n").glob("*.json") if p.stem != "en" and p.stem in LANG_NAMES)
    nums = numbers()
    for lang in langs:
        raw = en if lang == "en" else json.loads((ROOT / "i18n" / f"{lang}.json").read_text("utf-8"))
        t = merge(en, raw)   # a string not translated yet falls back to English (marked lang=en)
        html = home(t, lang, langs, modified, nums, fallback="doors" not in raw.get("home", {}))
        d = OUT if lang == "en" else OUT / lang
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(html, "utf-8")
        (d / "index.md").write_text(f"# {t['site']['title']}\n\nURL: {home_url(lang)} · Language: {lang} · Updated: {modified}\n\n{html_to_text(html)}\n", "utf-8")
        if lang != "en":
            pages.append({"loc": home_url(lang), "lastmod": modified, "priority": "0.9", "freq": "weekly",
                          "alternates": [(l, home_url(l)) for l in langs], "image": f"{BASE}/assets/og/{lang}.jpg"})
    pages[0].update({"alternates": [(l, home_url(l)) for l in langs], "image": f"{BASE}/assets/og/en.jpg"})
    (OUT / "api" / "numbers.json").write_text(json.dumps(nums), "utf-8")
    record_numbers(nums, modified)
    (OUT / "en").mkdir(exist_ok=True)
    (OUT / "en" / "index.html").write_text(  # /en/ existed under opensource1st breadcrumbs; keep it as an alias of home
        f'<!doctype html><meta charset="utf-8"><title>{e(SITE_NAME)}</title><link rel="canonical" href="{BASE}/">'
        f'<meta http-equiv="refresh" content="0; url=../"><a href="../">{e(SITE_NAME)}</a>', "utf-8")

    (OUT / "404.html").write_text(  # GitHub Pages serves it for any missing path; not indexed
        f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta name="robots" content="noindex"><title>Page not found | {e(SITE_NAME)}</title><link rel="stylesheet" href="/assets/style.css">'
        f'<main class="wrap"><h1>Page not found</h1><p>This page does not exist (any more). Try the <a href="/">home page</a>, '
        f'<a href="/en/software/">the software</a> or <a href="/en/catalogues/">the catalogues</a>.</p></main></html>', "utf-8")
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
