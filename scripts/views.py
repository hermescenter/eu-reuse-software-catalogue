"""Data views built from the mapping datasets: Explore software (/en/software/), Stakeholders (/en/stakeholders/)
and Health (/en/health/).

Every view is a static page (statistics rendered at build time as accessible HTML charts, readable without
JavaScript and in the Markdown twin) plus lazily loaded JSON under ``_site/api/`` that ``assets/views.js``
turns into a searchable, filterable database. Inputs are read defensively: each dataset may be absent,
partial or still being written by another agent, and the build must never fail because of it.

* Software: ``mapping/software/{software,relations,diffs,repo-health}.jsonl`` and ``listings-<catalogue>-<date>.jsonl``
  (model in ``mapping/SOFTWARE-IDENTITY.md``). Without ``software.jsonl`` the listings are grouped provisionally
  (same normalised repository URL or declared cross-catalogue id); without listings, catalogue exports in
  ``mapping/taxonomy/sources/`` are used.
* Stakeholders: ``mapping/data/entities-*.jsonl`` overridden by ``deep-*.jsonl`` (same id), ``associations-*.jsonl``,
  ``mapping/taxonomy/offers.jsonl``. E-mail addresses and phone numbers are masked; contact/person fields dropped.
* Health: git history, ``mapping/data/access-checks/``, ``access-failures.jsonl``, ``llm-log/``, queue, diffs, repo health.
"""
from __future__ import annotations

import collections
import datetime as dt
import json
import re
import subprocess
import sys
import zlib
from pathlib import Path

from common import BASE, LICENSE, OUT, REPO, ROOT, e, html_to_text
from pages import shell
from seo import graph

MAP = ROOT / "mapping"
SWD = MAP / "software"
DATA = MAP / "data"
TAXD = MAP / "taxonomy"
SHARDS = 256

# ---------------------------------------------------------------- reading and privacy

EMAIL = re.compile(r"(?:mailto:)?[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
PHONE = re.compile(r"(?:\+|\b00)\d{2,3}[\d ()./-]{6,}\d")
DROP = re.compile(r"^(contact|e_?mail|mail$|phone|tel$|telephone|person|people|referent|staff|ceo|director|signatory)", re.I)


def mask(o):
    """Mask e-mail addresses and phone numbers; drop fields that hold personal contacts."""
    if isinstance(o, str):
        return PHONE.sub("[phone removed]", EMAIL.sub("[email removed]", o))
    if isinstance(o, list):
        return [mask(x) for x in o]
    if isinstance(o, dict):
        return {k: mask(v) for k, v in o.items() if not DROP.match(str(k))}
    return o


def jsonl(path: Path) -> list[dict]:
    """Read a JSONL file; tolerate a missing file and malformed/partial lines (another agent may be writing it)."""
    out = []
    try:
        for ln in path.read_text("utf-8").splitlines():
            if ln.strip():
                try:
                    x = json.loads(ln)
                    if isinstance(x, dict):
                        out.append(x)
                except ValueError:
                    pass
    except OSError:
        pass
    return out


def load(path: Path, default=None):
    try:
        return json.loads(path.read_text("utf-8"))
    except (OSError, ValueError):
        return default


def dump(rel: str, obj) -> None:
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")), "utf-8")


def git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return ""


def norm_repo(url) -> str | None:
    """host/path of a repository URL, lower-case, without scheme, www., .git, trailing slash or UI sub-paths."""
    if not isinstance(url, str) or not url.strip():
        return None
    u = url.strip()
    if u.startswith("git@"):
        u = "https://" + u[4:].replace(":", "/", 1)
    m = re.match(r"^(?:git\+)?[a-z]+://([^/?#]+)([^?#]*)", u, re.I)
    if not m:
        return None
    host = m[1].lower().split("@")[-1].split(":")[0].removeprefix("www.")
    path = re.split(r"/-/|/(?:tree|blob|src|releases|wiki|issues|commits)/", m[2])[0]
    path = re.sub(r"(\.git)?/*$", "", path, flags=re.I)
    if host in ("github.com", "bitbucket.org", "codeberg.org"):
        path = "/" + "/".join([s for s in path.split("/") if s][:2])
    return (host + path).lower().rstrip("/")


def nname(s) -> str:
    import unicodedata
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "", s)


def slug(s: str, n: int = 60) -> str:
    return re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")[:n] or "x"


def crc(s: str) -> str:
    return format(zlib.crc32(s.encode()) & 0xFFFFFFFF, "08x")


def as_list(x) -> list:
    if x is None or x == "":
        return []
    return x if isinstance(x, list) else [x]


LIC_RULES = [  # (regex on the lower-cased licence as listed, licence family shown in statistics and filters)
    (r"\b(a\s*gpl|affero)", "AGPL"), (r"\b(l\s*gpl|lesser)", "LGPL"), (r"\bgpl|gnu general|^gnu$", "GPL"), (r"eupl|european union public", "EUPL"),
    (r"apache", "Apache-2.0"), (r"\bmit\b|expat", "MIT"), (r"\bbsd", "BSD"), (r"mpl|mozilla", "MPL-2.0"), (r"cecill", "CeCILL"),
    (r"\bepl|eclipse", "EPL"), (r"cc0", "CC0"), (r"cc[- ]by|creative commons", "Creative Commons"), (r"odbl", "ODbL"),
    (r"propri|gratis|^n/?a$|^other$|^none$|noassertion", "not open source / unknown"),
]


def lic_family(raw) -> str:
    """Coarse licence family for statistics; the licence exactly as listed stays in each listing."""
    t = str(raw or "").strip().lower()
    for rx, fam in LIC_RULES:
        if re.search(rx, t):
            if fam == "EUPL":
                v = re.search(r"1[.,](\d)", t)
                return f"EUPL-1.{v[1]}" if v else "EUPL"
            if fam in ("GPL", "AGPL", "LGPL"):
                v = re.search(r"v?\s*([123])(?:[.,]\d)?", t)
                return f"{fam}-{v[1]}.{'1' if fam == 'LGPL' and v[1] == '2' and '2.1' in t else '0'}" if v else fam
            return fam
    return str(raw)


def label_of(x) -> str:
    """Display name of a value that may be a string or a dict with a name-like key."""
    if isinstance(x, dict):
        for k in ("name", "product", "label", "title", "id"):
            if x.get(k):
                return str(x[k])
        return ""
    return "" if x is None else str(x)


# ---------------------------------------------------------------- charts (build-time HTML; dataviz rules)

def bars(rows: list[tuple], aria: str, total: int | None = None, href=None, unit: str = "") -> str:
    """Single-series horizontal bar chart. rows: (label, value[, key]). Value at the bar tip; whole chart is a list,
    so it is read as label/value pairs by screen readers and survives html_to_text for the Markdown twin."""
    rows = [r for r in rows if r[1]]
    if not rows:
        return '<p class="small">No data yet.</p>'
    mx = max(r[1] for r in rows)
    out = []
    for r in rows:
        lab, v = r[0], r[1]  # noqa: E741
        pct = f" ({v * 100 / total:.0f}%)" if total else ""
        name = f'<a href="{e(href(r))}">{e(lab)}</a>' if href else e(lab)
        out.append(f'<li title="{e(lab)}: {v:,}{unit}{pct}"><span class="vl">{name}</span>'
                   f'<span class="sr">: </span><span class="vb" aria-hidden="true"><i style="width:{max(v * 100 / mx, 0.6):.1f}%"></i></span>'
                   f'<span class="vv">{v:,}{unit}<small>{pct}</small></span></li>')
    return f'<ul class="vz" aria-label="{e(aria)}">{"".join(out)}</ul>'


def heat(rows: list[str], cols: list[str], val, caption: str, row_head: str, col_labels: dict | None = None,
         totals: bool = True, row_labels: dict | None = None) -> str:
    """Sequential heatmap as a real table (one hue, light→dark; value printed in every cell)."""
    vals = [val(r, c) for r in rows for c in cols]
    mx = max(vals) if vals else 0

    def step(v):
        if not v or not mx:
            return 0
        return 1 + min(4, int(4.999 * (v / mx) ** 0.5))
    th = "".join(f'<th scope=col title="{e((col_labels or {}).get(c, c))}">{e(c)}</th>' for c in cols)
    body = []
    for r in rows:
        cells = "".join(f'<td class="h{step(val(r, c))}" title="{e(r)} × {e((col_labels or {}).get(c, c))}: {val(r, c)}">'
                        f'{val(r, c) or "·"}</td>' for c in cols)
        tot = f"<td><b>{sum(val(r, c) for c in cols)}</b></td>" if totals else ""
        body.append(f"<tr><th scope=row>{e((row_labels or {}).get(r, r))}</th>{cells}{tot}</tr>")
    tt = "<th scope=col>Total</th>" if totals else ""
    return (f'<div class="tw"><table class="hm"><caption>{e(caption)}</caption><thead><tr><th scope=col>{e(row_head)}</th>{th}{tt}'
            f'</tr></thead><tbody>{"".join(body)}</tbody></table></div>')


def tiles(items: list[tuple[str, object]]) -> str:
    return '<div class="stats">' + "".join(f"<div><b>{e(v if isinstance(v, str) else f'{v:,}')}</b>{e(k)}</div>" for k, v in items) + "</div>"


def explorer(view: str, placeholder: str, data_url: str, extra: str = "") -> str:
    """Container that assets/views.js fills with search box, filters, result table and detail panel."""
    return (f'<div class="xp" data-view="{view}" data-src="{e(data_url)}"{extra}>'
            f'<div class="tools"><input type="search" class="xq" placeholder="{e(placeholder)}" aria-label="{e(placeholder)}">'
            '<button type="button" class="xreset">Reset</button><span class="xcnt" aria-live="polite">Loading data…</span></div>'
            '<div class="xf tools"></div><section class="xd" hidden tabindex="-1" aria-live="polite"></section>'
            '<div class="tw"><table class="xt"><thead></thead><tbody></tbody></table></div>'
            '<p><button type="button" class="xmore" hidden>Show more</button></p>'
            '<noscript><p class="note">The searchable database needs JavaScript. The statistics on this page and the '
            f'<a href="{e(data_url)}">JSON data</a> work without it.</p></noscript></div>')


# ---------------------------------------------------------------- taxonomy and catalogue names

