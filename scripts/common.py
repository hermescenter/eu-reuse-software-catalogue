"""Shared constants and helpers for the EU Reuse Software Catalogue build scripts."""
from __future__ import annotations

import html
import json
import os
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "_site"
CONFIG = json.loads((ROOT / "site.json").read_text("utf-8"))
# Custom domain (the future .eu, #17): set "domain" in site.json (or EUREUSE_DOMAIN) once DNS is in place.
DOMAIN = (os.environ.get("EUREUSE_DOMAIN", "") or CONFIG.get("domain", "")).strip()
BASE = f"https://{DOMAIN}" if DOMAIN else CONFIG["base_url"].rstrip("/")
REPO = CONFIG["repo"]
SITE_NAME = CONFIG["name"]
LEGAL_SITE = CONFIG["legal_site"].rstrip("/")
OG_IMAGE = "assets/og-image.jpg"  # 1200x630, rendered by scripts/og/render.sh
LOGO = "assets/logo-512.png"
PUBLISHER = {"@type": "Organization", "name": SITE_NAME, "url": BASE + "/"}   # the project itself; no host organisation named on the site
LICENSE = "https://creativecommons.org/licenses/by/4.0/"
FEED = ROOT / "mapping" / "software" / "changefeed" / "feed.xml"   # Atom feed of changes in the index, published at /api/changes/feed.xml
LOCALES = {"bg": "bg_BG", "cs": "cs_CZ", "da": "da_DK", "de": "de_DE", "el": "el_GR", "en": "en_GB", "es": "es_ES",
           "et": "et_EE", "fi": "fi_FI", "fr": "fr_FR", "ga": "ga_IE", "hr": "hr_HR", "hu": "hu_HU", "it": "it_IT",
           "lt": "lt_LT", "lv": "lv_LV", "mt": "mt_MT", "nl": "nl_NL", "pl": "pl_PL", "pt": "pt_PT", "ro": "ro_RO",
           "sk": "sk_SK", "sl": "sl_SI", "sv": "sv_SE"}




def last_modified(fallback: str) -> str:
    """Date of the last git commit (YYYY-MM-DD), else ``fallback``."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs"], cwd=ROOT, capture_output=True, text=True, check=True)
        return out.stdout.strip() or fallback
    except (OSError, subprocess.CalledProcessError):
        return fallback



def merge(base: dict, over: dict) -> dict:
    """Deep-merge ``over`` onto ``base`` (English fallback for missing keys)."""
    out = dict(base)
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            out[k] = merge(base[k], v)
        else:
            out[k] = v
    return out


def e(s: object) -> str:
    """Escape plain text."""
    return html.escape(str(s), quote=True)


def rich(s: str, refs: dict) -> str:
    """Render trusted inline markup (<strong>/<em>) and turn [XX1] into links."""
    s = re.sub(r"<(?!/?(strong|em)>)", "&lt;", s)
    return re.sub(
        r"\[([A-Z]{2}\d)\]",
        lambda m: f'<a class="ref" href="#ref-{m[1]}">{m[1]}</a>' if m[1] in refs else m[0],
        s,
    )


def md_inline(s: object) -> str:
    """Escape text, then allow **bold**, *italic*, `code` and [text](https://url) links."""
    x = html.escape(str(s), quote=False)
    x = re.sub(r"\[([^\]]+)\]\((https?://[^)\s]+)\)", r'<a href="\2" rel="noopener">\1</a>', x)
    x = re.sub(r"`([^`]+)`", r"<code>\1</code>", x)
    x = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", x)
    return re.sub(r"(?<![*\w])\*([^*\n]+)\*(?![*\w])", r"<em>\1</em>", x)


def paras(s: object) -> str:
    """Split text on blank lines into <p> elements with inline markup."""
    return "".join(f"<p>{md_inline(p.strip())}</p>" for p in str(s).split("\n\n") if p.strip())


def table(head: list[str], rows: list[list], cls: str = "") -> str:
    """Render a simple accessible table."""
    th = "".join(f"<th scope=col>{e(h)}</th>" for h in head)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tw"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'




class _Text(HTMLParser):
    """Minimal HTML → Markdown-ish text for llms-full.txt (headings, paragraphs, lists, tables, links)."""

    SKIP = {"script", "style", "select", "button", "header", "footer", "nav", "label"}  # void <input> handled separately
    BLOCK = {"p", "div", "section", "li", "h1", "h2", "h3", "h4", "ol", "ul", "table", "br"}

    def __init__(self) -> None:
        super().__init__()
        self.out: list[str] = []
        self.skip = 0
        self.href: str | None = None
        self.cells: list[str] | None = None
        self.header_row = False

    def handle_starttag(self, tag, attrs):  # noqa: D401
        a = dict(attrs)
        if tag in self.SKIP:
            self.skip += 1
            return
        if self.skip:
            return
        if tag in self.BLOCK:
            self._emit("\n")
        if tag in ("h1", "h2", "h3", "h4"):
            self.out.append("\n" + "#" * int(tag[1]) + " ")
        elif tag == "li":
            self.out.append("- ")
        elif tag == "tr":
            self.cells = []
        elif tag in ("td", "th"):
            if self.cells is not None:
                self.cells.append("")
            self.header_row = tag == "th"
        elif tag == "span" and a.get("class") in ("rid", "rt"):
            self._emit("[" if a["class"] == "rid" else " (")
        elif tag == "a" and a.get("href", "").startswith("http"):
            self.href = a["href"]
            self._emit(" " if self.out and not self.out[-1].endswith((" ", "\n")) else "")
        elif tag in ("strong", "b"):
            self._emit("**")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip -= 1
            return
        if self.skip:
            return
        if tag == "tr" and self.cells is not None:
            row = "| " + " | ".join(c.strip().replace("\n", " ") for c in self.cells) + " |"
            self.out.append(row + "\n")
            if self.header_row:
                self.out.append("|" + "---|" * len(self.cells) + "\n")
            self.cells = None
        elif tag == "span" and self.out and self.out[-1] and not self.cells:
            last = "".join(self.out[-3:])
            if "[" in last and "]" not in last.rsplit("[", 1)[-1]:
                self._emit("]")
            elif last.rstrip().count("(") > last.rstrip().count(")"):
                self._emit(")")
        elif tag == "a" and self.href:
            self._emit(f" <{self.href}>")
            self.href = None
        elif tag in ("strong", "b"):
            self._emit("** ")
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self._emit(re.sub(r"\s+", " ", data))

    def _emit(self, txt: str) -> None:
        if self.cells:
            self.cells[-1] += txt.replace("\n", " ").replace("|", "\\|")
        else:
            self.out.append(txt)


def html_to_text(page_html: str) -> str:
    """Extract the readable main content of a built page as Markdown-ish text."""
    m = re.search(r"<main[^>]*>(.*)</main>", page_html, re.S)
    parser = _Text()
    parser.feed(m[1] if m else page_html)
    txt = "".join(parser.out)
    txt = re.sub(r"[ \t]+\n", "\n", txt)
    txt = re.sub(r"\n[ \t]+", "\n", txt)
    txt = txt.replace("**** ", "").replace("** **", "").replace(" ↗ <", " <")
    txt = re.sub(r"\*\* ([,.;:)])", r"**\1", txt)
    txt = re.sub(r"(?<=\S)  +", " ", txt)
    txt = re.sub(r"\n\n(?=\|)", "\n", txt)
    return re.sub(r"\n{3,}", "\n\n", txt).strip()

