"""Pages rendered from Markdown documents in the repository (one source, no copy): roadmap, report, contribute.

    docs/ROADMAP.md          -> /en/roadmap/     (kept true by AGENTS.md rule 12)
    docs/REPORT-2026-12.md   -> /en/report/
    CONTRIBUTING-WITH-AI.md  -> /en/contribute/
    docs/FEDERATION-PROFILE.md -> /en/federation/
    docs/DATA-DICTIONARY.md  -> /en/data/ ; docs/REPRODUCE.md -> /en/reproduce/
A small Markdown subset: headings, paragraphs, lists (two levels, numbered or not), tables, block quotes, code
fences, **bold**, *italic*, `code`, links (absolute, repository-relative, site-relative) and issue refs (#12).
"""
from __future__ import annotations

import html
import posixpath
import re

from common import BASE, REPO, ROOT
from community import _write

DOCS = [  # slug, source, priority
    ("roadmap", "docs/ROADMAP.md", "0.8"),
    ("report", "docs/REPORT-2026-12.md", "0.8"),
    ("contribute", "CONTRIBUTING-WITH-AI.md", "0.8"),
    ("federation", "docs/FEDERATION-PROFILE.md", "0.8"),
    ("data", "docs/DATA-DICTIONARY.md", "0.7"),
    ("reproduce", "docs/REPRODUCE.md", "0.6"),
]


def inline(s: str, src_dir: str) -> str:
    x = html.escape(s, quote=False)
    codes: list[str] = []
    x = re.sub(r"`([^`]+)`", lambda m: codes.append(m.group(1)) or f"\x00{len(codes) - 1}\x00", x)

    def link(m):
        text, url = m.group(1), m.group(2)
        if url.startswith(BASE):
            url = url[len(BASE):] or "/"
            url = "../.." + url if url.startswith("/") else url
        elif not re.match(r"https?://", url):   # repository file
            path = posixpath.normpath(re.sub(r"^\./", "", (src_dir + "/" + url) if src_dir else url))
            url = f"{REPO}/blob/main/{path}"
        return f'<a href="{url}" rel="noopener">{text}</a>'
    x = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, x)
    x = re.sub(r"&lt;(https?://[^&\s]+)&gt;", r'<a href="\1" rel="noopener">\1</a>', x)
    x = re.sub(r"(?<![\w/#&])#(\d{1,4})\b", rf'<a href="{REPO}/issues/\1" rel="noopener">#\1</a>', x)
    x = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", x)
    x = re.sub(r"(?<![*\w])\*([^*\n]+)\*(?![*\w])", r"<em>\1</em>", x)
    return re.sub(r"\x00(\d+)\x00", lambda m: f"<code>{codes[int(m.group(1))]}</code>", x)


def render(md: str, src_dir: str = "") -> tuple[str, str]:
    """Markdown -> (title, html body without the H1)."""
    lines, out, i, title = md.splitlines(), [], 0, ""
    I = lambda s: inline(s, src_dir)
    while i < len(lines):
        l = lines[i]
        if not l.strip():
            i += 1; continue
        if l.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("```"): j += 1
            out.append("<pre><code>" + html.escape("\n".join(lines[i + 1:j])) + "</code></pre>"); i = j + 1; continue
        m = re.match(r"(#{1,4})\s+(.*)", l)
        if m:
            n, t = len(m.group(1)), m.group(2).strip()
            if n == 1 and not title: title = t
            else:
                aid = re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60]
                out.append(f'<h{n} id="{aid}">{I(t)}</h{n}>')
            i += 1; continue
        if l.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not (any(cells) and all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c)): rows.append(cells)
                i += 1
            head, body = rows[0], rows[1:]
            th = "".join(f"<th scope=col>{I(c)}</th>" for c in head) if any(head) else ""
            tb = "".join("<tr>" + "".join(f"<td>{I(c)}</td>" for c in r) + "</tr>" for r in body)
            out.append(f'<div class="tw"><table>{"<thead><tr>" + th + "</tr></thead>" if th else ""}<tbody>{tb}</tbody></table></div>'); continue
        if l.startswith(">"):
            buf = []
            while i < len(lines) and lines[i].startswith(">"): buf.append(lines[i][1:].strip()); i += 1
            out.append(f"<blockquote><p>{I(' '.join(buf))}</p></blockquote>"); continue
        if re.match(r"\s*([-*]|\d+\.)\s", l):
            out.append(_list(lines, i, I)); i = _list.end; continue
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(r"(#{1,4}\s|\||>|```|\s*([-*]|\d+\.)\s)", lines[i]):
            buf.append(lines[i].strip()); i += 1
        out.append(f"<p>{I(' '.join(buf))}</p>")
    return title, "".join(out)


def _list(lines, i, I):
    """One list block with nested items (indent >= 2); sets _list.end."""
    def block(i, indent):
        ordered = bool(re.match(r"\s*\d+\.", lines[i]))
        items = []
        while i < len(lines):
            m = re.match(r"(\s*)([-*]|\d+\.)\s+(.*)", lines[i])
            if not m or len(m.group(1)) < indent:
                break
            if len(m.group(1)) > indent:
                sub, i = block(i, len(m.group(1)))
                if items: items[-1] += sub
                continue
            text = m.group(3); i += 1
            while i < len(lines) and lines[i].strip() and not re.match(r"\s*([-*]|\d+\.)\s", lines[i]) and lines[i].startswith(" "):
                text += " " + lines[i].strip(); i += 1
            items.append(I(text))
        tag = "ol" if ordered else "ul"
        return f"<{tag}>" + "".join(f"<li>{x}</li>" for x in items) + f"</{tag}>", i
    html_, end = block(i, len(re.match(r"\s*", lines[i]).group(0)))
    _list.end = end
    return html_


def docs_views(en: dict, avail: list[str], modified: str) -> list[dict]:
    views = []
    for slug, src, prio in DOCS:
        p = ROOT / src
        if not p.exists(): continue
        title, body = render(p.read_text("utf-8"), str(p.parent.relative_to(ROOT)).replace(".", ""))
        first = re.sub(r"<[^>]+>", "", re.search(r"<p>(.*?)</p>", body).group(1)) if "<p>" in body else title
        src_link = f'<p class="small">Source: <a href="{REPO}/blob/main/{src}" rel="noopener">{src}</a> (edit it with a pull request).</p>'
        crumbs = f'<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › {html.escape(title)}</nav>'
        page = crumbs + f"<h1>{inline(title, '')}</h1>" + body + src_link
        views.append(_write(slug, f"{title} | EU Reuse Software Catalogue", first[:155], page, en, avail, modified, prio))
    return views