def taxonomy() -> dict:
    t = load(TAXD / "taxonomy.json", {}) or {}
    doms = {d["id"]: d["label"] for d in t.get("domains", [])}
    cats = {c["id"]: c["label"] for d in t.get("domains", []) for c in d.get("categories", [])}
    return {"t": t, "doms": doms, "cats": cats, "maps": t.get("mappings", {})}


CAT_ALIASES = [  # (regex on a harvester catalogue id, catalogues.json id)
    (r"sill", "fr-sill"), (r"comptoir", "fr-comptoir"), (r"developers.?italia|^di$|devitalia", "it-developers-italia"),
    (r"opencode|open-code", "de-opencode"), (r"eu.?oss|euoss", "eu-oss-catalogue"), (r"^dpg", "dpga"),
    (r"os2", "dk-os2"), (r"code.?europa", "code-europa-eu"), (r"koodivaramu", "ee-koodivaramu"),
    (r"code.?overheid", "nl-code-overheid"), (r"code.?gouv", "fr-code-gouv"), (r"ict.?reuse", "be-ict-reuse"),
]
EXTRA_CATS = {"offentligkod": ("offentligkod.se (public-sector open source, SE)", "SE"),
              "opencatalogi": ("OpenCatalogi (NL)", "NL")}


def catalogue_index() -> dict[str, tuple[str, str]]:
    cat = load(ROOT / "catalogues" / "catalogues.json", {}) or {}
    out = {c["id"]: (c["name"], c["country"]) for c in cat.get("catalogues", [])}
    for f in sorted(DATA.glob("deep-catalogues-*.json")):
        for c in load(f, []) or []:
            if isinstance(c, dict) and c.get("id") and c["id"] not in out:
                out[c["id"]] = (c.get("name", c["id"]), c.get("country", ""))
    return out


def cat_info(cid: str, idx: dict) -> tuple[str, str]:
    """(name, country) for a catalogue id from any harvester naming scheme."""
    if cid in idx:
        return idx[cid]
    for k, v in EXTRA_CATS.items():
        if k in cid.lower():
            return v
    for rx, tgt in CAT_ALIASES:
        if re.search(rx, cid, re.I) and tgt in idx:
            return idx[tgt]
    return cid, ""


# ---------------------------------------------------------------- software: inputs

def latest_listing_files() -> list[Path]:
    """listings-<catalogue>-<date>.jsonl: keep the newest harvest per catalogue."""
    best: dict[str, Path] = {}
    for f in sorted(SWD.glob("listings*.jsonl")):
        m = re.match(r"listings-(.+?)-(\d{4}-\d{2}-\d{2})$", f.stem)
        key = m[1] if m else f.stem
        best[key] = f  # sorted → later date wins
    return list(best.values())


def fallback_listings(tx: dict) -> list[dict]:
    """Listings derived from the catalogue exports used for the taxonomy (when track S has not produced any yet)."""
    src = TAXD / "sources"
    maps = tx["maps"]
    pc = {k.lower(): v for k, v in maps.get("publiccode_categories", {}).items()}
    examples = {}
    for d in tx["t"].get("domains", []):
        for c in (d.get("categories") or []):
            for x in (c.get("examples") or []):
                examples.setdefault(nname(x["name"]), set()).add(c["id"])
    def tcats(codes):
        return sorted({c for c in codes if c})

    def newest(prefix):
        fs = sorted(src.glob(prefix + "*.json"))
        return load(fs[-1], {}) if fs else {}

    L = []
    d = newest("developers-italia-catalogue")
    for s in (d.get("software") or []):
        key = norm_repo(s.get("url")) or nname(s.get("name"))
        L.append({"listing_id": f"it-developers-italia:{key}", "catalogue_id": "it-developers-italia", "name_as_listed": s.get("name"),
                  "repo_url": s.get("url"), "publisher_as_listed": s.get("publisher"), "categories_as_listed": (s.get("categories") or []),
                  "taxonomy_categories": tcats(pc.get(str(c).lower()) for c in (s.get("categories") or [])),
                  "maintenance_type": s.get("maintenance"), "software_type": s.get("softwareType"), "country": "IT",
                  "metadata_format": "publiccode.yml", "retrieved": d.get("fetched")})
    d = newest("opencode-softwareverzeichnis")
    for s in (d.get("entries") or []):
        L.append({"listing_id": f"de-opencode:{s.get('path')}", "catalogue_id": "de-opencode", "name_as_listed": s.get("name"),
                  "catalogue_entry_url": s.get("url"), "repo_url": f"https://gitlab.opencode.de/{s['path']}" if s.get("path") else None,
                  "publisher_as_listed": (s.get("path") or "").split("/")[0] or None,
                  "categories_as_listed": (s.get("publiccode_categories") or []),
                  "taxonomy_categories": tcats(pc.get(str(c).lower()) for c in (s.get("publiccode_categories") or [])),
                  "maintenance_type": s.get("maintenance"), "software_type": s.get("softwareType"), "country": "DE",
                  "metadata_format": "publiccode.yml" if s.get("has_publiccode") else "own", "retrieved": d.get("fetched")})
    d = newest("sill-categories-and-similar")
    for s in (d.get("software") or []):
        cats = tcats([maps.get("sill_categories", {}).get(c) for c in (s.get("categories") or [])]) or sorted(examples.get(nname(s.get("name")), []))
        subs = [x.get("name") for x in (s.get("similar") or []) if x.get("name")]  # filtered in build_software
        L.append({"listing_id": f"fr-sill:{s.get('id')}", "catalogue_id": "fr-sill", "catalogue_entry_id": s.get("id"),
                  "name_as_listed": s.get("name"), "catalogue_entry_url": s.get("url"), "categories_as_listed": (s.get("categories") or []),
                  "taxonomy_categories": cats, "platforms": (s.get("runtimePlatforms") or []), "country": "FR",
                  "similar_external": sorted(set(subs)), "retrieved": d.get("fetched")})
    d = newest("offentligkod")
    for s in (d.get("entries") or []):
        kw = maps.get("offentligkod_keywords", {}).get(s.get("keyword"))
        L.append({"listing_id": f"offentligkod:{norm_repo(s.get('url')) or nname(s.get('name'))}", "catalogue_id": "offentligkod",
                  "name_as_listed": s.get("name"), "repo_url": s.get("url"), "categories_as_listed": as_list(s.get("keyword")),
                  "taxonomy_categories": tcats([kw]) or sorted(examples.get(nname(s.get("name")), [])), "used_by": (s.get("users") or []),
                  "country": "SE", "retrieved": d.get("fetched")})
    d = newest("os2-products")
    for s in (d.get("products") or []):
        L.append({"listing_id": f"dk-os2:{s.get('product')}", "catalogue_id": "dk-os2", "name_as_listed": s.get("product"),
                  "catalogue_entry_url": s.get("url"), "taxonomy_categories": sorted(examples.get(nname(s.get("product")), [])),
                  "country": "DK", "retrieved": d.get("fetched")})
    d = newest("comptoir-du-libre-cartographie")
    seen: dict[str, dict] = {}
    for path, c in (d.get("categories") or {}).items():
        key = re.sub(r"^fr/cartographie/|/\d+$", "", path)
        tgt = maps.get("comptoir_cartographie", {}).get(key)
        for nm, _users in (c.get("software") or []):
            r = seen.setdefault(nname(nm), {"listing_id": f"fr-comptoir:{nname(nm)}", "catalogue_id": "fr-comptoir", "name_as_listed": nm,
                                            "categories_as_listed": [], "taxonomy_categories": [], "country": "FR", "retrieved": d.get("fetched")})
            r["categories_as_listed"].append(c.get("label_slug") or key)
            if tgt and tgt not in r["taxonomy_categories"]:
                r["taxonomy_categories"].append(tgt)
            for x in examples.get(nname(nm), []):
                if x not in r["taxonomy_categories"]:
                    r["taxonomy_categories"].append(x)
    L += seen.values()
    for r in L:
        r["repo_key"] = norm_repo(r.get("repo_url"))
    return L


def example_links(tx: dict, L: list[dict]) -> list[tuple[str, str]]:
    """Curated identity from taxonomy examples: one example lists the same software in several catalogues."""
    by_cat_id, by_repo, by_name = {}, {}, {}
    for x in L:
        cid = x["catalogue_id"]
        if x.get("catalogue_entry_id") is not None:
            by_cat_id[(cid, str(x["catalogue_entry_id"]))] = x["listing_id"]
        if x.get("repo_key"):
            by_repo.setdefault(x["repo_key"], x["listing_id"])
        by_name.setdefault((cid, nname(x.get("name_as_listed"))), x["listing_id"])
    tomap = {"SILL": "fr-sill", "Comptoir du Libre": "fr-comptoir", "Developers Italia": "it-developers-italia",
             "offentligkod.se": "offentligkod", "openCoDE": "de-opencode", "OS2": "dk-os2"}
    pairs = []
    for d in tx["t"].get("domains", []):
        for c in d.get("categories", []):
            for ex in c.get("examples", []):
                ids = []
                for r in ex.get("refs", []):
                    cid = next((v for k, v in tomap.items() if r.get("catalogue", "").startswith(k)), None)
                    hit = (by_cat_id.get((cid, str(r.get("id")))) if r.get("id") is not None else None) \
                        or (by_repo.get(norm_repo(r.get("repo"))) if r.get("repo") else None) \
                        or (by_name.get((cid, nname(ex["name"]))) if cid else None)
                    if hit:
                        ids.append(hit)
                pairs += [(ids[0], i) for i in ids[1:]]
    return pairs


# ---------------------------------------------------------------- software: model

