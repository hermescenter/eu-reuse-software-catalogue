#!/usr/bin/env python3
"""OpenTechHub coverage analysis (#31).

Reads a local, non-committed copy of the OpenTechHub hub pages (text-and-data
mining for analysis, Art. 4 Directive 2019/790; no licence is published, so no
OpenTechHub content is written into the repository) and matches each listed
alternative to our software records with the SOFTWARE-IDENTITY.md rules:
  1. normalised repo URL, 2. homepage host (only if unique in our data),
  3. name -> candidate only, never merged.

Outputs
  --public  mapping/opentechhub/coverage.json : aggregate numbers only
  --private <dir>/matches.jsonl                 : per-item matches, stays outside git

Usage: python3 -I mapping/opentechhub/analyse.py [cache_dir] [--date YYYY-MM-DD]   (default ~/.cache/eu-reuse-oth)
<cache_dir> holds hub_index.json and detail/<slug>.html.
"""
import collections
import datetime
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
CROSSWALK = ROOT / "mapping/taxonomy/crosswalk-opentechhub.json"
SOFTWARE = ROOT / "mapping/software/software.jsonl"
OUT = ROOT / "mapping/opentechhub/coverage.json"
REUSE = ROOT / "mapping/data/url-review-software.jsonl"

# Hosts that are forges or generic: a homepage on them identifies nothing.
GENERIC_HOSTS = {"github.com", "gitlab.com", "codeberg.org", "bitbucket.org", "sourceforge.net",
                 "github.io", "readthedocs.io", "gitee.com", "framagit.org"}
EU_EEA = {"Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Czech Republic", "Denmark",
          "Estonia", "Finland", "France", "Germany", "Greece", "Hungary", "Ireland", "Italy", "Latvia",
          "Lithuania", "Luxembourg", "Malta", "Netherlands", "Poland", "Portugal", "Romania", "Slovakia",
          "Slovenia", "Spain", "Sweden", "Iceland", "Liechtenstein", "Norway"}


def norm_repo(url):
    if not url:
        return None
    u = url.strip().lower()
    u = re.sub(r"\?.*$", "", u)
    u = re.sub(r"^https?://(www\.)?", "", u).rstrip("/")
    u = re.sub(r"\.git$", "", u)
    parts = u.split("/")
    if len(parts) < 3:  # host/org only: not a repo
        return None
    return "/".join(parts[:3])


def host(url):
    if not url:
        return None
    h = urlsplit(url if "://" in url else "https://" + url).hostname or ""
    h = h.lower().removeprefix("www.")
    return h or None


def norm_name(s):
    return re.sub(r"[^a-z0-9]", "", (s or "").lower())


def field(block, label):
    m = re.search(r"<li><strong>" + re.escape(label) + r":</strong>(.*?)</li>", block, re.S)
    return m.group(1) if m else None


def first_href(fragment):
    m = re.search(r'href="([^"]+)"', fragment or "")
    return re.sub(r"[?&]ref=opentechhub\.io", "", m.group(1)) if m else None


def text(fragment):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragment or ""))).strip()


def section(page, title_part):
    m = re.search(r"<h3[^>]*>[^<]*" + re.escape(title_part) + r"[^<]*</h3>\s*<ul>(.*?)</ul>", page, re.S)
    return m.group(1) if m else ""


