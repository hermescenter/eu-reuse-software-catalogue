#!/usr/bin/env python3
"""Redirect pages for the URLs that moved from opensource1st to the EU Reuse Software Catalogue.

For the opensource1st repository, after the move: call ``write_redirects(OUT)`` from its scripts/build.py
(or run ``python3 redirects.py <site-dir>``). GitHub Pages has no server-side redirects, so each old page becomes a
small HTML page with a canonical link, meta refresh and a visible link; the JSON/CSV downloads cannot redirect and
are listed in ``api/moved.json`` instead.
"""
from __future__ import annotations

import html
import json
import sys
from pathlib import Path

NEW = "https://hermescenter.github.io/eu-reuse-software-catalogue"
PAGES = ["en/software/", "en/stakeholders/", "en/catalogues/", "en/mapping/", "en/health/",
         "en/catalogue-health/", "en/eu-oss/", "en/eu-oss/plan/"]
DATA = ["api/catalogues.json", "api/catalogues.csv", "api/mapping.json", "api/software.json", "api/software/",
        "api/stakeholders.json", "api/health.json", "api/catalogue-audit.json", "api/eu-oss-coverage.json",
        "api/eu-oss-premarket.json", "api/eu-oss-status.json", "api/eu-oss-status.csv", "api/eu-oss-targets.json"]


def page(path: str) -> str:
    url = f"{NEW}/{path}"
    u = html.escape(url)
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved to the EU Reuse Software Catalogue</title>'
            f'<link rel="canonical" href="{u}"><meta name="robots" content="noindex,follow">'
            f'<meta http-equiv="refresh" content="0; url={u}"></head><body>'
            f'<p>This page moved to the <a href="{u}">EU Reuse Software Catalogue</a>, the companion site of Open Source First.</p>'
            f'</body></html>')


def write_redirects(out: Path) -> list[str]:
    for p in PAGES:
        d = out / p
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(page(p), "utf-8")
    (out / "api").mkdir(parents=True, exist_ok=True)
    (out / "api" / "moved.json").write_text(json.dumps(
        {"moved_to": NEW, "since": "2026-12-14", "files": {p: f"{NEW}/{p}" for p in DATA}}, indent=1), "utf-8")
    return [f"{NEW}/{p}" for p in PAGES]


if __name__ == "__main__":
    print("\n".join(write_redirects(Path(sys.argv[1] if len(sys.argv) > 1 else "_site"))))
