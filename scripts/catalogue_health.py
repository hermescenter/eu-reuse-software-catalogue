"""Catalogue health view (/en/catalogue-health/): how easy each software catalogue is to crawl and keep up to date.

Reads ``mapping/catalogue-audit/audit.json`` (stage ``catalogue-audit``) and writes the page, its Markdown twin and
``_site/api/catalogue-audit.json``. Everything is rendered at build time as HTML tables and lists (readable without
JavaScript and in the Markdown twin); ``assets/views.js`` only adds column sorting to ``table.sortable``.
Missing or partial input must never break the site build: without the audit file the page says so.
"""
from __future__ import annotations

import collections

from common import BASE, REPO, e
from seo import graph
from eu_oss import write_page
from views import MAP, bars, dump, load, tiles, write

AUD = MAP / "catalogue-audit"
SHORT = {"api": "API", "bulk": "Bulk", "pagination": "Pages", "rate_limits": "Rate", "bot_access": "Bots", "server_rendered": "No JS", "discovery": "Sitemap",
         "incremental": "Delta", "stable_ids": "IDs", "std_metadata": "Std meta", "repo_urls": "Repos", "licences": "Licence", "maintainer": "Maint.",
         "categories": "Categ.", "multilingual": "Lang.", "metadata_licence": "Meta lic.", "federation": "EU fed.", "contact": "Contact"}
BAND = {"good": "ok", "fair": "warn", "needs work": "bad"}
SCORE_TXT = {2: "good", 1: "partial", 0: "missing", None: "not applicable / not measured"}


def cell(score, title: str) -> str:
    """Heatmap cell: one hue, darker = better; the value is always printed (never colour alone)."""
    cls = {2: "h5", 1: "h3", 0: "h1"}.get(score, "h0")
    txt = "·" if score is None else str(score)
    return f'<td class="{cls}" title="{e(title)}">{txt}</td>'