def parse_detail(page):
    src = field(page, "Source")
    off = field(page, "Official")
    lic = field(page, "License")
    jur = text(field(page, "Jurisdiction"))
    m = re.match(r"([^(\U0001F1E6-\U0001F1FF]+)", jur or "")
    country = re.sub(r"[^A-Za-z .-]", "", m.group(1)).strip() or None if m else None
    incumbents = [text(x) for x in re.findall(r"<li><strong>([^<]+?):</strong>", section(page, "Proprietary Incumbents"))]
    return {
        "repo": first_href(src), "homepage": first_href(off),
        "licence": text(re.sub(r"\(.*", "", text(lic))) if lic else None,
        "country": country, "incumbents": incumbents,
    }


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    date = sys.argv[sys.argv.index("--date") + 1] if "--date" in sys.argv else datetime.date.today().isoformat()
    args = [a for a in args if a != date]
    cache = Path(args[0] if args else "~/.cache/eu-reuse-oth").expanduser()
    index = json.load(open(cache / "hub_index.json"))
    xw = json.load(open(CROSSWALK))["categories"]

    by_repo, by_host, by_name = {}, collections.defaultdict(set), collections.defaultdict(set)
    sw = {}
    for line in open(SOFTWARE):
        r = json.loads(line)
        sw[r["sw_id"]] = r
        nr = norm_repo(r.get("upstream_repo"))
        if nr:
            by_repo.setdefault(nr, r["sw_id"])
        h = host(r.get("homepage"))
        if h and h not in GENERIC_HOSTS and not any(h.endswith("." + g) for g in GENERIC_HOSTS):
            by_host[h].add(r["sw_id"])
        by_name[norm_name(r.get("canonical_name"))].add(r["sw_id"])

    matches, missing_pages = [], []
    for it in index:
        p = cache / "detail" / f"{it['slug']}.html"
        if not p.exists():
            missing_pages.append(it["slug"])
            continue
        d = parse_detail(p.read_text(errors="replace"))
        sid, method = None, None
        nr = norm_repo(d["repo"])
        if nr and nr in by_repo:
            sid, method = by_repo[nr], "repo-url"
        elif host(d["homepage"]) in by_host and len(by_host[host(d["homepage"])]) == 1:
            cand = next(iter(by_host[host(d["homepage"])]))
            ours = norm_repo(sw[cand].get("upstream_repo"))
            # same homepage but a different repo (e.g. a public body's deployment repo) is not "same"
            if not ours or not nr or ours.split("/")[1] == nr.split("/")[1] or ours.split("/")[2] == nr.split("/")[2]:
                sid, method = cand, "homepage-host"
        cands = sorted(by_name.get(norm_name(it["name"]), set()) - ({sid} if sid else set()))
        matches.append({**it, **d, "sw_id": sid, "method": method,
                        "name_candidates": cands[:5] if not sid else [],
                        "url": f"https://www.opentechhub.io/{it['slug']}/"})

    reuse = collections.defaultdict(set)  # repo key -> countries of public-sector reusers (#21)
    if REUSE.exists():
        for line in open(REUSE):
            r = json.loads(line)
            if r.get("reusers") and r.get("repo_key"):
                reuse[norm_repo(r["repo_key"])].add(r.get("country") or "?")
    for m in matches:
        keys = {norm_repo(m["repo"]), norm_repo((sw.get(m["sw_id"]) or {}).get("upstream_repo"))} - {None}
        m["reuse_countries"] = sorted(set().union(*(reuse.get(k, set()) for k in keys)))

    n = len(matches)
    matched = [m for m in matches if m["sw_id"]]
    cat_cov = collections.Counter()
    cat_tot = collections.Counter()
    for m in matches:
        for c in m["cats"]:
            cat_tot[c] += 1
            cat_cov[c] += bool(m["sw_id"])
    pub_matched = [sw[m["sw_id"]] for m in matched]
    with_public_body = [r for r in pub_matched if r.get("maintainers")]
    multi_cat = [r for r in pub_matched if r.get("n_catalogues", 0) >= 2]
    # ours in theirs: our software listed in >=3 public catalogues (widely reused public-sector software)
    ours_wide = [r for r in sw.values() if r.get("n_catalogues", 0) >= 3]
    ours_wide_in = {m["sw_id"] for m in matched} & {r["sw_id"] for r in ours_wide}
    countries = collections.Counter(m["country"] or "unknown" for m in matches)
    incumbents = collections.Counter(i for m in matches for i in m["incumbents"])
    summary = {
        "issue": "hermescenter/eu-reuse-software-catalogue#31",
        "source": "https://www.opentechhub.io/hub/",
        "date": date,
        "method": "polite crawl (>=7 s/request) of hub + alternative pages, kept outside git (TDM for analysis, Art. 4 Directive 2019/790); matching per mapping/SOFTWARE-IDENTITY.md (repo URL, then unique homepage host; names only as candidates)",
        "licence_status": "no licence, terms or API published by OpenTechHub on the date above: only aggregate numbers are kept here",
        "theirs": {
            "alternatives": len(index), "pages_read": n, "pages_unreadable": len(missing_pages),
            "categories": len(cat_tot), "with_source_repo": sum(1 for m in matches if m["repo"]),
            "with_named_proprietary_incumbent": sum(1 for m in matches if m["incumbents"]),
            "distinct_proprietary_incumbents": len(incumbents),
            "vendor_jurisdiction_eu_eea": sum(v for k, v in countries.items() if k in EU_EEA),
            "vendor_jurisdiction_us": countries.get("United States", 0) + countries.get("USA", 0),
            "vendor_jurisdiction_other_or_unknown": sum(v for k, v in countries.items() if k not in EU_EEA and k not in ("United States", "USA")),
            "service_providers": len(set(re.findall(r'href="/service-providers/([^"/]+)/"', (cache / "raw/sp_1").read_text()))) if (cache / "raw/sp_1").exists() else None,
        },
        "theirs_in_ours": {
            "matched": len(matched), "share": round(len(matched) / n, 3) if n else None,
            "by_method": dict(collections.Counter(m["method"] for m in matched)),
            "unmatched_with_same_name_record_unadjudicated": sum(1 for m in matches if not m["sw_id"] and m["name_candidates"]),
            "matched_listed_in_2plus_public_catalogues": len(multi_cat),
            "matched_with_public_body_maintainer_or_publisher": len(with_public_body),
            "matched_by_catalogue_country": dict(collections.Counter(k for r in pub_matched for k in r.get("countries") or []).most_common()),
            "matched_by_catalogue": dict(collections.Counter(k for r in pub_matched for k in r.get("catalogues") or []).most_common()),
            "with_public_sector_reuse_evidence": sum(1 for m in matches if m["reuse_countries"]),
        },
        "ours_in_theirs": {
            "our_software_records": len(sw),
            "our_software_in_3plus_catalogues": len(ours_wide),
            "of_which_on_opentechhub": len(ours_wide_in),
        },
        "by_category": {c: {"listed": cat_tot[c], "in_ours": cat_cov[c], "taxonomy": xw.get(c, {}).get("taxonomy")}
                        for c in sorted(cat_tot)},
    }
    OUT.write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
    with open(cache / "matches.jsonl", "w") as f:
        for m in matches:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    print(json.dumps({k: v for k, v in summary.items() if k != "by_category"}, indent=1))


if __name__ == "__main__":
    main()