def build_software(tx: dict, cidx: dict, stake_names: dict) -> dict:
    S = jsonl(SWD / "software.jsonl")
    files = latest_listing_files()
    L = [x for f in files for x in jsonl(f)]
    R, D = jsonl(SWD / "relations.jsonl"), jsonl(SWD / "diffs.jsonl")
    H = jsonl(SWD / "repo-health.jsonl")
    if S:
        mode = "canonical"
    elif L:
        mode = "listings"
    else:
        mode, L = "fallback", fallback_listings(tx)
    lid = {}
    for x in L:
        x.setdefault("listing_id", f"{x.get('catalogue_id')}:{x.get('catalogue_entry_id') or x.get('name_as_listed')}")
        x.setdefault("catalogue_id", str(x["listing_id"]).split(":")[0])
        if not x.get("repo_key"):
            x["repo_key"] = norm_repo(x.get("repo_url"))
        lid[x["listing_id"]] = x

    groups: dict[str, list[str]] = {}
    swrec: dict[str, dict] = {}
    if mode == "canonical":
        for s in S:
            sid = str(s.get("sw_id") or s.get("id") or "")
            if sid:
                swrec[sid] = s
                groups.setdefault(sid, [])
        link = {}
        for x in L:
            sid = x.get("sw_id") or x.get("software_id")
            if sid in swrec:
                link[x["listing_id"]] = sid
        for sid, s in swrec.items():
            for l_ in as_list(s.get("listing_ids")) + as_list(s.get("listings")) + as_list(s.get("primary_listing_id")):
                l_ = label_of(l_) if isinstance(l_, dict) else l_
                if l_ in lid:
                    link.setdefault(l_, sid)
        for r in R:
            if r.get("type") in ("same", "mirror"):
                a, b = r.get("from"), r.get("to")
                if a in lid and b in swrec:
                    link.setdefault(a, b)
                elif b in lid and a in swrec:
                    link.setdefault(b, a)
        for l_, sid in link.items():
            groups[sid].append(l_)
        for l_ in lid:
            if l_ not in link:
                groups["l:" + l_] = [l_]
    else:
        parent = {k: k for k in lid}

        def find(a):
            while parent[a] != a:
                parent[a] = parent[parent[a]]
                a = parent[a]
            return a

        def union(a, b):
            if a in parent and b in parent:
                ra, rb = find(a), find(b)
                if ra != rb:
                    parent[max(ra, rb)] = min(ra, rb)
        by_repo: dict[str, str] = {}
        for k, x in lid.items():
            rk = x.get("repo_key")
            if rk and rk.count("/") >= 2:  # host/owner/repo, never a bare org
                union(by_repo.setdefault(rk, k), k)
            ci = x.get("cross_ids")
            pairs = [(ck, vv) for ck, v in ci.items() for vv in as_list(v)] if isinstance(ci, dict) else [(None, v) for v in as_list(ci)]
            for ck, vv in pairs:
                union(k, f"{ck}:{vv}" if ck and f"{ck}:{vv}" in parent else str(vv))
        for r in R:
            if r.get("type") in ("same", "mirror"):
                union(str(r.get("from")), str(r.get("to")))
        if mode == "fallback":
            for a, b in example_links(tx, L):
                union(a, b)
        for k in lid:
            groups.setdefault(find(k), []).append(k)

    # stable public ids
    recs = []
    rel_by: dict[str, list] = collections.defaultdict(list)
    for r in R:
        for k in (r.get("from"), r.get("to")):
            if k:
                rel_by[str(k)].append(r)
    diff_by: dict[str, list] = collections.defaultdict(list)
    for d in D:
        for k in ("sw_id", "a", "b", "listing_a", "listing_b", "from", "to", "listing_id"):
            if d.get(k):
                diff_by[str(d[k])].append(d)
    health_by: dict[str, list] = collections.defaultdict(list)
    for h in H:
        for k in ("sw_id", "listing_id"):
            if h.get(k):
                health_by[str(h[k])].append(h)
        rk = h.get("repo_key") or norm_repo(h.get("repo_url") or h.get("url") or h.get("repo"))
        if rk:
            health_by["repo:" + rk].append(h)

    prop = tx["maps"].get("proprietary_products", {})
    canon, pcat = prop.get("canonical_names", {}), prop.get("category_of_product", {})

    def substitute(v, cats):
        """Taxonomy rule (TAXONOMY.md §1.6): a declared similar product counts only if it is in the curated proprietary list
        and shares a category with the free software."""
        p = canon.get(label_of(v))
        return p if p and set(pcat.get(p, [])) & cats else None

    curated: dict[str, set] = collections.defaultdict(set)  # catalogue URL of a free software -> proprietary products (taxonomy.json)
    for d_ in tx["t"].get("domains", []):
        for c_ in d_.get("categories", []):
            for sb in c_.get("substitutes", []):
                for ev in sb.get("evidence", []):
                    if ev.get("url") and sb.get("product"):
                        curated[ev["url"]].add(sb["product"])

    for gid, lids in groups.items():
        ls = [lid[k] for k in lids]
        s = swrec.get(gid, {})
        names = [x.get("name_as_listed") for x in ls if x.get("name_as_listed")]
        name = s.get("canonical_name") or s.get("name") or (collections.Counter(names).most_common(1)[0][0] if names else gid)
        if mode == "canonical" and gid in swrec:
            pid = gid
        else:
            base = next((x["repo_key"] for x in ls if x.get("repo_key")), None) or name
            pid = slug(base, 50) + "-" + crc(min(lids) if lids else gid)[:6]
        repo = s.get("upstream_repo") or next((x.get("repo_url") for x in ls if x.get("repo_url")), None)
        lic = [label_of(v) for v in as_list(s.get("licence_spdx"))] or sorted({str(x["licence_as_listed"]) for x in ls if x.get("licence_as_listed")})
        cats = set(as_list(s.get("taxonomy_categories")))
        for x in ls:
            cats |= set(as_list(x.get("taxonomy_categories")))
        doms = {c.split(":", 1)[1] if c.startswith("domain:") else c.split(".")[0] for c in cats if c}
        for x in ls:
            doms |= set(as_list(x.get("taxonomy_domains")))
        cats = {c for c in cats if c and not c.startswith("domain:")}
        subs = sorted({label_of(v) for v in as_list(s.get("substitutes")) if label_of(v)}
                      | {p for x in ls for v in as_list(x.get("similar_external")) for p in [substitute(v, cats)] if p}
                      | {p for x in ls for p in curated.get(x.get("catalogue_entry_url") or "", ())})
        maint = []
        for m_ in as_list(s.get("maintainers")):
            nm = stake_names.get(m_, (label_of(m_), ""))[0] if isinstance(m_, str) else label_of(m_)
            if nm and nm not in maint:
                maint.append(nm)
        for x in ls:
            for k in ("maintainer_as_listed", "publisher_as_listed"):
                for v in as_list(x.get(k)):
                    nm = label_of(v)
                    if nm and nm not in maint:
                        maint.append(nm)
        kat = sorted({x["catalogue_id"] for x in ls})
        cc = set()
        for k in kat:
            c = cat_info(k, cidx)[1]
            if c:
                cc.add(c)
        for x in ls:
            for c in as_list(x.get("country")):
                if isinstance(c, str) and re.fullmatch(r"[A-Z]{2}", c.upper()):
                    cc.add(c.upper())
        for m_ in as_list(s.get("maintainers")):
            if isinstance(m_, str) and stake_names.get(m_, ("", ""))[1]:
                cc.add(stake_names[m_][1])
        keys = [gid, *lids]
        rels = {json.dumps(r, sort_keys=True): r for k in keys for r in rel_by.get(k, [])}
        rels = list(rels.values())
        diffs = list({json.dumps(d, sort_keys=True): d for k in keys for d in diff_by.get(k, [])}.values())
        hk = keys + ["repo:" + x["repo_key"] for x in ls if x.get("repo_key")] + (["repo:" + norm_repo(repo)] if norm_repo(repo) else [])
        health = list({json.dumps(h, sort_keys=True): h for k in hk for h in health_by.get(k, [])}.values())
        status = s.get("status") or next((str(x["status_as_listed"]) for x in ls if x.get("status_as_listed")), None)
        if not status and any(h.get("archived") is True or h.get("status") == "archived" for h in health):
            status = "archived"
        var = any(r.get("type") in ("fork", "variant", "distribution") for r in rels)
        recs.append({"id": pid, "gid": gid, "name": str(name), "repo": repo, "homepage": s.get("homepage"), "lic": lic,
                     "cats": sorted(cats), "doms": sorted(doms), "subs": subs, "maint": maint, "status": status or "unknown",
                     "cc": sorted(cc), "kat": kat, "lids": lids, "alt": sorted(set(names) - {name})[:6], "rels": rels,
                     "diffs": diffs, "health": health, "var": var})
    recs.sort(key=lambda r: (-len(r["kat"]), r["name"].lower()))
    return {"mode": mode, "recs": recs, "listings": lid, "files": [f.name for f in files], "n_software_file": len(S),
            "relations": R, "diffs": D, "health": H}


ORIGIN_LABEL = {"assertion": "the project itself", "catalogue-record": "the catalogue", "observation": "a copy kept elsewhere",
                "unresolved": "not established", "unknown": "not known yet"}
BASIS_LABEL = {"publisher": "published by a public body", "forge": "hosted on a public-sector forge", "curated": "chosen by the catalogue",
               "request": "the project asked to be listed", "dependency": "a dependency of listed software", "unknown": "not stated by the source"}


def load_origin() -> tuple[dict, dict, dict]:
    """Origin of each listing and the copy-of relations (#37), streamed line by line from mapping/software/.
    Returns (listing_id -> (origin, method, admission basis, declared url),
             software id -> copies of it kept elsewhere, software id -> what it is a copy of when that is another record)."""
    origin: dict[str, tuple] = {}
    copies: dict[str, list] = collections.defaultdict(list)
    copy_of: dict[str, list] = collections.defaultdict(list)

    def lines(p):
        if p.exists():
            with p.open(encoding="utf-8") as f:
                for line in f:
                    if line.strip():
                        try:
                            yield json.loads(line)
                        except ValueError:   # file being rewritten by the origin stage
                            continue
    for x in lines(SWD / "origin.jsonl"):
        if x.get("listing_id"):
            origin[x["listing_id"]] = (sys.intern(str(x.get("origin") or "unknown")), sys.intern(str(x.get("origin_method") or "")),
                                       sys.intern(str(x.get("admission_basis") or "unknown")), x.get("declared_url"))
    for c in lines(SWD / "copy-of.jsonl"):
        a, b = c.get("from"), c.get("to")
        if b:
            copies[b].append(c)
        if a and b and a != b:
            copy_of[a].append(c)
    return origin, copies, copy_of


