"""Two small pages built from machine-made files, each optional (the page is skipped when its data is missing):

    mapping/upstreaming/{summary.json,classified.jsonl[,analysis.jsonl]} -> /en/upstreaming/ + /api/upstreaming/   (#39)
    mapping/software/changefeed/{latest.json,feed.xml,changes-*.jsonl}   -> /en/changes/     + /api/changes/

Both stream their JSONL inputs line by line; the pages carry a summary and a bounded table, the full data is in /api/.
"""
from __future__ import annotations

import collections
import json
import shutil

from common import BASE, FEED, OUT, REPO, ROOT, SITE_NAME, e, html_to_text, table
from pages import shell
from seo import graph
from views import bars, mask, tiles

UPD = ROOT / "mapping" / "upstreaming"
CHD = ROOT / "mapping" / "software" / "changefeed"
TOP_FORKS = 150          # rows in the table of forks (the rest is in /api/upstreaming/forks.jsonl)
TOP_UPSTREAMS = 25
MAX_ANALYSED = 60        # analysed forks shown with their candidate changes

CLASS_LABEL = {"code": "program code", "tests": "tests", "config-deploy": "configuration and deployment", "dependencies": "dependencies",
               "branding-theme": "branding and theme", "translations": "translations", "docs": "documentation", "data": "data files",
               "other": "other files", "no-file-change": "no file changed (merge commits only)"}
UPSTREAMABLE = {"yes": "could go upstream", "partly": "partly", "no": "specific to the fork", "unknown": "not clear"}
KIND_LABEL = {
    "software-new": "new software", "software-removed": "software no longer in the index", "source-added": "software listed by one more source",
    "source-removed": "software no longer listed by a source", "listing-added": "new listing", "listing-removed": "listing removed",
    "licence-changed": "licence changed", "status-changed": "status changed", "archived-changed": "archived or restored",
    "name-changed": "name changed", "repo-changed": "repository changed", "homepage-changed": "home page changed",
    "description-changed": "description changed", "listing-licence-changed": "licence changed in a listing",
    "listing-status-changed": "status changed in a listing", "relation-new": "new relation (copy, fork, variant…)",
    "relation-changed": "relation changed", "relation-removed": "relation removed", "software-merged": "records merged (our matching)",
    "software-split": "record split (our matching)", "software-reidentified": "record re-identified (our matching)",
    "catalogue-new": "new catalogue", "source-first-harvested": "source read for the first time"}


