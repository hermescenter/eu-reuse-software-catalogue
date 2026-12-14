#!/usr/bin/env python3
"""Turn the imported opensource1st subset into a standalone catalogue repository (run once, after the merge).

Run from the repository root:  python3 migration/post_import.py  then  python3 scripts/build.py
Each step prints what it changed; a step whose anchor text is missing stops with an error, so a change made
upstream in the meantime is noticed instead of silently skipped.
"""
from __future__ import annotations

import ast
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OV = ROOT / "migration" / "overlay"
OLD, NEW = "Open Source First", "EU Reuse Software Catalogue"


def say(*a):
    print("post_import:", *a)


def must_sub(path: Path, pattern: str, repl: str, count: int = 1, flags=0) -> None:
    s = path.read_text("utf-8")
    s2, n = re.subn(pattern, repl, s, flags=flags)
    if n < count:
        sys.exit(f"post_import: anchor not found in {path.relative_to(ROOT)}: {pattern!r}")
    path.write_text(s2, "utf-8")
    say(f"{path.relative_to(ROOT)}: {n} replacement(s) of {pattern[:50]!r}")


# 1. overlay files (new, catalogue-specific)
for f in OV.rglob("*"):
    if f.is_file() and f.name != "pages_head.py":
        dst = ROOT / f.relative_to(OV)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, dst)
        say("overlay", dst.relative_to(ROOT))

# 2. scripts/pages.py = new chrome + the two catalogue page builders taken from the imported file
src = (ROOT / "scripts" / "pages.py").read_text("utf-8")
tree = ast.parse(src)
keep = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("catalogues_page", "mapping_page")]
if len(keep) != 2:
    sys.exit("post_import: catalogues_page/mapping_page not found in scripts/pages.py")
body = "\n\n".join(ast.get_source_segment(src, n) for n in keep).replace(OLD, NEW)
(ROOT / "scripts" / "pages.py").write_text((OV / "scripts" / "pages_head.py").read_text("utf-8") + "\n" + body + "\n", "utf-8")
say("scripts/pages.py rebuilt (chrome + catalogues_page + mapping_page)")

# 3. scripts/common.py: site name and legal-site link from site.json, own domain variable
c = ROOT / "scripts" / "common.py"
must_sub(c, r'^"""Shared constants and helpers for the Open Source First build scripts."""',
         '"""Shared constants and helpers for the EU Reuse Software Catalogue build scripts."""', flags=re.M)
must_sub(c, r'OS1ST_DOMAIN', 'EUREUSE_DOMAIN', count=1)
must_sub(c, r'^REPO = CONFIG\["repo"\]$',
         'REPO = CONFIG["repo"]\nSITE_NAME = CONFIG["name"]\nLEGAL_SITE = CONFIG["legal_site"].rstrip("/")', flags=re.M)

# 4. rebrand the moved views (titles, breadcrumbs, dataset names)
for rel in ("scripts/views.py", "scripts/eu_oss.py", "scripts/catalogue_health.py", "assets/views.js"):
    p = ROOT / rel
    s = p.read_text("utf-8")
    n = s.count(OLD)
    p.write_text(s.replace(OLD, NEW), "utf-8")
    say(f"{rel}: {n} × '{OLD}' → '{NEW}'")

# 5. pipeline: drop the legal stages, keep the rest
st = ROOT / "pipeline" / "stages.json"
d = json.loads(st.read_text("utf-8"))
before = [s["id"] for s in d["stages"]]
d["stages"] = [s for s in d["stages"] if s["track"] != "L"]
d["about"] = d["about"].replace(OLD, NEW)
if "default_offline" in d:
    d["default_offline"] = [x for x in d["default_offline"] if x in {s["id"] for s in d["stages"]}]
st.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", "utf-8")
say("pipeline/stages.json: removed", sorted(set(before) - {s["id"] for s in d["stages"]}))

# 6. work queue: the legal track (L) stays in opensource1st
q = ROOT / "research" / "queue" / "build_queue.py"
must_sub(q, r'\n        T\(f"L-\{cc\}-subnational".*?\n(?=        T\(f"E-)', "\n", flags=re.S)

# 7. snapshot tooling: project name
for rel in ("tools/release/weekly_snapshot.sh", "tests/test_snapshot.py"):
    p = ROOT / rel
    s = p.read_text("utf-8")
    s = s.replace("/home/ubuntu/progetti/opensource-1st", "/home/ubuntu/progetti/eu-reuse-software-catalogue")
    s = s.replace("def test_opensource1st_", "def test_project_")  # a hyphenated name is not a Python identifier
    s = s.replace("opensource1st", "eu-reuse-software-catalogue").replace("Open Source First", NEW)
    p.write_text(s, "utf-8")
    say(rel, "renamed to eu-reuse-software-catalogue")

# 8. the bootstrap landing page is replaced by the build
if (ROOT / "site").exists():
    shutil.rmtree(ROOT / "site")
    say("removed site/ (bootstrap landing page)")
gi = ROOT / ".gitignore"
if not gi.exists():
    gi.write_text("_site/\n__pycache__/\npubblicazione/\npipeline/snapshot.log\n", "utf-8")
    say("wrote .gitignore")
say("done: now run  python3 scripts/build.py  and review  git diff --stat")