def software_view(m: dict, en: dict, avail: list[str], modified: str, cidx: dict, tx: dict) -> dict:
    recs, L = m["recs"], m["listings"]
    doms, cats = tx["doms"], tx["cats"]
    gen = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    # ---- JSON: compact index + sharded details
    kat_all = sorted({k for r in recs for k in r["kat"]})
    index = {"generated": gen, "mode": m["mode"], "license": "CC BY 4.0",
             "catalogues": {k: list(cat_info(k, cidx)) for k in kat_all}, "domains": doms, "categories": cats,
             "fields": {"i": "id", "n": "name", "a": "other names as listed", "c": "countries", "k": "catalogues", "d": "taxonomy domains",
                        "g": "taxonomy categories", "l": "licences", "m": "maintainers/publishers", "s": "proprietary products substituted",
                        "t": "status", "v": "has forks/variants/distributions", "r": "repository", "x": "number of listings"},
             "items": [{"i": r["id"], "n": r["name"], "a": r["alt"], "c": r["cc"], "k": r["kat"], "d": r["doms"], "g": r["cats"],
                        "l": sorted({lic_family(x) for x in r["lic"]}), "m": r["maint"][:8], "s": r["subs"], "t": r["status"], "v": int(r["var"]), "r": re.sub(r"^https?://(www\.)?", "", r["repo"] or ""),
                        "x": len(r["lids"])} for r in recs]}
    index["items"] = [{k: v for k, v in it.items() if v not in ([], None, "", 0) or k in ("i", "n", "t")} for it in index["items"]]
    index = mask(index)
    dump("api/software.json", index)
    shards: dict[int, dict] = collections.defaultdict(dict)
    drop = {"raw_hash", "extra"}
    origin, copies, copy_of = load_origin()
    pid_of = {r["gid"]: r["id"] for r in recs}
    name_of = {r["gid"]: r["name"] for r in recs}

    def copy_row(c, other):
        """One copy-of relation as shown on a software page; ``other`` is the software id at the other end (None: same record)."""
        row = {"copy": c.get("fetched_from"), "original": c.get("declared_url"), "listing_id": c.get("listing_id"),
               "catalogue": cat_info(str(c.get("listing_id") or "").split(":")[0], cidx)[0], "method": re.sub(r"^origin: ", "", str(c.get("method") or "")),
               "evidence_url": c.get("evidence_url"), "confidence": c.get("confidence")}
        if other and other in pid_of:
            row["record"], row["record_name"] = pid_of[other], name_of[other]
        return {k: v for k, v in row.items() if v not in (None, "")}
    for r in recs:
        lst = []
        for k in r["lids"]:
            x = {a: b for a, b in L[k].items() if a not in drop}
            if isinstance(x.get("used_by"), list):
                x["used_by"] = x["used_by"][:20]
            x["catalogue_name"] = cat_info(x["catalogue_id"], cidx)[0]
            o = origin.get(k)
            if o:   # who wrote the record and why it is listed (#37); never overwrites a field of the listing
                for a, b in zip(("origin", "origin_method", "admission_basis", "declared_url"), o):
                    if b and a not in x:
                        x[a] = b
            lst.append(x)
        rec = {"id": r["id"], "name": r["name"], "repo": r["repo"], "homepage": r["homepage"], "listings": lst,
               "relations": r["rels"], "diffs": r["diffs"], "health": r["health"]}
        kept = [copy_row(c, c.get("from") if c.get("from") != r["gid"] else None) for c in copies.get(r["gid"], [])]
        of = [copy_row(c, c.get("to")) for c in copy_of.get(r["gid"], [])]
        if kept:
            rec["copies"] = kept[:40]
            rec["copies_total"] = len(kept)
        if of:
            rec["copy_of"] = of[:20]
        shards[zlib.crc32(r["id"].encode()) % SHARDS][r["id"]] = mask(rec)
    for i in range(SHARDS):
        dump(f"api/software/d{i}.json", shards.get(i, {}))

    # ---- statistics
    n = len(recs)
    by_cc = collections.Counter(c for r in recs for c in r["cc"])
    by_dom = collections.Counter(d for r in recs for d in r["doms"])
    by_cat = collections.Counter(c for r in recs for c in r["cats"])
    by_sub = collections.Counter(s for r in recs for s in r["subs"])
    by_kat_sw = collections.Counter(k for r in recs for k in r["kat"])
    by_kat_l = collections.Counter(x["catalogue_id"] for x in L.values())
    by_lic = collections.Counter(f for r in recs for f in {lic_family(x) for x in r["lic"]})
    by_st = collections.Counter(r["status"] for r in recs)
    multi = collections.Counter(min(len(r["kat"]), 4) for r in recs)
    rel_t = collections.Counter(r.get("type", "?") for r in m["relations"])
    diff_t = collections.Counter(f'{d.get("type", "?")}' for d in m["diffs"])
    multi_n = sum(v for k, v in multi.items() if k >= 2)
    by_origin = collections.Counter(origin[k][0] for k in L if k in origin)
    by_basis = collections.Counter(origin[k][2] for k in L if k in origin)
    copies_n = [g for g in copies if g in pid_of]

    def fh(key):
        return lambda r: f"#{key}={r[2] if len(r) > 2 else r[0]}"
    top_k = [k for k, _ in by_kat_sw.most_common(10)]
    kshort = {k: cat_info(k, cidx)[0] for k in top_k}
    pair = collections.Counter((a, b) for r in recs for a in r["kat"] for b in r["kat"])
    ov = heat(top_k, top_k, lambda a, b: pair[(a, b)],
              "Software listed in both catalogues (diagonal: all software in the catalogue)", "Catalogue",
              col_labels=kshort, totals=False, row_labels=kshort)
    mode_note = {
        "canonical": "Software records come from the canonical software table (track S); listings are linked by repository, publiccode.yml and catalogue cross-links.",
        "listings": "Track S has harvested catalogue listings but no canonical software table yet: listings are grouped <strong>provisionally</strong> by identical repository URL or declared cross-catalogue id. Name-only matches are never merged, so overlap is under-counted.",
        "fallback": "Track S data is not available yet: listings are read from the catalogue exports used for the taxonomy (Developers Italia, openCoDE, SILL, Comptoir du Libre, offentligkod.se, OS2) and grouped <strong>provisionally</strong> by repository URL and the curated cross-catalogue examples of the taxonomy. Name-only matches are never merged, so overlap is under-counted.",
    }[m["mode"]]
    stats = (
        tiles([("software records", n), ("catalogue listings", len(L)), ("catalogues", len(by_kat_l)),
               ("listed in 2+ catalogues", multi_n), ("with a proprietary product substituted", sum(1 for r in recs if r["subs"]))])
        + f'<p class="note">{mode_note} Generated {e(gen)}.</p>'
        + '<div class="grid2">'
        + f'<div class="card"><h3>Software per country</h3><p class="small">Country of the catalogue, the listing or the maintainer; one record can count for several countries.</p>{bars(by_cc.most_common(30), "Software per country", href=fh("country"))}</div>'
        + f'<div class="card"><h3>Software per catalogue</h3>{bars([(cat_info(k, cidx)[0], v, k) for k, v in by_kat_sw.most_common(25)], "Software per catalogue", href=fh("catalogue"))}'
        + f'<p class="small">Listings per catalogue: {e(", ".join(f"{cat_info(k, cidx)[0]} {v:,}" for k, v in by_kat_l.most_common()))}.</p></div>'
        + f'<div class="card"><h3>Per taxonomy domain</h3>{bars([(doms.get(k, k), v, k) for k, v in by_dom.most_common()], "Software per taxonomy domain", href=fh("domain"))}</div>'
        + f'<div class="card"><h3>Top categories</h3>{bars([(cats.get(k, k), v, k) for k, v in by_cat.most_common(25)], "Software per taxonomy category", href=fh("category"))}</div>'
        + f'<div class="card"><h3>Alternatives per proprietary product</h3><p class="small">Open-source software declared as an alternative to the product (source: catalogue declarations filtered by category, see the taxonomy method).</p>{bars(by_sub.most_common(30), "Open-source alternatives per proprietary product", href=fh("substitutes"))}</div>'
        + f'<div class="card"><h3>Licences (family)</h3>{bars(by_lic.most_common(20), "Software per licence", href=fh("licence"))}'
        + f'<p class="small">{sum(1 for r in recs if not r["lic"]):,} records without a licence in any listing.</p></div>'
        + f'<div class="card"><h3>In how many catalogues?</h3>{bars([(f"{k}{"+" if k == 4 else ""} catalogue{"s" if k > 1 else ""}", multi[k]) for k in sorted(multi)], "Software by number of catalogues listing it", total=n)}</div>'
        + f'<div class="card"><h3>Status</h3>{bars(by_st.most_common(), "Software per status", total=n, href=fh("status"))}'
        + (f'<h3>Relations</h3>{bars(rel_t.most_common(), "Relations by type")}' if rel_t else '<p class="small">Typed relations (mirror, fork, variant, distribution, deployment): none recorded yet.</p>')
        + (f'<h3>Differences between listings</h3>{bars(diff_t.most_common(), "Listing differences by type")}' if diff_t else "")
        + "</div>"
        + (f'<div class="card" id="origin"><h3>Who wrote each record</h3><p class="small">For every listing: the project itself (read from its own repository), '
           f'the catalogue (an entry written about the project), or a copy of the project kept elsewhere. {len(copies_n):,} software records have at least one known copy. '
           f'<a href="{REPO}/blob/main/docs/FEDERATION-PROFILE.md" rel="noopener">Why it matters</a>.</p>'
           + bars([(ORIGIN_LABEL.get(k, k), v) for k, v in by_origin.most_common()], "Listings by who wrote the record", total=sum(by_origin.values()))
           + '<h3>Why it is listed</h3>' + bars([(BASIS_LABEL.get(k, k), v) for k, v in by_basis.most_common()], "Listings by reason for listing", total=sum(by_basis.values()))
           + "</div>" if by_origin else "")
        + "</div>"
        + f"<h3>Overlap between catalogues</h3><p class=small>Top {len(top_k)} catalogues by software count. Columns use catalogue ids; hover for names.</p>{ov}")

    url = f"{BASE}/en/software/"
    title = "Explore open-source software in EU public-sector catalogues | EU Reuse Software Catalogue"
    desc = (f"Searchable database of {n:,} open-source software records from {len(by_kat_l)} public-sector catalogues "
            f"({len(L):,} listings): countries, taxonomy, licences, maintainers, proprietary products substituted, overlap between catalogues.")
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › Explore software</nav>'
            '<h1>Explore public-sector open-source software</h1>'
            '<p class="lead">One record per software, with every catalogue listing side by side: what each catalogue says about its name, '
            'licence, version, maintainer and category, and how the copies relate (mirror, fork, variant, distribution, deployment). '
            f'Data: <a href="{BASE}/api/software.json">JSON index</a> · <a href="{REPO}/blob/main/mapping/SOFTWARE-IDENTITY.md" rel="noopener">data model</a> · '
            f'<a href="{REPO}/blob/main/mapping/taxonomy/TAXONOMY.md" rel="noopener">taxonomy</a>. Agent-compiled, pending human review.</p>'
            f'<section id="browse"><h2>Search the database</h2>'
            + explorer("software", "Search name, repository, maintainer, licence…", "../../api/software.json")
            + f'</section><section id="stats"><h2>Statistics</h2>{stats}</section>'
            '<section id="limits"><h2>Limits</h2><p>Catalogues describe software in their own vocabulary; categories are mapped through the '
            'project taxonomy crosswalk and may be ambiguous. A missing catalogue, licence or alternative is a research gap, not a fact. '
            'Proprietary product names are used only to say what a free alternative replaces; no vendor endorsement.</p></section>')
    ld = graph("en", title, desc, url, modified, "CollectionPage", [("EU Reuse Software Catalogue", f"{BASE}/en/"), ("Explore software", url)], avail,
               extra=[{"@type": "Dataset", "@id": f"{url}#dataset", "name": "Open-source software in EU public-sector catalogues",
                       "description": desc, "url": url, "dateModified": modified, "license": LICENSE, "isAccessibleForFree": True,
                       "creator": {"@id": f"{BASE}/#org"}, "publisher": {"@id": f"{BASE}/#org"},
                       "keywords": ["open source", "public sector", "software catalogue", "publiccode.yml", "software reuse", "digital sovereignty"],
                       "spatialCoverage": {"@type": "Place", "name": "European Union"},
                       "variableMeasured": ["country", "catalogue", "taxonomy category", "licence", "maintainer", "proprietary product substituted", "status"],
                       "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/api/software.json"}]}],
               page_extra={"mainEntity": {"@id": f"{url}#dataset"}})
    return write("software", title, desc, url, body, en, avail, ld, "0.7",
                 f"- [Explore software: searchable database of public-sector open-source software]({url}) · [Markdown]({url}index.md) · [JSON]({BASE}/api/software.json): {n:,} software records, {len(L):,} catalogue listings, statistics by country, taxonomy, licence, proprietary product substituted, catalogue overlap")