def stream(path):
    """JSON lines of a file, one at a time; a broken line (file being written) is skipped."""
    if not path.exists():
        return
    with path.open(encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    yield json.loads(line)
                except ValueError:
                    continue


def gh(repo: str, url: str | None = None) -> str:
    return f'<a href="{e(url or "https://github.com/" + repo)}" rel="noopener">{e(repo)}</a>'


def _page(slug: str, title: str, desc: str, crumb: str, body: str, en: dict, avail: list[str], modified: str, prio: str, llms: str,
          dataset: dict | None = None, freq: str = "weekly") -> dict:
    url = f"{BASE}/en/{slug}/"
    extra = [{"@type": "Dataset", "@id": f"{url}#dataset", "description": desc, "url": url, "dateModified": modified,
              "license": "https://creativecommons.org/licenses/by/4.0/", "isAccessibleForFree": True,
              "creator": {"@id": f"{BASE}/#org"}, "publisher": {"@id": f"{BASE}/#org"}, **dataset}] if dataset else None
    ld = graph("en", title, desc, url, modified, "CollectionPage" if dataset else "WebPage", [(SITE_NAME, f"{BASE}/"), (crumb, url)], avail, extra=extra)
    html = shell(title, desc, url, 2, body, en, avail, ld).replace("</body>", '<script src="../../assets/views.js" defer></script></body>')
    d = OUT / "en" / slug
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(html, "utf-8")
    (d / "index.md").write_text(f"# {title}\n\nURL: {url} · Language: en\n\n{html_to_text(html)}\n", "utf-8")
    return {"page": {"loc": url, "lastmod": modified, "priority": prio, "freq": freq}, "llms": llms}


# ---------------------------------------------------------------- upstreaming (#39)

def _candidates(a: dict) -> str:
    """Candidate changes of one analysed fork (LLM reading of the commits, marked as such)."""
    items = []
    for c in (a.get("candidate_changes") or [])[:8]:
        if not isinstance(c, dict):
            continue
        links = " ".join(f'<a href="{e(u)}" rel="noopener">commit {i + 1}</a>' for i, u in enumerate((c.get("commit_urls") or [])[:4])
                         if isinstance(u, str) and u.startswith("https://"))
        items.append(f'<li><b>{e(c.get("title") or "")}</b>' + (f' <span class="pill">{e(c["kind"])}</span>' if c.get("kind") else "")
                     + (f'<br><span class="small">{e(c["why"])}</span>' if c.get("why") else "") + (f' <span class="small">{links}</span>' if links else "") + "</li>")
    return "<ul>" + "".join(items) + "</ul>" if items else ""


def upstreaming_view(en: dict, avail: list[str], modified: str) -> dict | None:
    try:
        S = json.loads((UPD / "summary.json").read_text("utf-8"))
    except (OSError, ValueError):
        return None
    api = OUT / "api" / "upstreaming"
    api.mkdir(parents=True, exist_ok=True)
    (api / "summary.json").write_text(json.dumps(mask(S), ensure_ascii=False), "utf-8")
    # analysis (optional): fork -> row, read first (small), then the classified forks in one pass
    analysis: dict[str, dict] = {}
    for a in stream(UPD / "analysis.jsonl"):
        if a.get("fork"):
            analysis[str(a["fork"]).removesuffix(".git").lower()] = a
    if analysis:
        with (api / "analysis.jsonl").open("w", encoding="utf-8") as f:
            for a in analysis.values():
                f.write(json.dumps(mask(a), ensure_ascii=False) + "\n")
    rows, n_rows = [], 0
    if (UPD / "classified.jsonl").exists():
        with (api / "forks.jsonl").open("w", encoding="utf-8") as f:
            for x in stream(UPD / "classified.jsonl"):
                f.write(json.dumps(mask(x), ensure_ascii=False) + "\n")
                n_rows += 1
                if (x.get("ahead_by") or 0) > 0:
                    rows.append({k: x.get(k) for k in ("fork", "fork_url", "software_id", "upstream", "upstream_url", "ahead_by", "behind_by", "classes",
                                                       "primary_class", "code_lines", "last_ahead_commit", "upstream_interest", "upstream_archived",
                                                       "fork_archived")})
    rows.sort(key=lambda x: (-(x.get("upstream_interest") or 0), -(x.get("ahead_by") or 0), str(x.get("fork"))))
    an = lambda x: analysis.get(str(x.get("fork") or "").removesuffix(".git").lower())
    shown = sorted(rows[:TOP_FORKS] + [x for x in rows[TOP_FORKS:] if an(x)][:50], key=lambda x: -(x.get("upstream_interest") or 0))

    n_read, n_ahead, n_code = S.get("readable") or 0, S.get("ahead_gt0") or 0, S.get("with_code") or 0
    pct = round(100 * n_ahead / n_read) if n_read else 0
    by_up = collections.Counter(a.get("upstreamable") or "unknown" for a in analysis.values())

    def sw(x):
        return f' <a class="small" href="../software/#sw={e(x["software_id"])}">record</a>' if x.get("software_id") else ""

    def classes(x):
        cl = [c for c in (x.get("classes") or [])]
        p = x.get("primary_class")
        return ", ".join(f"<b>{e(CLASS_LABEL.get(c, c))}</b>" if c == p else e(CLASS_LABEL.get(c, c)) for c in cl) or "—"

    def cand_cell(x):
        a = an(x)
        if not a:
            return '<span class="small">not read yet</span>' if analysis else ""
        return (f'<span class="pill">{e(UPSTREAMABLE.get(a.get("upstreamable"), a.get("upstreamable") or "not clear"))}</span> '
                f'{e(a.get("summary_en") or "")}{_candidates(a)}')

    head = ["Fork of a public body", "Original project", "Commits not in the original", "Commits it lacks", "What changed", "Last change", "Interest (0-100)"]
    if analysis:
        head.append("Changes that could go back (machine reading)")
    trs = []
    for x in shown:
        cells = [gh(x["fork"], x.get("fork_url")) + sw(x) + (' <span class="pill">archived</span>' if x.get("fork_archived") else ""),
                 gh(x.get("upstream") or "?", x.get("upstream_url")) + (' <span class="pill">archived</span>' if x.get("upstream_archived") else ""),
                 f'{x.get("ahead_by") or 0:,}', f'{x.get("behind_by") or 0:,}', classes(x), e(str(x.get("last_ahead_commit") or "")[:10]),
                 str(x.get("upstream_interest") if x.get("upstream_interest") is not None else "")]
        if analysis:
            cells.append(cand_cell(x))
        trs.append(cells)
    forks_tbl = table(head, trs, "sortable") if trs else '<p class="small">No fork read yet.</p>'

    ups = [u for u in (S.get("per_upstream_top") or []) if isinstance(u, dict)]
    ups.sort(key=lambda u: (-(u.get("forks_ahead") or 0), -(u.get("forks_ahead_with_code") or 0), str(u.get("upstream"))))
    up_tbl = table(["Original project", "Public forks with their own changes", "…of which with program code", "Forks"],
                   [[gh(u["upstream"]) + (' <span class="pill">archived</span>' if u.get("upstream_archived") else ""),
                     u.get("forks_ahead") or 0, u.get("forks_ahead_with_code") or 0,
                     ", ".join(gh(f["fork"]) + f' <span class="small">+{f.get("ahead_by") or 0}</span>' for f in (u.get("forks") or [])[:8] if f.get("fork"))
                     + (f' <span class="small">and {len(u["forks"]) - 8} more</span>' if len(u.get("forks") or []) > 8 else "")]
                    for u in ups[:TOP_UPSTREAMS] if u.get("upstream")], "sortable") if ups else ""

    cc = S.get("class_counts") or {}
    stale = S.get("staleness_years_since_last_ahead") or {}
    st = S.get("status") or {}
    not_read = sum(v for k, v in st.items() if k in ("unreadable", "compare-failed", "not-a-fork-now"))
    analysed_block = ""
    if analysis:
        best = sorted(analysis.values(), key=lambda a: ({"yes": 0, "partly": 1}.get(a.get("upstreamable"), 2), -(a.get("ahead_by") or 0)))
        best = [a for a in best if a.get("upstreamable") in ("yes", "partly") and a.get("candidate_changes")][:MAX_ANALYSED]
        models = sorted({str(a.get("model")) for a in analysis.values() if a.get("model")})
        dates = sorted({str(a.get("date")) for a in analysis.values() if a.get("date")})
        cards = "".join(
            f'<article class="card"><h3>{gh(a["fork"], a.get("fork_url"))} → {gh(a.get("upstream") or "?", a.get("upstream_url"))}</h3>'
            f'<p><span class="pill">{e(UPSTREAMABLE.get(a.get("upstreamable"), "not clear"))}</span> {e(a.get("summary_en") or "")}</p>{_candidates(a)}</article>'
            for a in best)
        analysed_block = (
            f'<section id="candidates"><h2>Changes that could go back to the original project</h2>'
            f'<p>{len(analysis):,} forks have been read by a language model (commit messages and some patches)'
            + (f' ({e(", ".join(models))}' + (f', {e(dates[0])}' + (f' to {e(dates[-1])}' if len(dates) > 1 else "") if dates else "") + ')' if models else "")
            + f': {by_up.get("yes", 0):,} hold changes that look useful to everyone, {by_up.get("partly", 0):,} in part, '
            f'{by_up.get("no", 0):,} only changes specific to the fork, {by_up.get("unknown", 0):,} not clear. '
            'This is a machine reading: a lead for the people who know the software, not a judgement on anybody\'s work.</p>'
            + (f'<div class="grid2">{cards}</div>' if cards else "")
            + (f'<p class="small">Showing {len(best)} forks; all of them in <a href="{BASE}/api/upstreaming/analysis.jsonl">analysis.jsonl</a>.</p>' if best else "")
            + '</section>')

    url = f"{BASE}/en/upstreaming/"
    title = "Improvements kept in forks: what public bodies changed and never sent back | EU Reuse Software Catalogue"
    desc = (f"{n_ahead:,} of {n_read:,} forks kept by public bodies hold changes that are not in the original project. "
            "What kind of changes, which projects have most forks with their own changes, and which could go back upstream.")
    body = (
        '<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › Software › Improvements kept in forks</nav>'
        '<h1>Improvements kept in forks</h1>'
        '<p class="lead">Public bodies often take an open-source project, copy it (a <em>fork</em>) and improve the copy for their own needs. '
        'Many of these improvements never return to the original project (<em>upstream</em>), so every other user misses them and the public body '
        'has to redo its changes at each new version. This page measures how much work is waiting in the forks listed in the index.</p>'
        + tiles([("forks of public bodies read", n_read), ("with changes not in the original", n_ahead), ("…of which change program code", n_code),
                 ("original projects with such a fork", S.get("upstreams_with_fork_ahead") or 0)]
                + ([("forks read by a model", len(analysis))] if analysis else []))
        + f'<p>{pct}% of the forks that could be read are ahead of the project they come from'
        + (f' (median: {S["ahead_by_median_when_ahead"]} commits of their own, while lacking {S["behind_by_median_when_ahead"]} commits of the original)'
           if S.get("ahead_by_median_when_ahead") is not None and S.get("behind_by_median_when_ahead") is not None else "")
        + f'. {not_read:,} forks could not be compared yet; they are counted as not read, not as "no changes".</p>'
        '<p class="note"><strong>Nothing is sent to anybody.</strong> No pull request, issue or message is opened towards the maintainers of the '
        'original projects or the owners of the forks without their consent. The page only reads public repositories and shows what is there; '
        'proposing a change upstream is a decision of the people who wrote it.</p>'
        '<section id="what"><h2>What kind of changes</h2><div class="grid2">'
        f'<div class="card"><h3>Forks by kind of file changed</h3><p class="small">A fork can change several kinds of files. Kinds come from file paths, by fixed rules, without a language model.</p>'
        + bars([(CLASS_LABEL.get(k, k), v) for k, v in sorted(cc.items(), key=lambda kv: -kv[1])], "Forks by kind of file changed", total=n_ahead or None) + '</div>'
        f'<div class="card"><h3>How old is the last change of the fork</h3><p class="small">Old changes are harder to send back: the original has moved on.</p>'
        + bars([(k, v) for k, v in stale.items() if v], "Forks by age of their last own change", total=n_ahead or None)
        + (f'<p class="small">In {S["upstream_archived_when_ahead"]:,} cases the original project is archived (nowhere to send the change); '
           f'{S.get("fork_archived_when_ahead", 0):,} forks are archived themselves.</p>' if S.get("upstream_archived_when_ahead") is not None else "")
        + '</div></div></section>'
        + (f'<section id="upstreams"><h2>Original projects with most public forks ahead</h2><p>Where several public bodies changed the same software '
           f'separately, a shared version would save each of them work. {S.get("upstreams_with_2plus_forks_ahead", 0):,} projects have two or more such forks.</p>{up_tbl}</section>' if up_tbl else "")
        + analysed_block
        + f'<section id="forks"><h2>Forks with their own changes</h2><p>The {len(shown):,} forks with the highest interest score out of {len(rows):,} '
        'that are ahead of their original. The score (0-100) is a rough ordering made by rule: more program code, recent work, an original project that is still alive and '
        'a short distance from it give a higher score. <b>Bold</b> marks the main kind of change. Click a column to sort.</p>'
        + forks_tbl + '</section>'
        '<section id="data"><h2>Data and method</h2><ul>'
        f'<li><a href="{BASE}/api/upstreaming/summary.json">summary.json</a>: every number on this page.</li>'
        + (f'<li><a href="{BASE}/api/upstreaming/forks.jsonl">forks.jsonl</a>: {n_rows:,} forks ahead of their original, with kinds of change, sizes, dates and score.</li>' if n_rows else "")
        + (f'<li><a href="{BASE}/api/upstreaming/analysis.jsonl">analysis.jsonl</a>: {len(analysis):,} forks read by a model (model and date in each row).</li>' if analysis else "")
        + f'<li><a href="{REPO}/tree/main/mapping/upstreaming" rel="noopener">Method, rules and limits</a> (issue <a href="{REPO}/issues/39" rel="noopener">#39</a>).</li></ul>'
        f'<p class="small">Scope: {e(S.get("scope") or "")}. Method: {e(S.get("method") or "")}. Generated {e(S.get("generated") or "")}. '
        'Limits: only forks declared as such on GitHub; a fork that copied the code without the fork link is not seen; merge commits count as "ahead"; '
        'the kind of change is guessed from file paths. Repository names are shown as they appear on the forge.</p></section>')
    return _page("upstreaming", title, desc, "Improvements kept in forks", body, en, avail, modified, "0.7",
                 f"- [Improvements kept in forks (upstreaming)]({url}) · [Markdown]({url}index.md) · [JSON]({BASE}/api/upstreaming/summary.json) · "
                 f"[JSONL]({BASE}/api/upstreaming/forks.jsonl): {n_ahead:,} of {n_read:,} forks of public bodies hold changes not in the original project; kinds of change, top original projects"
                 + (f", {len(analysis):,} forks read by a model with candidate changes" if analysis else ""),
                 dataset={"name": "Forks of public bodies and their changes not in the original project",
                          "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/api/upstreaming/summary.json"}]
                          + ([{"@type": "DataDownload", "encodingFormat": "application/x-ndjson", "contentUrl": f"{BASE}/api/upstreaming/forks.jsonl"}] if n_rows else [])})