def catalogue_health_view(en: dict, avail: list[str], modified: str) -> dict:
    aud = load(AUD / "audit.json", None)
    url = f"{BASE}/en/catalogue-health/"
    title = "Catalogue health: how easy is each software catalogue to crawl and keep up to date | EU Reuse Software Catalogue"
    crumbs = '<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › <a href="../catalogues/">Sources</a> › Catalogue health</nav>'
    if not aud or not aud.get("catalogues"):
        body = crumbs + "<h1>Catalogue health</h1><p class=\"note\">The catalogue audit has not been generated yet (stage <code>catalogue-audit</code>).</p>"
        desc = "Audit of public-sector software catalogues: not generated yet."
        ld = graph("en", title, desc, url, modified, "WebPage", [("EU Reuse Software Catalogue", f"{BASE}/en/"), ("Health", f"{BASE}/en/health/"), ("Catalogue health", url)], avail)
        return write("catalogue-health", title, desc, url, body, en, avail, ld, "0.5", f"- [Catalogue health]({url}): not generated yet")
    dump("api/catalogue-audit.json", aud)
    fed = load(AUD / "federation-readiness.json", None)
    if fed: dump("api/federation-readiness.json", fed)
    org = load(MAP / "software" / "origin-summary.json", None)
    if org: dump("api/origin-summary.json", org)
    rows = sorted(aud["catalogues"], key=lambda r: (-(r["score"] or 0), r["id"]))
    crit = aud["criteria"]
    agg = aud["aggregate"]
    groups = aud["groups"]
    sc = sorted(r["score"] for r in rows if r["score"] is not None)
    bands = collections.Counter(r["band"] for r in rows)
    nrec = sum(len(r["recommendations"]) for r in rows)
    nhigh = sum(1 for r in rows for x in r["recommendations"] if x["priority"] == "high")
    gen = aud.get("generated", "")

    # 1. scorecard (sortable)
    def gs(r, g):
        v = r["group_scores"].get(g)
        return f'<td data-v="{-1 if v is None else v}">{"–" if v is None else v}</td>'
    sc_rows = "".join(
        f'<tr><th scope=row data-v="{e(r["name"])}"><a href="{e(r["id"])}/">{e(r["name"])}</a><br><span class="small" style="font-weight:400">{e(r["maintainer"])}</span></th>'
        f'<td>{e(r["country"])}</td><td>{e(r["kind"])}</td><td data-v="{r["metrics"]["listings"]}">{r["metrics"]["listings"]:,}{" *" if r.get("partial") else ""}</td>'
        f'<td data-v="{r["score"] or 0}"><b>{r["score"]}</b> <span class="st {BAND.get(r["band"], "")}">{e(r["band"] or "")}</span></td>'
        + "".join(gs(r, g) for g in groups)
        + f'<td data-v="{sum(1 for x in r["recommendations"] if x["priority"] == "high")}">{sum(1 for x in r["recommendations"] if x["priority"] == "high")}</td>'
        f'<td>{e(r["recommendations"][0]["title"]) if r["recommendations"] else "–"}</td></tr>' for r in rows)
    scorecard = ('<div class="tw"><table class="sortable"><caption class="small" style="text-align:left;padding:8px 12px">Click a column header to sort. '
                 'Score = points / (2 × applicable criteria) × 100; group columns use the same formula. * = harvest still running (partial data).</caption><thead><tr>'
                 '<th scope=col>Catalogue</th><th scope=col>Country</th><th scope=col>Kind</th><th scope=col>Listings</th><th scope=col>Score</th>'
                 + "".join(f'<th scope=col>{e(v)}</th>' for v in groups.values())
                 + '<th scope=col>High-priority recommendations</th><th scope=col>Top recommendation</th></tr></thead>'
                 f'<tbody>{sc_rows}</tbody></table></div>')

    # 2. heatmap: catalogues x criteria (0/1/2 printed in every cell)
    th = "".join(f'<th scope=col title="{e(c["label"])}">{e(SHORT.get(c["id"], c["id"]))}</th>' for c in crit)
    hm_rows = "".join(
        f'<tr><th scope=row><a href="{e(r["id"])}/">{e(r["id"])}</a></th>'
        + "".join(cell(r["criteria"][c["id"]]["score"], f'{r["name"]} · {c["label"]}: {SCORE_TXT.get(r["criteria"][c["id"]]["score"])} — {r["criteria"][c["id"]]["evidence"][:140]}') for c in crit)
        + f'<td><b>{r["score"]}</b></td></tr>' for r in rows)
    legend = ('<p class="small">Cells: <b>2</b> good · <b>1</b> partial · <b>0</b> missing or blocking · <b>·</b> not applicable or not measured. Darker = better; the value is printed in every cell and the evidence is in the tooltip and on each catalogue’s page. Columns: '
              + " · ".join(f'<b>{e(SHORT.get(c["id"], c["id"]))}</b> {e(c["label"])}' for c in crit) + ".</p>")
    heat = (f'<div class="tw"><table class="hm"><caption>Score per criterion and catalogue ({len(rows)} catalogues × {len(crit)} criteria)</caption>'
            f'<thead><tr><th scope=col>Catalogue</th>{th}<th scope=col>Score</th></tr></thead><tbody>{hm_rows}</tbody></table></div>' + legend)

    # 3. most common improvement areas
    common = sorted(agg.items(), key=lambda x: -x[1]["recommended_to"])
    areas = bars([(a["label"], a["recommended_to"]) for _, a in common], "Catalogues that receive a recommendation, per criterion", total=len(rows))
    high = bars([(a["label"], a["high_priority_for"]) for _, a in sorted(agg.items(), key=lambda x: -x[1]["high_priority_for"]) if a["high_priority_for"]],
                "Catalogues for which the criterion is a high-priority recommendation", total=len(rows))
    crit_tab = "".join(f'<tr><th scope=row>{e(a["label"])}</th><td>{e(groups[a["group"]])}</td><td>{a["measured"]}</td><td>{a["good"]}</td><td>{a["partial"]}</td><td>{a["missing"]}</td><td>{"–" if a["mean"] is None else a["mean"]}</td></tr>'
                       for _, a in common)

    # 4. per-catalogue details
    def src(u):
        return f' <a href="{e(u)}" rel="noopener">source</a>' if u else ""

    def det(r):
        fr = "".join(
            f'<tr><td>{e(next((c["label"] for c in crit if c["id"] == k), k))}</td><td>{"·" if v["score"] is None else v["score"]}</td>'
            f'<td>{e(v["evidence"])}{src(v.get("url"))}</td>'
            f'<td>{e(v.get("date") or "")}</td><td class="small">{e(v.get("source") or "")}</td></tr>' for k, v in r["criteria"].items())
        extra = "".join(f'<li>{e(f["text"])}' + (f' <a href="{e(f["url"])}" rel="noopener">source</a>' if f.get("url") else "") + f' <span class="small">({e(f.get("date") or "")})</span></li>'
                        for f in r["findings"] if f.get("score") is None)
        recs = "".join(f'<li><b>{e(x["title"])}</b> <span class="st {"bad" if x["priority"] == "high" else "warn" if x["priority"] == "medium" else ""}">{e(x["priority"])}</span><br>'
                       f'{e(x["action"])}<br><span class="small">Why: {e(x["why_now"])} Benefit: {e(x["benefit"])}</span></li>' for x in r["recommendations"])
        langs = ", ".join(r["languages"]) or "en"
        draft = f'{REPO}/blob/main/outreach/catalogue-recommendations/{r["id"]}.en.md'
        return (f'<p class="lead">{e(r["country"])} · score <b>{r["score"]}</b>/100 '
                f'<span class="st {BAND.get(r["band"], "")}">{e(r["band"] or "")}</span> · {len(r["recommendations"])} recommendations</p>'
                f'<dl class="facts"><div><dt>Maintainer</dt><dd>{e(r["maintainer"])}</dd></div><div><dt>Catalogue</dt><dd><a href="{e(r["url"])}" rel="noopener">{e(r["url"])}</a></dd></div>'
                f'<div><dt>Kind</dt><dd>{e(r["kind"])} ({e(r["platform"])})</dd></div><div><dt>Listings read</dt><dd>{r["metrics"]["listings"]:,} (harvest {e(r.get("harvest_date") or "n/a")})</dd></div>'
                + (f'<div><dt>Contact page</dt><dd><a href="{e(r["contact_page"])}" rel="noopener">{e(r["contact_page"])}</a></dd></div>' if r.get("contact_page") else "")
                + f'<div><dt>Outreach draft</dt><dd><a href="{e(draft)}" rel="noopener">English</a> (+ {e(langs)}; not sent)</dd></div></dl>'
                + (f'<p class="note">{e(r["partial"])}.</p>' if r.get("partial") else "")
                + f'<h4>Recommendations (prioritised)</h4><ol>{recs or "<li>None: every measured criterion is good.</li>"}</ol>'
                + (f'<h4>Other findings</h4><ul>{extra}</ul>' if extra else "")
                + '<h4>Evidence per criterion</h4><div class="tw"><table><thead><tr><th scope=col>Criterion</th><th scope=col>Score</th><th scope=col>Evidence</th><th scope=col>Date</th><th scope=col>Source</th></tr></thead>'
                f'<tbody>{fr}</tbody></table></div>')
    pages = []
    for r in rows:
        u = f"{url}{r['id']}/"
        t_ = f"{r['name']}: catalogue health | EU Reuse Software Catalogue"
        d_ = (f"{r['name']} ({r['country']}): machine-reuse score {r['score']}/100 on {len(crit)} criteria, with dated evidence and "
              f"{len(r['recommendations'])} prioritised recommendations.")
        b_ = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../../">EU Reuse Software Catalogue</a> › <a href="../../catalogues/">Sources</a> › '
              f'<a href="../">Catalogue health</a> › {e(r["name"])}</nav><h1>{e(r["name"])}</h1>' + det(r)
              + f'<p class="small">All catalogues: <a href="../#scorecard">scorecard</a> · <a href="../#heatmap">heatmap</a> · data: <a href="{BASE}/api/catalogue-audit.json">JSON</a>.</p>')
        ld_ = graph("en", t_, d_, u, modified, "WebPage", [("EU Reuse Software Catalogue", f"{BASE}/en/"), ("Catalogue health", url), (r["name"], u)], avail)
        pages.append(write_page(f"catalogue-health/{r['id']}", 3, t_, d_, u, b_, en, avail, ld_, "0.4", ""))
    # the old in-page anchors (#c-<id>, used by outreach drafts) stay, as a list linking to each catalogue's page
    details = '<ul class="cols">' + "".join(
        f'<li id="c-{e(r["id"])}"><a href="{e(r["id"])}/">{e(r["name"])}</a> · {e(r["country"])} · <b>{r["score"]}</b> '
        f'<span class="st {BAND.get(r["band"], "")}">{e(r["band"] or "")}</span> · {len(r["recommendations"])} recommendations</li>'
        for r in sorted(rows, key=lambda r: r["name"].lower())) + "</ul>"

    best, worst = rows[0], rows[-1]
    body = (crumbs + '<h1>Catalogue health: how easy is each software catalogue to crawl and keep up to date?</h1>'
            f'<p class="lead">We harvested {len(rows)} public-sector software catalogues, registries, forges and GitHub organisations. This page scores each one on {len(crit)} criteria '
            'that decide whether others (public bodies, the EU OSS Catalogue, researchers) can reuse it by machine and keep their copy current, with dated evidence and prioritised recommendations. '
            f'Generated {e(gen)}. Data: <a href="{BASE}/api/catalogue-audit.json">JSON</a> · method: <a href="{REPO}/blob/main/mapping/catalogue-audit/README.md" rel="noopener">README</a>.</p>'
            '<p class="note">Scores describe machine reusability as we measured it, not the value of a catalogue or of the software it lists. A low score often reflects a reasonable local choice. '
            f'Corrections are welcome through <a href="{REPO}/issues" rel="noopener">GitHub issues</a>. Outreach drafts to the maintainers exist but nothing has been sent. '
            'GitHub organisations are scored only on what the organisation controls (metadata, licences, links, federation); the GitHub platform itself is not scored.</p>'
            + tiles([("catalogues audited", len(rows)), ("median score", f"{sc[len(sc) // 2]}/100"), ("good (≥ 75)", bands.get("good", 0)), ("fair (50–74)", bands.get("fair", 0)),
                     ("needs work (< 50)", bands.get("needs work", 0)), ("recommendations", nrec), ("high priority", nhigh)])
            + f'<p>Highest score: <a href="{e(best["id"])}/">{e(best["name"])}</a> ({best["score"]}). Lowest: <a href="{e(worst["id"])}/">{e(worst["name"])}</a> ({worst["score"]}).</p>'
            + eu_oss_section()
            + '<section id="areas"><h2>Most common improvement areas</h2><div class="grid2">'
            f'<div class="card"><h3>Recommended to how many catalogues</h3>{areas}</div><div class="card"><h3>High-priority recommendations</h3>{high}</div></div>'
            '<div class="tw"><table class="sortable"><thead><tr><th scope=col>Criterion</th><th scope=col>Group</th><th scope=col>Measured</th><th scope=col>Good</th><th scope=col>Partial</th><th scope=col>Missing</th><th scope=col>Mean score</th></tr></thead>'
            f'<tbody>{crit_tab}</tbody></table></div></section>'
            f'<section id="scorecard"><h2>Scorecard</h2>{scorecard}</section>'
            f'<section id="heatmap"><h2>Criteria heatmap</h2>{heat}</section>'
            f'<section id="catalogues"><h2>Findings and recommendations per catalogue</h2><p class="small">Each catalogue has its own page with the evidence (with date and source file) behind every score, and the recommendations in priority order.</p>{details}</section>')
    desc = (f"Audit of {len(rows)} public-sector software catalogues and forges: {len(crit)} criteria (API, bulk export, rate limits, bot blocks, change feeds, SPDX licences, "
            f"repository links, federation with the EU OSS Catalogue…), median score {sc[len(sc) // 2]}/100, {nrec} evidence-based recommendations.")
    ld = graph("en", title, desc, url, modified, "WebPage", [("EU Reuse Software Catalogue", f"{BASE}/en/"), ("Health", f"{BASE}/en/health/"), ("Catalogue health", url)], avail,
               extra=[{"@type": "Dataset", "@id": f"{url}#dataset", "name": "Crawlability and freshness audit of public-sector software catalogues", "description": desc,
                       "url": url, "dateModified": modified, "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True,
                       "creator": {"@id": f"{BASE}/#org"}, "publisher": {"@id": f"{BASE}/#org"},
                       "variableMeasured": [c["label"] for c in crit],
                       "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/api/catalogue-audit.json"}]}])
    return [write("catalogue-health", title, desc, url, body, en, avail, ld, "0.5",
                 f"- [Catalogue health]({url}) · [Markdown]({url}index.md) · [JSON]({BASE}/api/catalogue-audit.json): crawlability and freshness audit of {len(rows)} software catalogues, scores, evidence and recommendations")] + pages