# ---------------------------------------------------------------- stakeholders

LEVEL_KIND = {"eu": "public-body", "national": "public-body", "region": "public-body", "province": "public-body", "city": "public-body",
              "agency": "public-body", "inhouse": "in-house"}
SKIP_LEVELS = {"city-stat", "region-stat", "meta", "initiative"}
ASSOC_CAT = {"a-public-it-providers": "Associations of public IT providers", "b-local-regional-gov": "Local and regional government associations",
             "c-oss-public-sector": "Open-source / public-sector communities", "d-public-cio": "Public CIO networks",
             "e-procurement": "Central purchasing and aggregation bodies", "f-standards-interop": "Standards and interoperability bodies"}
KIND_LABEL = {"public-body": "Public body", "in-house": "In-house IT company", "cost-sharing": "Cost-sharing body (shared IT)",
              "aggregation": "Aggregation / central purchasing", "association": "Association / network"}
CS_TYPE = {"cost_sharing_body": "Cost-sharing body", "in_house_it_company": "Single-owner in-house IT company", "public_it_agency": "Public IT agency"}


def forge_evidence(x: dict) -> list[dict]:
    """Forges of a cost-sharing body with how each was found (``forges_evidence``, when the record has it).
    Accepts a list of objects with a url, or an object keyed by forge url; keeps method, evidence url, quote, date, model."""
    ev = x.get("forges_evidence")
    if not ev:
        return []
    items = [{"url": k, **(v if isinstance(v, dict) else {"method": v})} for k, v in ev.items()] if isinstance(ev, dict) else \
        [i for i in ev if isinstance(i, dict)]
    out, seen = [], set()
    for i in items:
        url = i.get("url") or i.get("forge") or i.get("forge_url")
        if not isinstance(url, str) or not url.startswith("http") or url in seen:
            continue
        seen.add(url)
        src = i.get("evidence_url") or i.get("source_url") or i.get("found_on") or (i.get("url_any_of") or [None])[0] or i.get("evidence")
        row = {"url": url, "repos": i.get("repos") if i.get("repos") is not None else i.get("repo_count"), "method": i.get("method"),
               "evidence": src if isinstance(src, str) else None, "quote": i.get("quote"), "date": i.get("date") or i.get("checked"),
               "status": i.get("status") or i.get("verified"), "model": i.get("model")}
        out.append({k: v for k, v in row.items() if v not in (None, "", [])})
    for u in x.get("forges") or []:   # a forge without an evidence row is still shown
        if isinstance(u, str) and u not in seen:
            out.append({"url": u})
    return out


def build_stakeholders() -> tuple[list[dict], dict]:
    base: dict[str, dict] = {}
    for f in sorted(DATA.glob("entities-*.jsonl")):
        for x in jsonl(f):
            if x.get("id"):
                base[x["id"]] = {**base.get(x["id"], {}), **x, "_src": [f.name]}
    for f in sorted(DATA.glob("deep-*.jsonl")):
        for x in jsonl(f):
            if x.get("id"):
                old = base.get(x["id"], {})
                base[x["id"]] = {**old, **x, "_src": old.get("_src", []) + [f.name]}
    offers: dict[str, list] = collections.defaultdict(list)
    for o in jsonl(TAXD / "offers.jsonl"):
        for i in as_list(o.get("entity_ids")):
            offers[i] += o.get("offers", [])
    recs = []

    def forges(x):
        rc = x.get("repo_counts") if isinstance(x.get("repo_counts"), dict) else {}
        out = [{"url": u, "repos": rc.get(u)} for u in as_list(x.get("forge_urls"))]
        out += [{"url": u, "repos": v} for u, v in rc.items() if u not in as_list(x.get("forge_urls"))]
        return out

    def repo_total(x):
        t = 0
        for k in ("repo_count", "repo_counts"):
            v = x.get(k)
            if isinstance(v, int):
                t = max(t, v)
            elif isinstance(v, dict):
                t = max(t, sum(n for n in v.values() if isinstance(n, int)))
        return t

    for x in base.values():
        if x.get("level") in SKIP_LEVELS:
            continue
        kind = LEVEL_KIND.get(x.get("level"), "public-body")
        recs.append({"id": x["id"], "kind": kind, "type": x.get("level"), "name": x.get("name"), "name_local": x.get("name_local"),
                     "country": x.get("country"), "legal_form": x.get("legal_form"), "owners": x.get("owners"), "term_local": x.get("term_local"),
                     "website": x.get("website"), "parent_id": x.get("parent_id"), "inhouse_operator": x.get("inhouse_operator"),
                     "oss_status": x.get("oss_status") or "unknown", "oss_policy": x.get("oss_policy"), "oss_policy_url": x.get("oss_policy_url"),
                     "forges": forges(x), "repos": repo_total(x), "catalogues": x.get("catalogue_refs"), "initiatives": x.get("initiatives"),
                     "offers": offers.get(x["id"], []), "evidence": x.get("evidence", []), "llm_runs": x.get("llm_runs"),
                     "population_or_rank": x.get("population_or_rank"), "notes": x.get("notes"), "sources": x.get("_src")})
    for f in sorted(DATA.glob("associations-*.jsonl")):
        for x in jsonl(f):
            if not x.get("id"):
                continue
            cat = x.get("category")
            orr = x.get("outreach_relevance") if isinstance(x.get("outreach_relevance"), dict) else {"level": x.get("outreach_relevance")}
            st = x.get("oss_stance") if isinstance(x.get("oss_stance"), dict) else {"summary": x.get("oss_stance")}
            summ = str(st.get("summary") or "")
            oss = "has-catalogue" if x.get("has_catalogue") else ("none-found" if not summ or summ.lower().startswith("none") else "stance")
            recs.append({"id": x["id"], "kind": "aggregation" if cat == "e-procurement" else "association", "type": cat,
                         "type_label": ASSOC_CAT.get(cat, cat), "secondary": x.get("secondary_categories"), "name": x.get("name"),
                         "name_local": x.get("name_local"), "acronym": x.get("acronym"), "country": x.get("country"),
                         "legal_form": x.get("legal_form"), "website": x.get("website"), "members_count": x.get("members_count"),
                         "member_types": x.get("member_types"), "pa_services": x.get("pa_services"), "oss_status": oss, "oss_stance": st,
                         "catalogues": as_list(x.get("has_catalogue")), "outreach": orr, "related_ids": x.get("related_ids"),
                         "offers": offers.get(x["id"], []), "evidence": x.get("evidence", []), "notes": x.get("notes"), "sources": [f.name]})
    # cost-sharing bodies and in-house IT companies read from their own sites (#30): enrich the record they relate to, else add one
    by_id = {r["id"]: r for r in recs}
    for x in jsonl(DATA / "cost-sharing-bodies.jsonl"):
        cs = {k: x.get(k) for k in ("id", "type", "subtype", "legal_form", "scope", "shared_by_several_public_bodies", "summary_en")}
        m = x.get("members") or {}
        cs["members"] = {k: m.get(k) for k in ("count", "count_source", "count_on_site", "kinds", "kinds_on_site", "named_on_site", "source_url", "date")}
        cs["member_names"] = [b["name"] for b in m.get("bodies", [])][:60]
        cs["software_count"] = (x.get("software") or {}).get("count")
        cs = {k: v for k, v in cs.items() if v not in (None, "", [], {})}
        kind = "cost-sharing" if x["type"] == "cost_sharing_body" else "in-house" if x["type"] == "in_house_it_company" else "public-body"
        tgt = next((by_id[i] for i in x.get("related_ids", []) if i in by_id), None)
        fev = forge_evidence(x)
        if tgt:
            tgt["cost_sharing"] = cs
            if fev:   # forges found for the body with how they were found; added to the forges the record already has
                have = {str(f.get("url")).rstrip("/").lower(): f for f in tgt.get("forges") or []}
                for f in fev:
                    old = have.get(str(f["url"]).rstrip("/").lower())
                    if old is not None:
                        old.update({k: v for k, v in f.items() if k != "url" and k not in old})
                    else:
                        tgt["forges"] = list(tgt.get("forges") or []) + [f]
            if kind == "cost-sharing" and tgt["kind"] in ("in-house", "aggregation", "association"): tgt["kind"] = kind
            tgt["evidence"] = list(tgt.get("evidence") or []) + [{"url": e["url_any_of"][0], "type": "web", "date": e["date"], "quote": e["quote"],
                                                                  "field": e["field"]} for e in x.get("evidence", []) if e.get("url_any_of")]
            tgt["sources"] = list(tgt.get("sources") or []) + ["cost-sharing-bodies.jsonl"]
            tgt.setdefault("website", x.get("website")); tgt.setdefault("legal_form", x.get("legal_form"))
        else:
            recs.append({"id": x["id"], "kind": kind, "type": x.get("subtype"), "type_label": CS_TYPE.get(x["type"]), "name": x.get("name"),
                         "name_local": x.get("name_registered"), "country": x.get("country"), "region": x.get("region"),
                         "legal_form": x.get("legal_form") or x.get("legal_form_declared"), "website": x.get("website"),
                         "forges": fev or [{"url": u} for u in x.get("forges", [])], "oss_status": "unknown", "cost_sharing": cs,
                         "evidence": [{"url": e["url_any_of"][0], "type": "web", "date": e["date"], "quote": e["quote"], "field": e["field"]}
                                      for e in x.get("evidence", []) if e.get("url_any_of")]
                                     + ([{"url": m["source_url"], "type": "register", "date": m.get("date"), "field": "members"}] if m.get("source_url") else []),
                         "sources": ["cost-sharing-bodies.jsonl"]})
    recs = [mask({k: v for k, v in r.items() if v not in (None, "", [], {})}) for r in recs]
    recs.sort(key=lambda r: (r.get("country") or "", KIND_LABEL.get(r["kind"], ""), str(r.get("name") or "").lower()))
    names = {r["id"]: (r.get("name", r["id"]), r.get("country", "")) for r in recs}
    return recs, names