# ---------------------------------------------------------------- change feed

NOTABLE = ("catalogue-new", "source-first-harvested", "software-removed", "source-removed", "licence-changed", "status-changed", "archived-changed",
           "repo-changed", "name-changed")


def _val(v) -> str:
    if v is None:
        return "—"
    if isinstance(v, list):
        return ", ".join(str(x) for x in v) or "—"
    if isinstance(v, dict):
        return "; ".join(f"{k}: {x}" for k, x in v.items())
    return str(v)


def changes_view(en: dict, avail: list[str], modified: str) -> dict | None:
    try:
        L = json.loads((CHD / "latest.json").read_text("utf-8"))
    except (OSError, ValueError):
        return None
    api = OUT / "api" / "changes"
    api.mkdir(parents=True, exist_ok=True)
    for f in [CHD / "latest.json", FEED, *sorted(CHD.glob("changes-*.jsonl"))]:
        if f.exists():
            shutil.copy(f, api / f.name)
    dates = [d for d in (L.get("dates") or []) if isinstance(d, dict)]
    kinds_order = L.get("kinds") or []
    bk, bs = L.get("by_kind") or {}, L.get("by_source") or {}

    def top_kinds(d, n=4):
        return ", ".join(f"{v:,} {KIND_LABEL.get(k, k)}" for k, v in sorted((d.get("by_kind") or {}).items(), key=lambda kv: -kv[1])[:n])
    dtbl = table(["Version of the index", "Compared with", "Changes", "Mostly", "Data"],
                 [[e(d.get("date")), e(d.get("since") or "—"), f'{d.get("events") or 0:,}', e(top_kinds(d)),
                   f'<a href="{BASE}/api/changes/{e(d["file"])}">JSONL</a>' if d.get("file") and (CHD / d["file"]).exists() else ""] for d in dates])
    # notable events of the newest version: one pass over its file, bounded
    notable, per_kind = [], collections.Counter()
    if dates and dates[0].get("file"):
        for ev in stream(CHD / dates[0]["file"]):
            k = ev.get("kind")
            if k in NOTABLE and per_kind[k] < 12:
                per_kind[k] += 1
                notable.append(ev)
    notable.sort(key=lambda ev: (NOTABLE.index(ev["kind"]), str(ev.get("name") or "").lower()))

    def name_cell(ev):
        nm = e(ev.get("name") or ev.get("sw_id") or "")
        if ev.get("sw_id"):
            nm = f'<a href="../software/#sw={e(ev["sw_id"])}">{nm}</a>'
        if isinstance(ev.get("evidence_url"), str) and ev["evidence_url"].startswith("http"):
            nm += f' <a class="small" href="{e(ev["evidence_url"])}" rel="noopener">source</a>'
        return nm
    ntbl = table(["Change", "Software or catalogue", "Source", "Before", "After"],
                 [[e(KIND_LABEL.get(ev["kind"], ev["kind"])), name_cell(ev), e(ev.get("source") or ""), e(_val(ev.get("before"))[:160]), e(_val(ev.get("after"))[:160])]
                  for ev in notable]) if notable else ""
    vers = [v for v in (L.get("versions") or []) if isinstance(v, dict)]
    first, last = (vers[0], vers[-1]) if vers else ({}, {})
    url = f"{BASE}/en/changes/"
    feed_url = f"{BASE}/api/changes/feed.xml"
    title = "What changed in the index: new software, licences, catalogues | EU Reuse Software Catalogue"
    desc = (f"{L.get('events') or 0:,} changes between the last {len(vers)} dated versions of the index: new software, software listed by one more catalogue, "
            "changed licence or status, new relations and new catalogues. Atom feed and JSON downloads.")
    body = (
        '<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › Software › What changed</nav>'
        '<h1>What changed</h1>'
        '<p class="lead">Each time the catalogues are read again, the new version of the index is compared with the one before: '
        'software that appeared, software a catalogue no longer lists, a licence or a status that changed, new copies and forks, new catalogues.</p>'
        f'<p><a class="btn pri" href="{feed_url}" type="application/atom+xml">Follow the Atom feed</a> '
        f'<a class="btn" href="{BASE}/api/changes/latest.json">Summary (JSON)</a></p>'
        + tiles([("changes recorded", L.get("events") or 0), ("versions compared", len(vers))]
                + ([("software records now", last["software"])] if isinstance(last.get("software"), int) else [])
                + ([("catalogue listings now", last["listings"])] if isinstance(last.get("listings"), int) else []))
        + (f'<p class="small">From {e(first.get("date"))} ({first.get("software") or 0:,} software records) to {e(last.get("date"))} ({last.get("software") or 0:,}). Last update {e(L.get("updated") or "")}.</p>' if vers else "")
        + f'<section id="versions"><h2>Version by version</h2>{dtbl}</section>'
        '<section id="kinds"><h2>Kinds of change</h2><div class="grid2">'
        '<div class="card"><h3>By kind</h3>'
        + bars([(KIND_LABEL.get(k, k), bk[k]) for k in sorted(bk, key=lambda k: -bk[k])], "Changes by kind") + '</div>'
        '<div class="card"><h3>By source</h3><p class="small">The catalogue or forge where the change was seen (top 15).</p>'
        + bars(sorted(bs.items(), key=lambda kv: -kv[1])[:15], "Changes by source") + '</div></div></section>'
        + (f'<section id="notable"><h2>Examples from the latest version ({e(dates[0].get("date"))})</h2>'
           f'<p class="small">Up to 12 per kind; everything is in the <a href="{BASE}/api/changes/{e(dates[0]["file"])}">data file</a>.</p>{ntbl}</section>' if ntbl else "")
        + '<section id="read"><h2>How to read it</h2>'
        f'<p>{e(L.get("note") or "")} The date of a change is the date of the version of the index, not the day the catalogue changed its page. '
        f'Method: {e(L.get("method") or "")}.</p>'
        '<ul>' + "".join(f'<li><code>{e(k)}</code>: {e(KIND_LABEL.get(k, k))}</li>' for k in kinds_order) + '</ul>'
        f'<p class="small">Data: <a href="{feed_url}">feed.xml</a> (Atom, one entry per day and source) · <a href="{BASE}/api/changes/latest.json">latest.json</a> · '
        'one JSON-lines file per version (links in the table above). Licence CC BY 4.0.</p></section>')
    return _page("changes", title, desc, "What changed", body, en, avail, modified, "0.6",
                 f"- [What changed in the index]({url}) · [Markdown]({url}index.md) · [Atom feed]({feed_url}) · [JSON]({BASE}/api/changes/latest.json): "
                 f"{L.get('events') or 0:,} changes between dated versions of the index (new software, sources, licences, relations, catalogues)", freq="daily")