def eu_oss_section() -> str:
    """Coverage of the EU OSS Catalogue (stage eu-oss-coverage); empty string when not generated."""
    cov = load(MAP / "eu-oss" / "coverage.json", None)
    if not cov:
        return ""
    dump("api/eu-oss-coverage.json", cov)
    s = cov["summary"]
    doc = f"{REPO}/blob/main/mapping/eu-oss/"
    ctry = [c for c in cov["countries"] if c["software"] >= 25]
    by_country = bars([(c["country"], round(c["share_pct"] or 0)) for c in sorted(ctry, key=lambda c: -(c["share_pct"] or 0))],
                      "Share of software records present in the EU OSS Catalogue, per country (percent)", unit=" %")
    cur = [c for c in cov["catalogues"] if c["kind"] in ("catalogue", "registry", "aggregator") or c["federation"].startswith("federated")]
    by_cat = bars([(c["name"], round(c["share_pct"] or 0)) for c in sorted(cur, key=lambda c: -(c["share_pct"] or 0))],
                  "Share of each catalogue's software present in the EU OSS Catalogue (percent)", unit=" %")
    sync = "".join(f'<tr><th scope=row>{e(r["label"])}</th><td>{r["unique_urls"]}</td><td>{r["in_eu_oss"]}</td><td style="white-space:nowrap">{r["share_pct"]} %</td>'
                   f'<td class="small">{e("; ".join(f"{k}: {v}" for k, v in r["missing_reasons"].items()))}</td></tr>'
                   for r in cov["sync_loss"] if r.get("unique_urls"))
    cats = "".join(f'<tr><th scope=row data-v="{e(c["name"])}">{e(c["name"])}</th><td>{e(c["country"] or "")}</td><td>{e(c["federation"])}</td>'
                   f'<td data-v="{c["software"]}">{c["software"]:,}</td><td data-v="{c["in_eu_oss"]}">{c["in_eu_oss"]:,}</td><td data-v="{c["share_pct"] or 0}">{c["share_pct"]} %</td></tr>'
                   for c in cov["catalogues"])
    miss = "".join(f'<li>{e(r["name"])} <span class="small">({e(", ".join(r["curated_catalogues"]))})</span></li>' for r in cov["missing_important"]["top"][:15])
    st = cov["stale"]
    return ('<section id="eu-oss"><h2>Coverage of the EU OSS Catalogue</h2>'
            f'<p>How much of what we harvested is in the <a href="https://interoperable-europe.ec.europa.eu/eu-oss-catalogue" rel="noopener">EU Open Source Solutions Catalogue</a>, which sources feed it, and what is lost on the way. '
            f'The catalogue pulls a daily list of repositories from {s["providers"]} providers and reads each repository\'s publiccode.yml (<a href="{doc}HOW-IT-WORKS.md" rel="noopener">how it works</a>, '
            f'<a href="{doc}GAPS.md" rel="noopener">gaps report</a>, data: <a href="{BASE}/api/eu-oss-coverage.json">JSON</a>). Generated {e(cov["generated"])}. Not listed is a research gap, not proof of absence.</p>'
            '<p><strong>Full view: <a href="../eu-oss/">EU OSS Catalogue coverage</a></strong>: status and reason for every software record, per country and catalogue, frozen entries, lost fields, pre-market capabilities, downloads, and the <a href="../eu-oss/plan/">improvement plan</a>.</p>'
            + tiles([("EU OSS solutions", s["eu_oss_listings"]), ("providers", s["providers"]), ("our catalogues federated", s["catalogues_federated"]),
                     ("reached only indirectly", s["catalogues_indirect"]), ("curated active software missing", s["curated_active_missing"]),
                     ("entries without valid publiccode.yml", f'{st["publiccode_invalid_pct"]} %')])
            + '<div class="grid2">'
            f'<div class="card"><h3>Share of software in the EU OSS Catalogue, by country</h3><p class="small">Countries with at least 25 software records in our harvest; countries at 0 % are omitted: {e(", ".join(c["country"] for c in ctry if not c["in_eu_oss"]))}. Forge-heavy countries (FR, NL) list many repositories that are not products.</p>{by_country}</div>'
            f'<div class="card"><h3>Share per curated or federated catalogue</h3>{by_cat}</div></div>'
            '<h3>Sync loss: provider list → EU OSS Catalogue</h3><div class="tw"><table><thead><tr><th scope=col>Provider</th><th scope=col>URLs in its list</th><th scope=col>In EU OSS</th><th scope=col>Share</th><th scope=col>Why the rest is missing</th></tr></thead>'
            f'<tbody>{sync}</tbody></table></div>'
            f'<h3>Most-listed software that is not in the EU OSS Catalogue</h3><p class="small">Active software listed in the most curated catalogues; full list in the gaps report.</p><ol>{miss}</ol>'
            f'<details class="card"><summary>All catalogues: federation status and share</summary><div class="tw"><table class="sortable"><thead><tr><th scope=col>Catalogue</th><th scope=col>Country</th><th scope=col>Federation</th><th scope=col>Software</th><th scope=col>In EU OSS</th><th scope=col>Share</th></tr></thead><tbody>{cats}</tbody></table></div></details>'
            '</section>')