def stakeholders_view(recs: list[dict], en: dict, avail: list[str], modified: str, tx: dict) -> dict:
    gen = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    dump("api/stakeholders.json", {"generated": gen, "license": "CC BY 4.0", "kinds": KIND_LABEL, "association_categories": ASSOC_CAT,
                                   "categories": tx["cats"], "note": "Organisations only; e-mail addresses and phone numbers removed.",
                                   "records": recs})
    n = len(recs)
    kinds = list(KIND_LABEL)
    by = collections.Counter((r.get("country", "?"), r["kind"]) for r in recs)
    ccs = sorted({c for c, _ in by}, key=lambda c: (-sum(by[(c, k)] for k in kinds), c))
    hm = heat(ccs, kinds, lambda c, k: by[(c, k)], "Records per country and type", "Country", col_labels=KIND_LABEL)
    bodies = [r for r in recs if r["kind"] in ("public-body", "in-house")]
    inh = collections.Counter(r.get("country") for r in recs if r["kind"] == "in-house")
    inh_pub = collections.Counter(r.get("country") for r in recs if r["kind"] == "in-house" and r.get("oss_status") == "publishes")
    assoc = collections.Counter(r.get("type_label", r.get("type")) for r in recs if r["kind"] in ("association", "aggregation"))
    share = []
    for t in ["eu", "national", "agency", "region", "province", "city", "inhouse"]:
        g = [r for r in bodies if r.get("type") == t]
        if g:
            share.append((f"{t} ({sum(1 for r in g if r.get('oss_status') == 'publishes')}/{len(g)})",
                          round(100 * sum(1 for r in g if r.get("oss_status") == "publishes") / len(g)), t))
    oss = collections.Counter(r.get("oss_status") for r in bodies)
    outreach = collections.Counter((r.get("outreach") or {}).get("level") or "n/a" for r in recs if r["kind"] in ("association", "aggregation"))
    with_offers = sum(1 for r in recs if r.get("offers"))
    csr = [r for r in recs if r.get("cost_sharing")]
    cs_by = collections.Counter((r.get("country", "?"), r["cost_sharing"].get("type")) for r in csr)
    cs_cc = sorted({c for c, _ in cs_by}, key=lambda c: (-sum(v for (cc, _), v in cs_by.items() if cc == c), c))
    cs_full = jsonl(DATA / "cost-sharing-bodies.jsonl")
    if cs_full:
        dump("api/cost-sharing.json", {"generated": gen, "license": "CC BY 4.0", "issue": "https://github.com/hermescenter/eu-reuse-software-catalogue/issues/30",
                                       "types": CS_TYPE, "note": "Organisations only. Italian member lists from the MEF census of public holdings; "
                                       "every other fact has a quote found on the body's own site.",
                                       "count_by_country": {c: sum(v for (cc, _), v in cs_by.items() if cc == c) for c in cs_cc},
                                       "records": [mask(x) for x in cs_full]})
    cs_card = ('<div class="card"><h3>Cost-sharing bodies and in-house IT companies per country</h3>'
               '<p class="small">Consortia, inter-municipal and shared-service IT companies, co-development communities and joint-procurement bodies, '
               f'plus single-owner in-house IT companies and public IT agencies, each read from its own site (<a href="{BASE}/api/cost-sharing.json">JSON</a>, '
               f'<a href="{REPO}/tree/main/mapping/cost-sharing" rel="noopener">method and gaps</a>).</p>'
               + heat(cs_cc, list(CS_TYPE), lambda c, k: cs_by[(c, k)], "Cost-sharing bodies and in-house IT companies per country", "Country", col_labels=CS_TYPE)
               + "</div>") if csr else ""
    stats = (tiles([("records", n), ("countries", len(ccs)), ("public bodies", sum(1 for r in recs if r["kind"] == "public-body")),
                    ("in-house IT companies", sum(inh.values())), ("associations and aggregations", sum(assoc.values())),
                    ("publishing open source (verified)", oss.get("publishes", 0))])
             + f'<p class="small">Generated {e(gen)}. Click a bar to filter the database.</p>'
             + hm + '<div class="grid2">'
             + f'<div class="card"><h3>Share publishing open source, by level</h3><p class="small">Public bodies and in-house companies with a verified forge or catalogue entry (publishes / all).</p>'
             + bars(share, "Share of bodies publishing open source by level", unit="%", href=lambda r: f"#type={r[2]}") + "</div>"
             + f'<div class="card"><h3>Open-source status (bodies)</h3>{bars(oss.most_common(), "Bodies by open-source status", total=len(bodies), href=lambda r: f"#oss={r[0]}")}'
             + '<p class="small"><em>none-found</em> and <em>unknown</em> are research gaps, not proof of absence.</p></div>'
             + f'<div class="card"><h3>In-house IT companies per country</h3>{bars(inh.most_common(), "In-house IT companies per country", href=lambda r: f"#country={r[0]}&kind=in-house")}'
             + f'<p class="small">Of which publishing open source: {e(", ".join(f"{c} {v}" for c, v in inh_pub.most_common()))}.</p></div>'
             + f'<div class="card"><h3>Associations and aggregations by category</h3>{bars(assoc.most_common(), "Associations by category")}</div>'
             + f'<div class="card"><h3>Outreach relevance (associations)</h3><p class="small">Editorial estimate of how useful the body is as an entry point to many administrations.</p>{bars(outreach.most_common(), "Associations by outreach relevance")}</div>'
             + cs_card
             + f'<div class="card"><h3>Software offers</h3><p>{with_offers:,} organisations with at least one recorded software offer '
             f'(develops, maintains, deploys/hosts, operates as a service) — see each record.</p></div></div>')
    url = f"{BASE}/en/stakeholders/"
    title = "Stakeholders: public bodies, in-house IT companies and associations in EU public-sector software | EU Reuse Software Catalogue"
    desc = (f"Searchable database of {n:,} organisations in {len(ccs)} countries: national, regional and local administrations, publicly owned in-house IT "
            "companies, central purchasing bodies and associations, with open-source status, forges, catalogues, software offers and evidence.")
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › Stakeholders</nav>'
            '<h1>Stakeholders in public-sector software</h1>'
            '<p class="lead">Who builds, buys, hosts and shares software for European public administrations: public bodies, publicly owned in-house IT companies, '
            'aggregations and associations. Every claim has an evidence link with a confidence level. '
            f'Data: <a href="{BASE}/api/stakeholders.json">JSON</a> · <a href="{REPO}/blob/main/mapping/METHODOLOGY.md" rel="noopener">methodology</a>. '
            'Organisations only: no personal names or contact details are published. Agent-compiled, pending human review.</p>'
            '<section id="browse"><h2>Search the database</h2>'
            + explorer("stakeholders", "Search name, local name, website, forge, product…", "../../api/stakeholders.json")
            + f'</section><section id="stats"><h2>Statistics</h2>{stats}</section>')
    ld = graph("en", title, desc, url, modified, "CollectionPage", [("EU Reuse Software Catalogue", f"{BASE}/en/"), ("Stakeholders", url)], avail,
               extra=[{"@type": "Dataset", "@id": f"{url}#dataset", "name": "Public bodies, in-house IT companies and associations in EU public-sector software",
                       "description": desc, "url": url, "dateModified": modified, "license": LICENSE, "isAccessibleForFree": True,
                       "creator": {"@id": f"{BASE}/#org"}, "publisher": {"@id": f"{BASE}/#org"},
                       "keywords": ["public administration", "in-house IT company", "central purchasing body", "open source", "EU"],
                       "spatialCoverage": {"@type": "Place", "name": "European Union"},
                       "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/api/stakeholders.json"}]}],
               page_extra={"mainEntity": {"@id": f"{url}#dataset"}})
    return write("stakeholders", title, desc, url, body, en, avail, ld, "0.7",
                 f"- [Stakeholders: public bodies, in-house IT companies, aggregations and associations]({url}) · [Markdown]({url}index.md) · [JSON]({BASE}/api/stakeholders.json): {n:,} organisations with open-source status, forges, offers and evidence")


# ---------------------------------------------------------------- health

