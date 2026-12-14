#!/usr/bin/env python3
"""Import the legal research summary from Open Source First (#3).

Reads the published data contract of hermescenter/opensource1st (``/api/countries.json`` and
``/api/countries/<cc>.json``) and writes ``legal/countries.json``: per country the categories, status, confidence,
summary, date of last verification, the in-force instruments (title, citation, binding force, official URL) and the
canonical link to the full analysis. The site build reads only this file, so it stays offline and reproducible.

The legal analyses are authored in opensource1st; never edit legal/countries.json by hand: fix the source there.
Polite fetching: one request per second, identified user agent, stops on the first error (the old file is kept).

Usage:  python3 legal/sync.py [--base https://hermescenter.github.io/opensource1st]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "countries.json"
UA = "eu-reuse-software-catalogue/legal-sync (+https://github.com/hermescenter/eu-reuse-software-catalogue)"
# Category codes of the Open Source First matrix (labels from its i18n/en.json, matrix.cat).
CATEGORIES = {"A": "Software-specific evaluation / reuse", "B": "General procurement analysis / competition",
              "C": "ICT governance / approval", "D": "Open-source, standards or interoperability",
              "E": "No equivalent identified"}


def get(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--base", default="https://hermescenter.github.io/opensource1st")
    a = ap.parse_args()
    base = a.base.rstrip("/")
    idx = get(f"{base}/api/countries.json")
    out = []
    for c in idx["countries"]:
        time.sleep(1)
        full = get(c["json"])
        inst = [{k: i.get(k) for k in ("id", "title", "citation", "type", "binding", "status", "url", "official_language")}
                for i in full.get("instruments", []) if i.get("status") in ("in-force", "not-yet-in-force", "pending")]
        out.append({"code": c["code"], "name": c["name"], "categories": c["categories"], "status": c["status"],
                    "confidence": c["confidence"], "last_verified": c["last_verified"], "summary": c["summary"],
                    "check": (full.get("existing_entry_check") or {}).get("verdict"),
                    "instruments": inst, "open_questions": len(full.get("open_questions", [])),
                    "url": c["url"], "json": c["json"]})
    doc = {"source": f"{base}/api/countries.json", "source_project": "https://github.com/hermescenter/opensource1st",
           "fetched": dt.date.today().isoformat(), "version": idx.get("version"), "snapshot": idx.get("snapshot"),
           "license": idx.get("license", "CC BY 4.0"), "categories": CATEGORIES,
           "note": "Summary imported from Open Source First; guidance, not legal advice. Edit the source, not this file.",
           "countries": out}
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"legal-sync: {len(out)} jurisdictions, Open Source First v{doc['version']} (snapshot {doc['snapshot']}) → {OUT.relative_to(HERE.parent)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
