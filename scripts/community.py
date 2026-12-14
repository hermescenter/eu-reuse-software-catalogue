"""Community pages (#4, #5): join and support (issue forms, Telegram, embeddable badges) and statistics/privacy."""
from __future__ import annotations

import html as H

from common import BASE, CONFIG, REPO, SITE_NAME, OUT, e, html_to_text
from pages import shell
from seo import graph

BADGES = [("supporter", "Organisations that support the project (after the join request is accepted)."),
          ("contributor", "People and organisations that contributed data, corrections or code."),
          ("listed", "Software projects listed in the catalogue: link the badge to your software page."),
          ("catalogue", "Catalogue owners whose catalogue is harvested and audited here.")]


def _write(slug: str, title: str, desc: str, body: str, en: dict, avail: list[str], modified: str, prio: str) -> dict:
    url = f"{BASE}/en/{slug}/"
    ld = graph("en", title, desc, url, modified, "WebPage", [(SITE_NAME, f"{BASE}/"), (title.split(" | ")[0], url)], avail)
    page = shell(title, desc, url, 2, body, en, avail, ld)
    d = OUT / "en" / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(page, "utf-8")
    (d / "index.md").write_text(f"# {title}\n\nURL: {url} · Language: en\n\n{html_to_text(page)}\n", "utf-8")
    return {"page": {"loc": url, "lastmod": modified, "priority": prio}, "llms": f"- [{title.split(' | ')[0]}]({url}): {desc}"}


def join_view(en: dict, avail: list[str], modified: str) -> dict:
    tg = CONFIG.get("telegram_url")
    tg_btn = (f'<a class="btn tg" href="{e(tg)}" rel="noopener">✈ Join the Telegram channel</a>' if tg
              else '<span class="small">Telegram channel: coming soon.</span>')
    rows = "".join(
        f'<tr><td><img src="../../assets/badges/{b}.svg" alt="EU Reuse: {b}" height="20"></td><td>{e(why)}</td>'
        f'<td><code>{H.escape(f"[![EU Reuse: {b}]({BASE}/assets/badges/{b}.svg)]({BASE}/)")}</code></td></tr>' for b, why in BADGES)
    snippet = f'<a href="{BASE}/"><img src="{BASE}/assets/badges/supporter.svg" alt="EU Reuse: supporter"></a>'
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › Join</nav>'
            '<h1>Join and support the catalogue</h1>'
            '<p class="lead">The catalogue grows when public bodies, catalogue maintainers, communities and researchers take part. '
            'Joining is free and binds you to nothing: it means sharing the goal of making public-sector software easy to find and reuse before anything is bought.</p>'
            f'<p><a class="btn pri" href="{REPO}/issues/new?template=join.yml" rel="noopener">Join as an organisation (GitHub form)</a> '
            f'<a class="btn" href="{REPO}/issues/new?template=report.yml" rel="noopener">Report a missing catalogue, software or error</a> {tg_btn}</p>'
            '<h2>What you can do</h2><ul>'
            '<li><b>Catalogue maintainers</b>: check how your catalogue is read (<a href="../catalogue-health/">catalogue health</a>) and tell us about export APIs or changes.</li>'
            '<li><b>Public bodies and in-house IT companies</b>: tell us where you publish software and which software you reuse.</li>'
            '<li><b>Developers and AI agents</b>: pick a task from the <a href="' + REPO + '/blob/main/research/queue/QUEUE.md" rel="noopener">work queue</a> '
            'and follow <a href="' + REPO + '/blob/main/AGENTS.md" rel="noopener">AGENTS.md</a>: every stage of the pipeline can be re-run by anyone.</li>'
            '<li><b>Lawyers and researchers</b>: the legal rules are researched in <a href="../legal/">Open Source First</a>; corrections go there.</li></ul>'
            '<h2>Organisations that support the project</h2><div class="tw"><table><thead><tr><th>Organisation</th><th>Type</th><th>Since</th></tr></thead><tbody>'
            '<tr><td><a href="https://www.hermescenter.org/" rel="noopener">Hermes Center for Transparency and Digital Human Rights</a></td><td>association, promoter</td><td>December 2026</td></tr>'
            f'<tr><td colspan=3><b>Your organisation?</b> <a href="{REPO}/issues/new?template=join.yml" rel="noopener">Join here</a>: we check that the request comes from the organisation, then add name, logo and link and announce it in the channel.</td></tr>'
            '</tbody></table></div>'
            '<h2>Collaboration badges</h2><p>Show that you take part. The badges are served by this site (no third-party tracker); paste the Markdown in a README or the HTML in a page.</p>'
            f'<div class="tw"><table><thead><tr><th>Badge</th><th>For</th><th>Markdown</th></tr></thead><tbody>{rows}</tbody></table></div>'
            f'<p class="small">HTML: <code>{H.escape(snippet)}</code>. '
            f'Logos and the identity kit: <a href="{REPO}/tree/main/brand" rel="noopener">brand/</a> (CC BY 4.0).</p>')
    return _write("join", "Join and support | EU Reuse Software Catalogue",
                  "How organisations and people can join the EU Reuse Software Catalogue: join form, reports, Telegram, collaboration badges.",
                  body, en, avail, modified, "0.6")


def stats_view(en: dict, avail: list[str], modified: str) -> dict:
    gc = CONFIG.get("goatcounter", "")
    dash = gc.replace("/count", "/") if gc else ""
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › Statistics and privacy</nav>'
            '<h1>Statistics and privacy</h1>'
            + (f'<p class="lead">Visits are counted with a self-hosted <a href="https://www.goatcounter.com/" rel="noopener">GoatCounter</a> on Hermes Center\'s server. '
               f'The dashboard is public: <a href="{e(dash)}" rel="noopener">{e(dash)}</a>.</p>' if gc else '<p class="lead">Visit statistics are not active yet.</p>')
            + '<h2>What is counted</h2><ul><li>No cookies, no fingerprinting, no IP address stored: only aggregate counts per page and day.</li>'
              '<li>Recorded: page path, referrer, browser and screen size class, country/region from the IP (DB-IP City Lite, CC BY 4.0) without keeping the IP.</li>'
              '<li>Browsers sending Do Not Track or Global Privacy Control are not counted.</li>'
              '<li>Nothing is shared with third parties. The site is hosted on GitHub Pages, which keeps its own technical logs (GitHub privacy statement).</li></ul>'
              f'<h2>Data controller</h2><p>Hermes Center for Transparency and Digital Human Rights. Questions: <a href="{REPO}/issues" rel="noopener">GitHub issues</a>.</p>')
    return _write("stats", "Statistics and privacy | EU Reuse Software Catalogue",
                  "Cookieless, self-hosted visit statistics of the EU Reuse Software Catalogue (public dashboard) and privacy notice.",
                  body, en, avail, modified, "0.3")