def ops_log(limit: int = 400) -> tuple[list[dict], bool]:
    out = git("log", f"-n{limit}", "--date=iso-strict", "--format=%x1e%H%x1f%cI%x1f%s", "--numstat", "--",
              "mapping", "research", "catalogues", "countries")
    shallow = git("rev-parse", "--is-shallow-repository").strip() == "true"
    log = []
    for blk in out.split("\x1e")[1:]:
        head, _, rest = blk.partition("\n")
        h, date, subj = (head.split("\x1f") + ["", "", ""])[:3]
        files, rec_add, rec_del = [], 0, 0
        for ln in rest.splitlines():
            p = ln.split("\t")
            if len(p) == 3:
                a, d, path = p
                a, d = (int(a) if a.isdigit() else 0), (int(d) if d.isdigit() else 0)
                files.append([path, a, d])
                if path.endswith(".jsonl"):
                    rec_add += a
                    rec_del += d
        areas = sorted({f[0].split("/")[0] + ("/" + f[0].split("/")[1] if f[0].startswith("mapping/") and f[0].count("/") > 1 else "") for f in files})
        log.append({"h": h[:10], "date": date, "s": subj, "files": files[:60], "nfiles": len(files), "rec_add": rec_add, "rec_del": rec_del, "areas": areas})
    return log, shallow


def queue_history(limit: int = 30) -> list[dict]:
    revs = git("log", f"-n{limit}", "--format=%H %cI", "--", "research/queue/tasks.jsonl").split("\n")
    out = []
    for ln in revs:
        if not ln.strip():
            continue
        h, date = ln.split(" ", 1)
        txt = git("show", f"{h}:research/queue/tasks.jsonl")
        c = collections.Counter()
        for x in txt.splitlines():
            try:
                c[json.loads(x).get("status", "?")] += 1
            except ValueError:
                pass
        out.append({"h": h[:10], "date": date, "by_status": dict(c), "total": sum(c.values())})
    return out


PROBLEM_HEALTH = re.compile(r"auth|tls|ssl|dns|unreach|archiv|empty|timeout|error|fail|404|gone|moved|blocked", re.I)


def health_view(en: dict, avail: list[str], modified: str, stake: list[dict], sw: dict | None, cidx: dict) -> dict:
    gen = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    sids = {r["id"] for r in stake}
    issues: list[dict] = []

    def rec_link(rid):
        if rid in sids:
            return f"../stakeholders/#id={rid}"
        if rid in cidx:
            return f"../catalogues/#{rid}"
        return None

    # 1. access checks (rounds) and failures
    rounds, latest_limit = [], {}
    for f in sorted((DATA / "access-checks").glob("*.json")):
        rows = load(f, []) or []
        if not isinstance(rows, list):
            continue
        rounds.append({"file": f.name, "date": f.name[:10], "method": ", ".join(sorted({str(x.get("method", "curl")) for x in rows if isinstance(x, dict)})) or "curl",
                       "urls": len(rows), "by_scope": dict(collections.Counter(str(x.get("access_scope")) for x in rows if isinstance(x, dict))),
                       "by_limit": dict(collections.Counter(str(x["limit"]) for x in rows if isinstance(x, dict) and x.get("limit")))})
        for x in rows:
            if isinstance(x, dict) and x.get("limit"):
                latest_limit[x.get("url")] = (x["limit"], x.get("limit_note"))
    af = jsonl(DATA / "access-failures.jsonl")
    af_status = collections.Counter(x.get("status") for x in af)
    for x in af:
        if x.get("status") == "resolved":
            continue
        lim = x.get("limit") or (latest_limit.get(x.get("url")) or (None,))[0]
        if lim == "open":
            lim = "readable now (re-check and close)"
        recs_ = [r for r in as_list(x.get("records")) if isinstance(r, list)]
        link = next((rec_link(r[1]) for r in recs_ if len(r) > 1 and rec_link(r[1])), None)
        issues.append({"k": "access", "g": lim or x.get("access_scope") or "unknown", "c": x.get("country"), "n": x.get("host") or x.get("url"),
                       "u": x.get("url"), "r": link, "s": x.get("status"),
                       "d": "; ".join(as_list(x.get("reasons")) + [f"wanted: {w}" for w in as_list(x.get("wanted"))]
                                      + [f"record: {r[2] if len(r) > 2 and r[2] else r[0]}" for r in recs_[:3]])})
    for f in [TAXD / "unreadable.json", SWD / "unreadable.json"]:
        for x in load(f, []) or []:
            if isinstance(x, dict):
                issues.append({"k": "access", "g": "unreadable source", "c": x.get("country"), "n": x.get("url"), "u": x.get("url"),
                               "d": f'{x.get("reason", "")}; wanted: {x.get("wanted", "")}', "dt": x.get("checked")})

    # 2. repo health, diffs (software)
    if sw:
        idmap = {}
        for r in sw["recs"]:
            for k in [r["gid"], *r["lids"]]:
                idmap[k] = r["id"]
            for h in r["health"]:
                st = " ".join(str(h.get(k, "")) for k in ("status", "state", "error", "result"))
                if h.get("archived") is True:
                    st += " archived"
                if h.get("empty") is True:
                    st += " empty"
                if PROBLEM_HEALTH.search(st):
                    g = next((w for w in ("auth-required", "tls-fail", "dns-fail", "unreachable", "archived", "empty")
                              if w.split("-")[0] in st.lower()), (h.get("status") or "problem"))
                    issues.append({"k": "repo-health", "g": str(g), "c": ",".join(r["cc"]), "n": r["name"],
                                   "u": h.get("repo_url") or h.get("url") or r["repo"], "r": f"../software/#sw={r['id']}",
                                   "d": "; ".join(f"{k}: {v}" for k, v in h.items() if k not in ("repo_url", "url", "sw_id") and v not in (None, ""))[:400],
                                   "dt": h.get("checked")})
        for d in sw["diffs"]:
            t = str(d.get("type", ""))
            if t in ("conflict", "error", "stale"):
                sid = next((idmap[d[k]] for k in ("sw_id", "a", "b", "listing_a", "listing_b", "from", "to", "listing_id") if d.get(k) in idmap), None)
                issues.append({"k": "listing-diff", "g": f"{t}: {d.get('field', '?')}", "n": d.get("name") or sid or "",
                               "r": f"../software/#sw={sid}" if sid else None,
                               "d": "; ".join(f"{k}: {v}" for k, v in d.items() if k not in ("type", "field"))[:400]})
    # 3. catalogues with unverified counts
    for c in (load(ROOT / "catalogues" / "catalogues.json", {}) or {}).get("catalogues", []):
        if str(c.get("count")).lower() in ("n/v", "", "none", "?"):
            issues.append({"k": "catalogue", "g": "entry count not verified", "c": c.get("country"), "n": c.get("name"), "u": c.get("url"),
                           "r": f"../catalogues/#{c['id']}", "d": c.get("count_basis", ""), "dt": c.get("consulted")})
    # 4. LLM coverage
    sweeps = collections.defaultdict(set)
    sweep_dates = collections.defaultdict(set)
    for f in sorted((DATA / "llm-log").glob("sweep-*-*.json")):
        m = re.match(r"sweep-(.+)-([A-Z]{2})$", f.stem)
        if m:
            sweeps[m[1]].add(m[2])
            d = (load(f, {}) or {}).get("date")
            if d:
                sweep_dates[m[1]].add(d)
    juris = sorted(set().union(*sweeps.values())) if sweeps else []
    for llm, have in sorted(sweeps.items()):
        miss = [j for j in juris if j not in have]
        if miss:
            issues.append({"k": "llm-coverage", "g": f"sweep: {llm}", "n": f"{llm}: {len(have)}/{len(juris)} jurisdictions",
                           "u": f"{REPO}/blob/main/mapping/LLM-REVIEW-TODO.md", "d": "missing: " + " ".join(miss)})
    todo = (MAP / "LLM-REVIEW-TODO.md").read_text("utf-8") if (MAP / "LLM-REVIEW-TODO.md").exists() else ""
    for ln in todo.splitlines():
        p = [x.strip() for x in ln.strip().strip("|").split("|")]
        if ln.startswith("|") and len(p) == 4 and re.fullmatch(r"[A-Z]", p[0]):
            issues.append({"k": "llm-coverage", "g": f"entity group {p[0]}", "n": f"Group {p[0]} ({p[1]})", "u": f"{REPO}/blob/main/mapping/LLM-REVIEW-TODO.md",
                           "d": f"done: {p[2]}; missing: {p[3]}"})
    # 5. low confidence / none found
    for r in stake:
        st = r.get("oss_status")
        if r["kind"] in ("public-body", "in-house") and st in ("unknown", "none-found", "unverified-claim", "candidate"):
            issues.append({"k": "record", "g": st, "c": r.get("country"), "n": r.get("name"), "u": r.get("website"), "r": f"../stakeholders/#id={r['id']}",
                           "d": f'{KIND_LABEL[r["kind"]]} · {r.get("type")}'})
        ev = [x for x in as_list(r.get("evidence")) if isinstance(x, dict)]
        if ev and all(x.get("confidence") == "low" for x in ev):
            issues.append({"k": "record", "g": "low-confidence evidence only", "c": r.get("country"), "n": r.get("name"), "u": r.get("website"),
                           "r": f"../stakeholders/#id={r['id']}", "d": f"{len(ev)} evidence links, all low confidence"})
        if not ev:
            issues.append({"k": "record", "g": "no evidence", "c": r.get("country"), "n": r.get("name"), "r": f"../stakeholders/#id={r['id']}", "d": ""})
    # 6. queue
    tasks = jsonl(ROOT / "research" / "queue" / "tasks.jsonl")
    for t in tasks:
        if t.get("status") not in ("done", "closed", "merged"):
            issues.append({"k": "queue", "g": f'track {t.get("track")}', "c": t.get("country"), "n": t.get("title"), "s": t.get("status"),
                           "u": f'{REPO}/blob/main/{t["spec"]}' if t.get("spec") else None, "d": f'{t.get("id")} · priority {t.get("priority")} · {t.get("why", "")}'})
    issues = mask(issues)

    log, shallow = ops_log()
    qh = queue_history()
    runs = []
    for llm in sorted(sweeps):
        runs.append({"run": f"country sweep · {llm}", "date": ", ".join(sorted(sweep_dates[llm])), "scope": f"{len(sweeps[llm])} jurisdictions"})
    for f in sorted((DATA / "llm-log").glob("?-summary.json")):
        s = load(f, {}) or {}
        models = s.get("models") if isinstance(s.get("models"), dict) else {k: v for k, v in s.items() if isinstance(v, dict)}
        runs.append({"run": f"entity group {f.name[0]}", "date": s.get("date", ""),
                     "scope": ", ".join(f"{k}: {v.get('prompts', v.get('accepted', '?'))}" for k, v in models.items())})
    summ = load(DATA / "llm-sweep-summary.json", {}) or {}
    dump("api/health.json", {"generated": gen, "license": "CC BY 4.0", "shallow_history": shallow, "operations": log, "access_rounds": rounds,
                             "llm_runs": runs, "llm_sweep_per_llm": summ.get("per_llm", {}), "queue_history": qh, "issues": issues})

    kc = collections.Counter(i["k"] for i in issues)
    KL = {"access": "Access failures (URLs we could not read)", "repo-health": "Repository health", "listing-diff": "Conflicts, errors and stale listings",
          "catalogue": "Catalogues with unverified counts", "llm-coverage": "LLM coverage gaps", "record": "Records with low confidence or no result",
          "queue": "Open research tasks"}
    by_g = {k: collections.Counter(i["g"] for i in issues if i["k"] == k) for k in kc}
    tq = collections.Counter((t.get("track"), t.get("status")) for t in tasks)
    tracks = sorted({t for t, _ in tq})
    sts = sorted({s for _, s in tq})
    oplist = "".join(
        f'<li><time datetime="{e(x["date"])}">{e(x["date"][:16].replace("T", " "))}</time> · <a href="{REPO}/commit/{e(x["h"])}" rel="noopener"><code>{e(x["h"][:7])}</code></a> '
        f'{e(x["s"])}<br><span class="small">{x["nfiles"]} files · {e(", ".join(x["areas"][:6]))}'
        + (f' · records +{x["rec_add"]:,} / −{x["rec_del"]:,}' if x["rec_add"] or x["rec_del"] else "") + "</span></li>" for x in log[:60])
    rtab = "".join(f'<tr><td>{e(r["date"])}</td><td><a href="{REPO}/blob/main/mapping/data/access-checks/{e(r["file"])}" rel="noopener">{e(r["file"])}</a></td>'
                   f'<td>{e(r["method"])}</td><td>{r["urls"]}</td><td>{e(", ".join(f"{k} {v}" for k, v in r["by_scope"].items()))}</td>'
                   f'<td>{e(", ".join(f"{k} {v}" for k, v in r["by_limit"].items()))}</td></tr>' for r in rounds)
    runtab = "".join(f'<tr><td>{e(r["run"])}</td><td>{e(r["date"])}</td><td>{e(r["scope"])}</td></tr>' for r in runs)
    pl = summ.get("per_llm", {})
    pltab = "".join(f'<tr><td>{e(k)}</td><td>{v.get("proposed", "")}</td><td>{v.get("verified", "")}</td><td>{v.get("new_verified", "")}</td>'
                    f'<td>{v.get("dead", "")}</td><td>{v.get("dead_rate", "")}</td></tr>' for k, v in pl.items())
    qtab = "".join(f'<tr><td>{e(q["date"][:10])}</td><td><code>{e(q["h"][:7])}</code></td><td>{q["total"]}</td><td>{e(", ".join(f"{k} {v}" for k, v in q["by_status"].items()))}</td></tr>' for q in qh)
    body = ('<nav class="crumbs" aria-label="Breadcrumb"><a href="../../">EU Reuse Software Catalogue</a> › Health</nav>'
            '<h1>Research health dashboard</h1>'
            f'<p class="lead">How the research is run and what needs fixing: every data operation, every access-check round and LLM run, and the open issues '
            f'that block verification. Generated <strong>{e(gen)}</strong> from the repository at build time. Data: <a href="{BASE}/api/health.json">JSON</a>.</p>'
            '<p>How easy is each software catalogue to crawl and keep up to date? See the <a href="../catalogue-health/">catalogue health audit</a> '
            '(scores, evidence and recommendations per catalogue). Which software reaches the EU Open Source Solutions Catalogue, and why the rest does not: '
            '<a href="../eu-oss/">EU OSS Catalogue coverage</a> (per country, catalogue and software, with an <a href="../eu-oss/plan/">improvement plan</a>).</p>'
            + tiles([("open issues", len(issues)), ("access failures open", af_status.get("open", 0)), ("access failures resolved", af_status.get("resolved", 0)),
                     ("open research tasks", kc.get("queue", 0)), ("data commits logged", len(log))])
            + '<section id="issues"><h2>Issues to fix</h2><div class="grid2">'
            + "".join(f'<div class="card"><h3>{e(KL.get(k, k))} · {kc[k]:,}</h3>{bars(by_g[k].most_common(12), KL.get(k, k), href=lambda r, k=k: f"#kind={k}&group={r[0]}")}</div>'
                      for k in KL if kc.get(k))
            + '</div><h3>All issues</h3>'
            + explorer("health", "Search issue, host, record, country…", "../../api/health.json")
            + '</section>'
            + '<section id="queue"><h2>Research queue</h2>'
            + (heat(tracks, sts, lambda t, s: tq[(t, s)], "Tasks per track and status", "Track") if tasks else '<p class="small">No queue file.</p>')
            + (f'<h3>Queue snapshots</h3><div class="tw"><table><thead><tr><th scope=col>Date</th><th scope=col>Commit</th><th scope=col>Tasks</th><th scope=col>By status</th></tr></thead><tbody>{qtab}</tbody></table></div>' if qtab else "")
            + '</section><section id="operations"><h2>Operations log</h2>'
            + ('<p class="note">The build ran on a shallow git clone: only the latest commits are listed.</p>' if shallow else "")
            + f'<p class="small">Commits touching <code>mapping/</code>, <code>research/</code>, <code>catalogues/</code> or <code>countries/</code>; '
            f'“records” = lines added/removed in JSONL datasets. Latest {min(60, len(log))} shown; all {len(log)} in the JSON.</p><ol class="ops">{oplist}</ol>'
            + f'<h3>Access-check rounds</h3><div class="tw"><table><thead><tr><th scope=col>Date</th><th scope=col>File</th><th scope=col>Method</th><th scope=col>URLs</th><th scope=col>Access scope</th><th scope=col>Limit</th></tr></thead><tbody>{rtab}</tbody></table></div>'
            + f'<h3>LLM runs</h3><div class="tw"><table><thead><tr><th scope=col>Run</th><th scope=col>Date</th><th scope=col>Scope</th></tr></thead><tbody>{runtab}</tbody></table></div>'
            + (f'<h3>Cross-LLM sweep results</h3><div class="tw"><table><thead><tr><th scope=col>LLM</th><th scope=col>URLs proposed</th><th scope=col>Verified</th><th scope=col>New verified</th><th scope=col>Dead</th><th scope=col>Dead rate</th></tr></thead><tbody>{pltab}</tbody></table></div>' if pltab else "")
            + "</section>")
    url = f"{BASE}/en/health/"
    title = "Research health dashboard: operations log and issues to fix | EU Reuse Software Catalogue"
    desc = f"Public internals of the EU Reuse Software Catalogue research: {len(log)} data operations, access-check rounds, LLM runs and {len(issues):,} open issues (blocked sources, conflicts, coverage gaps, open tasks)."
    ld = graph("en", title, desc, url, modified, "WebPage", [("EU Reuse Software Catalogue", f"{BASE}/en/"), ("Health", url)], avail,
               extra=[{"@type": "Dataset", "@id": f"{url}#dataset", "name": "EU Reuse Software Catalogue research operations and open issues", "description": desc,
                       "url": url, "dateModified": modified, "license": LICENSE, "isAccessibleForFree": True, "creator": {"@id": f"{BASE}/#org"},
                       "publisher": {"@id": f"{BASE}/#org"},
                       "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": f"{BASE}/api/health.json"}]}])
    return write("health", title, desc, url, body, en, avail, ld, "0.4",
                 f"- [Research health dashboard]({url}) · [Markdown]({url}index.md) · [JSON]({BASE}/api/health.json): operations log, access-check rounds, LLM runs, {len(issues):,} open issues to fix",
                 freq="daily")


# ---------------------------------------------------------------- output

def write(slug_: str, title: str, desc: str, url: str, body: str, en: dict, avail: list[str], ld: dict, prio: str, llms_line: str,
          freq: str = "weekly") -> dict:
    html = shell(title, desc, url, 2, body, en, avail, ld).replace("</body>", '<script src="../../assets/views.js" defer></script></body>')
    d = OUT / "en" / slug_
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(html, "utf-8")
    (d / "index.md").write_text(f"# {title}\n\nURL: {url} · Language: en\n\n{html_to_text(html)}\n", "utf-8")
    return {"page": {"loc": url, "lastmod": dt.date.today().isoformat(), "priority": prio, "freq": freq}, "llms": llms_line}


def build_views(en: dict, avail: list[str], modified: str) -> list[dict]:
    """Build the three views; returns [{page: sitemap entry, llms: llms.txt line}]."""
    tx = taxonomy()
    cidx = catalogue_index()
    stake, names = build_stakeholders()
    out = []
    sw = None
    try:
        sw = build_software(tx, cidx, names)
        out.append(software_view(sw, en, avail, modified, cidx, tx))
    except Exception as ex:  # a malformed in-progress dataset must not break the site build
        import traceback
        traceback.print_exc()
        print(f"software view skipped: {ex}")
    out.append(stakeholders_view(stake, en, avail, modified, tx))
    out.append(health_view(en, avail, modified, stake, sw, cidx))
    try:
        from catalogue_health import catalogue_health_view
        ch = catalogue_health_view(en, avail, modified)
        out += ch if isinstance(ch, list) else [ch]
    except Exception as ex:  # an in-progress audit file must not break the site build
        import traceback
        traceback.print_exc()
        print(f"catalogue health view skipped: {ex}")
    try:
        from eu_oss import eu_oss_view
        out += eu_oss_view(en, avail, modified)
    except Exception as ex:  # an in-progress coverage file must not break the site build
        import traceback
        traceback.print_exc()
        print(f"EU OSS view skipped: {ex}")
    return out
