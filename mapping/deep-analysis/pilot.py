#!/usr/bin/env python3
"""Deep-analysis pilot (#35): clone a small sample of published software and
measure, offline, what a full mirror would let us know.

Standard library only. One file, five commands:

  sample     (main server, in the repo)  draw the deterministic sample
  setup      (analysis host)             download and verify the tools
  run        (analysis host)             clone + analyse, resumable
  vulns      (analysis host)             one merged SBOM -> grype once (aggregate only)
  summarise  (analysis host)             public per-repo rows + aggregates

Privacy and safety rules built into the code:
  * commit e-mail addresses are read from a pipe, reduced to a domain CLASS in
    memory and never written anywhere (no names, no addresses, no domains);
  * vulnerabilities are matched on ONE merged SBOM of the whole sample, so a
    per-repository figure never exists; only counts by severity are published;
  * read-only, anonymous clones; >= 5 s between two operations on one host;
    at most 2 workers; every external command has a timeout.

See README.md in this directory for the method and the results.
"""
import argparse
import collections
import concurrent.futures
import datetime
import hashlib
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL_NOTE = "no LLM: deterministic code (driver drafted with claude-fable-5-2, 2026-12-27)"
METHOD = "deep-analysis-pilot-v1"

TOOLS = {
    "syft": {
        "version": "1.58.0",
        "url": "https://github.com/anchore/syft/releases/download/v1.58.0/syft_1.58.0_linux_amd64.tar.gz",
        "sums": "https://github.com/anchore/syft/releases/download/v1.58.0/syft_1.58.0_checksums.txt",
    },
    "grype": {
        "version": "0.124.0",
        "url": "https://github.com/anchore/grype/releases/download/v0.124.0/grype_0.124.0_linux_amd64.tar.gz",
        "sums": "https://github.com/anchore/grype/releases/download/v0.124.0/grype_0.124.0_checksums.txt",
    },
    "scc": {
        "version": "4.1.0",
        "url": "https://github.com/boyter/scc/releases/download/v4.1.0/scc_Linux_x86_64.tar.gz",
        "sums": "https://github.com/boyter/scc/releases/download/v4.1.0/checksums.txt",
    },
}

MAX_REPO_MB = 100          # skip larger repositories in the pilot
DISK_CAP_GB = 15           # hard cap of the whole work directory
HOST_GAP_S = 5.0           # politeness gap per host
CLONE_TIMEOUT = 600
UA = "eu-reuse-catalogue-deep-analysis-pilot (read-only research; github.com/hermescenter/eu-reuse-software-catalogue)"

# --------------------------------------------------------------------------
# sample
# --------------------------------------------------------------------------

EXTRA_GITLAB_HOSTS = {"code.europa.eu", "koodivaramu.eesti.ee", "forgemia.inra.fr",
                      "forge.apps.education.fr", "gite.lirmm.fr"}


def forge_kind(host):
    if host == "github.com":
        return "github"
    if "gitlab" in host or host in EXTRA_GITLAB_HOSTS:
        return "gitlab"
    return None


def eligible(rec):
    if rec.get("status") not in ("active", "maintained-by-community"):
        return None
    url = rec.get("upstream_repo") or ""
    p = urllib.parse.urlparse(url)
    if p.scheme != "https" or not forge_kind(p.netloc.lower()):
        return None
    parts = [x for x in p.path.split("/") if x]
    if len(parts) < 2 or (p.netloc.lower() == "github.com" and len(parts) != 2):
        return None
    h = rec.get("repo_health") or {}
    if h.get("result") != "ok" or h.get("archived"):
        return None
    return p.netloc.lower()


def cmd_sample(a):
    src = os.path.join(HERE, "..", "software", "software.jsonl")
    pool = collections.defaultdict(list)
    n_active = n_elig = 0
    hosts = collections.Counter()
    for line in open(src, encoding="utf-8"):
        rec = json.loads(line)
        if rec.get("status") in ("active", "maintained-by-community"):
            n_active += 1
        host = eligible(rec)
        if not host:
            continue
        n_elig += 1
        hosts[host] += 1
        country = (rec.get("countries") or ["--"])[0]
        key = hashlib.sha256(("%s:%s" % (a.seed, rec["sw_id"])).encode()).hexdigest()
        pool[country].append((key, host, rec))
    for c in pool:
        pool[c].sort(key=lambda t: t[0])
    order = sorted(pool, key=lambda c: hashlib.sha256(("%s:%s" % (a.seed, c)).encode()).hexdigest())
    per_host = collections.Counter()
    per_cat = collections.Counter()
    per_country = collections.Counter()
    picked = []
    idx = {c: 0 for c in order}
    progress = True
    while len(picked) < a.n and progress:
        progress = False
        for c in order:
            if len(picked) >= a.n:
                break
            while idx[c] < len(pool[c]):
                _, host, rec = pool[c][idx[c]]
                idx[c] += 1
                cat = (rec.get("primary_listing_id") or ":").split(":")[0]
                cap = a.github_cap if host == "github.com" else a.host_cap
                if per_host[host] >= cap or per_cat[cat] >= a.catalogue_cap or per_country[c] >= a.country_cap:
                    continue
                per_host[host] += 1
                per_cat[cat] += 1
                per_country[c] += 1
                picked.append({
                    "sw_id": rec["sw_id"], "canonical_name": rec["canonical_name"],
                    "upstream_repo": rec["upstream_repo"], "host": host,
                    "forge": forge_kind(host), "country": c, "primary_catalogue": cat,
                    "catalogues": rec.get("catalogues") or [],
                    "declared_licence_spdx": rec.get("licence_spdx") or [],
                    "status": rec["status"],
                })
                progress = True
                break
    out = os.path.join(HERE, "pilot-sample.jsonl")
    with open(out, "w", encoding="utf-8") as f:
        for r in picked:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    pop = {
        "date": a.date, "seed": a.seed, "method": METHOD, "generated_by": MODEL_NOTE,
        "source": "mapping/software/software.jsonl",
        "active_records": n_active, "eligible_records": n_elig,
        "eligibility": "status active or maintained-by-community; https upstream_repo on github.com or a GitLab host; repo_health ok; not archived",
        "eligible_by_host_top": hosts.most_common(15), "eligible_hosts": len(hosts),
        "sample_size": len(picked),
        "sample_by_country": dict(sorted(per_country.items())),
        "sample_by_host": dict(per_host.most_common()),
        "sample_by_primary_catalogue": dict(per_cat.most_common()),
        "caps": {"github": a.github_cap, "other_host": a.host_cap, "catalogue": a.catalogue_cap, "country": a.country_cap},
    }
    json.dump(pop, open(os.path.join(HERE, "pilot-population.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(pop, indent=1, ensure_ascii=False))


# --------------------------------------------------------------------------
# helpers (analysis host)
# --------------------------------------------------------------------------

_host_locks = collections.defaultdict(threading.Lock)
_host_last = {}
_meta_lock = threading.Lock()


class polite:
    """Serialise operations per host and keep HOST_GAP_S between them."""

    def __init__(self, host):
        self.host = host

    def __enter__(self):
        with _meta_lock:
            lock = _host_locks[self.host]
        lock.acquire()
        wait = HOST_GAP_S - (time.time() - _host_last.get(self.host, 0))
        if wait > 0:
            time.sleep(wait)

    def __exit__(self, *exc):
        _host_last[self.host] = time.time()
        _host_locks[self.host].release()


def run(cmd, timeout, cwd=None, env=None):
    e = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="/bin/true", LC_ALL="C",
             SYFT_CHECK_FOR_APP_UPDATE="false", GRYPE_CHECK_FOR_APP_UPDATE="false")
    e.update(env or {})
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=cwd, env=e, timeout=timeout, capture_output=True)
        return p.returncode, p.stdout, p.stderr.decode("utf-8", "replace")[-600:], round(time.time() - t0, 1)
    except subprocess.TimeoutExpired:
        return 124, b"", "timeout after %ss" % timeout, round(time.time() - t0, 1)


def du_mb(path):
    total = 0
    for root, dirs, files in os.walk(path):
        for fn in files:
            try:
                total += os.lstat(os.path.join(root, fn)).st_blocks * 512
            except OSError:
                pass
    return round(total / 1e6, 2)


def fetch(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


# --------------------------------------------------------------------------
# setup
# --------------------------------------------------------------------------

def cmd_setup(a):
    work = os.path.abspath(a.work)
    bindir = os.path.join(work, "bin")
    dl = os.path.join(work, "dl")
    os.makedirs(bindir, exist_ok=True)
    os.makedirs(dl, exist_ok=True)
    for name, t in TOOLS.items():
        dest = os.path.join(bindir, name)
        if os.path.exists(dest):
            print(name, "already installed")
            continue
        fn = t["url"].rsplit("/", 1)[1]
        blob = fetch(t["url"], 300)
        time.sleep(HOST_GAP_S)
        sums = fetch(t["sums"]).decode()
        time.sleep(HOST_GAP_S)
        digest = hashlib.sha256(blob).hexdigest()
        if not any(l.split()[0] == digest and l.split()[-1].lstrip("*") == fn for l in sums.splitlines() if l.strip()):
            sys.exit("checksum mismatch for %s" % fn)
        tgz = os.path.join(dl, fn)
        open(tgz, "wb").write(blob)
        sub = os.path.join(dl, name + "-x")
        os.makedirs(sub, exist_ok=True)
        subprocess.check_call(["tar", "-xzf", tgz, "-C", sub, name])
        shutil.move(os.path.join(sub, name), dest)
        os.chmod(dest, 0o755)
        print(name, t["version"], "sha256 ok", digest[:16])
    env = {"GRYPE_DB_CACHE_DIR": os.path.join(work, "grype-db")}
    rc, out, err, s = run([os.path.join(bindir, "grype"), "db", "update"], 1200, env=env)
    print("grype db update rc=%s %ss %s" % (rc, s, err[-200:]))
    rc, out, err, s = run([os.path.join(bindir, "grype"), "db", "status", "-o", "json"], 60, env=env)
    open(os.path.join(work, "grype-db-status.json"), "wb").write(out)
    print(out.decode()[:600])


# --------------------------------------------------------------------------
# measures
# --------------------------------------------------------------------------

SKIP_DIRS = {".git", "node_modules", "vendor", "bower_components", ".venv", "venv", "dist", "build", "target", "third_party"}
LICENCE_FILE_RE = re.compile(r"^(licen[sc]e|copying|unlicense|lizenz|licenza|eupl)([-._].*)?$", re.I)
SPDX_RE = re.compile(rb"SPDX-License-Identifier:\s*\(?([A-Za-z0-9.+\-]+(?:\s+(?:OR|AND|WITH)\s+[A-Za-z0-9.+\-]+)*)")


def identify_licence_text(text):
    """Keyword fingerprint of the common licence texts -> SPDX id (or None)."""
    t = re.sub(r"\s+", " ", text.lower())
    head = t[:1500]

    def ver(s, table, default):
        for needle, spdx in table:
            if needle in s:
                return spdx
        return default

    if "affero general public license" in head:
        return "AGPL-3.0"
    if "lesser general public license" in head or "library general public license" in head:
        return ver(head, [("version 3", "LGPL-3.0"), ("version 2.1", "LGPL-2.1"), ("version 2", "LGPL-2.0")], "LGPL-3.0")
    if "gnu general public license" in head:
        return ver(head, [("version 3", "GPL-3.0"), ("version 2", "GPL-2.0"), ("version 1", "GPL-1.0")], "GPL-3.0")
    if "european union public licence" in t or "licence publique de l'union européenne" in t \
            or "licenza pubblica dell'unione europea" in t or "open-source-lizenz für die europäische union" in t \
            or re.search(r"\beupl\b", head):
        if re.search(r"v\. ?1\.2|eupl[ -]?v?\.? ?1\.2|version 1\.2", t):
            return "EUPL-1.2"
        if re.search(r"v\. ?1\.1|eupl[ -]?v?\.? ?1\.1|version 1\.1", t):
            return "EUPL-1.1"
        return "EUPL-1.2"
    if "apache license" in head and "version 2.0" in head:
        return "Apache-2.0"
    if "mozilla public license" in head:
        return "MPL-2.0" if "2.0" in head else "MPL-1.1"
    if "eclipse public license" in head:
        return "EPL-2.0" if ("2.0" in head or "v 2" in head) else "EPL-1.0"
    if "cecill-b" in head:
        return "CECILL-B"
    if "cecill-c" in head:
        return "CECILL-C"
    if "cecill" in head:
        return ver(head, [("2.1", "CECILL-2.1"), ("version 2", "CECILL-2.0")], "CECILL-2.1")
    if "cc0 1.0 universal" in head or "creative commons zero" in head:
        return "CC0-1.0"
    if "attribution-sharealike 4.0" in head:
        return "CC-BY-SA-4.0"
    if "attribution-noncommercial" in head:
        return "CC-BY-NC-family"
    if "attribution 4.0 international" in head:
        return "CC-BY-4.0"
    if "free and unencumbered software released into the public domain" in t:
        return "Unlicense"
    if "boost software license" in head:
        return "BSL-1.0"
    if "open government licence" in head:
        return "OGL-UK-3.0"
    if "licence ouverte" in head or "open licence 2.0" in head:
        return "etalab-2.0"
    if "permission is hereby granted, free of charge" in t and "the software is provided \"as is\"" in t.replace("“", '"').replace("”", '"'):
        return "MIT"
    if "permission to use, copy, modify, and/or distribute this software for any purpose" in t:
        return "ISC"
    if "redistribution and use in source and binary forms" in t:
        return "BSD-3-Clause" if "neither the name" in t else "BSD-2-Clause"
    if "do what the fuck you want to public license" in t:
        return "WTFPL"
    return None


def fam(spdx):
    """Licence family for comparison: drop -only / -or-later / + suffixes."""
    s = re.sub(r"(-only|-or-later|\+)$", "", spdx.strip().rstrip("-"), flags=re.I)
    return s.upper()


def licence_verdict(declared, basis, any_file):
    dfam = {fam(x) for x in declared if fam(x)}
    bfam = {fam(x) for x in basis}
    if dfam and bfam:
        return "match" if dfam & bfam else "mismatch"
    if bfam:
        return "found-but-not-declared"
    if dfam:
        return "declared-file-unidentified" if any_file else "declared-but-not-found"
    return "undeclared-file-unidentified" if any_file else "no-licence-anywhere"


def walk(root, max_depth=None):
    for d, dirs, files in os.walk(root):
        rel = os.path.relpath(d, root)
        depth = 0 if rel == "." else rel.count(os.sep) + 1
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        if max_depth is not None and depth >= max_depth:
            dirs[:] = []
        yield d, rel, depth, dirs, files


def measure_licences(root, declared):
    files_found = []
    ids = collections.Counter()
    unidentified = 0
    reuse_ids = []
    for d, rel, depth, dirs, files in walk(root, 2):
        if os.path.basename(d) == "LICENSES" and depth <= 1:
            for fn in files:
                reuse_ids.append(re.sub(r"\.(txt|md)$", "", fn))
            continue
        for fn in files:
            if LICENCE_FILE_RE.match(fn):
                p = os.path.join(d, fn)
                try:
                    if os.path.islink(p) and not os.path.exists(p):
                        continue
                    text = open(p, "rb").read(200000).decode("utf-8", "replace")
                except OSError:
                    continue
                lid = identify_licence_text(text)
                files_found.append({"path": os.path.normpath(os.path.join(rel, fn)), "depth": depth, "id": lid})
                if lid:
                    ids[lid] += 1
                else:
                    unidentified += 1
    headers = collections.Counter()
    scanned = with_header = 0
    for d, rel, depth, dirs, files in walk(root):
        for fn in files:
            if scanned >= 30000:
                break
            p = os.path.join(d, fn)
            try:
                if os.path.islink(p) or os.path.getsize(p) > 1_000_000:
                    continue
                head = open(p, "rb").read(4096)
            except OSError:
                continue
            if b"\0" in head:
                continue
            scanned += 1
            m = SPDX_RE.search(head)
            if m:
                with_header += 1
                headers[m.group(1).decode("ascii", "replace")] += 1
    root_ids = sorted({f["id"] for f in files_found if f["id"] and f["depth"] == 0})
    all_ids = sorted(set(ids) | set(reuse_ids))
    basis = root_ids or all_ids
    basis_kind = "licence-files" if basis else None
    if not basis and headers:
        basis = sorted({x for h in headers for x in re.split(r"\s+(?:OR|AND|WITH)\s+", h)})
        basis_kind = "spdx-headers"
    verdict = licence_verdict(declared, basis, bool(files_found))
    return {
        "declared": declared, "licence_files": len(files_found),
        "licence_files_root": sum(1 for f in files_found if f["depth"] == 0),
        "licence_files_unidentified": unidentified,
        "detected_in_files": all_ids, "detected_root": root_ids,
        "reuse_licenses_dir": bool(reuse_ids),
        "spdx_headers": {"text_files_scanned": scanned, "files_with_header": with_header,
                         "share": round(with_header / scanned, 4) if scanned else None,
                         "ids": dict(headers.most_common(8))},
        "compared_on": basis_kind, "verdict": verdict, "mismatch": verdict == "mismatch",
    }


CI_FILES = [".gitlab-ci.yml", "Jenkinsfile", ".travis.yml", "azure-pipelines.yml", ".drone.yml",
            ".woodpecker.yml", "bitbucket-pipelines.yml", ".circleci", ".woodpecker", ".forgejo", ".gitea"]
TEST_DIRS = {"test", "tests", "spec", "specs", "__tests__", "e2e", "cypress", "testing", "unittests"}


def measure_practice(root):
    top = os.listdir(root)
    low = {x.lower(): x for x in top}

    def has(prefixes):
        return any(k.startswith(p) for k in low for p in prefixes)

    gh = os.path.join(root, ".github")
    workflows = os.path.join(gh, "workflows")
    n_wf = len([x for x in os.listdir(workflows) if x.endswith((".yml", ".yaml"))]) if os.path.isdir(workflows) else 0
    ci = sorted(([".github/workflows"] if n_wf else []) + [x for x in CI_FILES if x in top])
    tests = False
    test_files = 0
    docker = helm = ansible = openapi = False
    for d, rel, depth, dirs, files in walk(root, 4):
        if any(x.lower() in TEST_DIRS for x in dirs) or rel.replace(os.sep, "/").endswith("src/test"):
            tests = True
        for fn in files:
            l = fn.lower()
            if re.search(r"(^test_.*\.py$|_test\.(go|py|rb)$|\.(test|spec)\.[jt]sx?$|tests?\.(java|php|cs|kt)$)", l):
                test_files += 1
            if l.startswith("dockerfile") or l.startswith("docker-compose") or l in ("compose.yml", "compose.yaml", "containerfile"):
                docker = True
            if fn == "Chart.yaml":
                helm = True
            if l in ("ansible.cfg", "playbook.yml", "site.yml") or "ansible" in rel.lower():
                ansible = True
            if re.match(r"(openapi|swagger)[\w.-]*\.(ya?ml|json)$", l):
                openapi = True
    sec = any(os.path.exists(os.path.join(root, p)) for p in
              ("SECURITY.md", "security.md", ".github/SECURITY.md", "docs/SECURITY.md", "SECURITY.rst", "SECURITY.txt", "SECURITY"))
    return {
        "readme": has(["readme"]), "licence_file": any(LICENCE_FILE_RE.match(x) for x in top) or "LICENSES" in top,
        "contributing": has(["contributing"]) or os.path.exists(os.path.join(gh, "CONTRIBUTING.md")),
        "code_of_conduct": has(["code_of_conduct", "code-of-conduct"]) or os.path.exists(os.path.join(gh, "CODE_OF_CONDUCT.md")),
        "changelog": has(["changelog", "changes", "history", "news", "release"]),
        "security_policy": sec,
        "ci": bool(ci), "ci_systems": ci, "github_workflows": n_wf,
        "tests_dir": tests, "test_files": test_files, "tests": tests or test_files > 0,
        "publiccode_yml": any(x in top for x in ("publiccode.yml", "publiccode.yaml")),
        "codemeta_or_citation": any(x in top for x in ("codemeta.json", "CITATION.cff")),
        "dockerfile_or_compose": docker, "helm_chart": helm, "ansible": ansible, "openapi_file": openapi,
        "dependabot_or_renovate": os.path.exists(os.path.join(gh, "dependabot.yml")) or os.path.exists(os.path.join(gh, "dependabot.yaml"))
        or any(x in top for x in ("renovate.json", ".renovaterc", ".renovaterc.json", "renovate.json5")),
    }


def measure_stack(root, bindir):
    rc, out, err, s = run([os.path.join(bindir, "scc"), "--format", "json", "--no-cocomo", root], 180)
    if rc != 0:
        return {"error": "scc rc=%s %s" % (rc, err[-200:]), "seconds": s}
    try:
        data = json.loads(out)
    except ValueError:
        return {"error": "scc output not json", "seconds": s}
    langs = sorted(data, key=lambda x: -x.get("Code", 0))
    total = sum(x.get("Code", 0) for x in langs)
    markup = {"JSON", "YAML", "Markdown", "XML", "SVG", "Plain Text", "CSV", "License", "gitignore", "TOML", "INI", "Properties File", "ReStructuredText", "AsciiDoc", "HTML", "CSS", "Docker ignore", "Jupyter"}
    prog = [x for x in langs if x["Name"] not in markup]
    return {
        "tool": "scc " + TOOLS["scc"]["version"], "seconds": s,
        "files": sum(x.get("Count", 0) for x in langs), "code_lines": total,
        "languages": len(langs),
        "top": [{"language": x["Name"], "code": x["Code"], "share": round(x["Code"] / total, 3) if total else 0} for x in langs[:6]],
        "main_programming_language": prog[0]["Name"] if prog and prog[0].get("Code") else None,
    }


def measure_sbom(root, bindir, sbom_path):
    rc, out, err, s = run([os.path.join(bindir, "syft"), "dir:" + root, "-q", "-o", "cyclonedx-json=" + sbom_path], 900)
    if rc != 0 or not os.path.exists(sbom_path):
        return {"error": "syft rc=%s %s" % (rc, err[-200:]), "seconds": s}, []
    try:
        comps = json.load(open(sbom_path)).get("components") or []
    except ValueError:
        return {"error": "sbom not json", "seconds": s}, []
    eco = collections.Counter()
    names = set()
    for c in comps:
        if c.get("type") in ("file", "operating-system"):
            continue
        purl = c.get("purl") or ""
        m = re.match(r"pkg:([^/]+)/([^@?#]+)", purl)
        e = m.group(1) if m else "unknown"
        eco[e] += 1
        if m:
            names.add("pkg:%s/%s" % (e, urllib.parse.unquote(m.group(2)).lower()))
    return {
        "tool": "syft " + TOOLS["syft"]["version"], "format": "CycloneDX JSON", "seconds": s,
        "components": sum(eco.values()), "distinct_packages": len(names),
        "ecosystems": dict(eco.most_common(6)),
        "sbom_kb": round(os.path.getsize(sbom_path) / 1000, 1),
    }, sorted(names)


def cmd_vulns(a):
    """Merge the components of every SBOM of the sample into ONE anonymous SBOM
    (deduplicated by purl, no link back to a repository) and match it once.
    By construction no per-repository vulnerability figure exists anywhere."""
    work = os.path.abspath(a.work)
    items = [json.loads(l) for l in open(a.sample, encoding="utf-8")]
    comps = {}
    n_sboms = uses = 0
    for it in items:
        p = os.path.join(work, "sboms", it["sw_id"] + ".cdx.json")
        if not os.path.exists(p):
            continue
        n_sboms += 1
        for c in json.load(open(p)).get("components") or []:
            if c.get("type") in ("file", "operating-system") or not c.get("purl"):
                continue
            uses += 1
            c = {k: v for k, v in c.items() if k in ("type", "name", "version", "purl", "cpe", "group", "properties")}
            c["bom-ref"] = hashlib.sha1(c["purl"].encode()).hexdigest()
            comps.setdefault(c["purl"], c)
    merged = os.path.join(work, "private", "merged-sample.cdx.json")
    json.dump({"bomFormat": "CycloneDX", "specVersion": "1.5", "version": 1,
               "metadata": {"component": {"type": "application", "name": "merged-sample"}},
               "components": list(comps.values())}, open(merged, "w"))
    v = measure_vulns(merged, os.path.join(work, "bin"), work)
    v.update({"sboms_merged": n_sboms, "component_uses": uses, "distinct_package_versions": len(comps), "date": a.date})
    json.dump(v, open(os.path.join(work, "private", "vuln-aggregate.json"), "w"), indent=1)
    print(json.dumps(v, indent=1))


def measure_vulns(sbom_path, bindir, work):
    """Runs on the merged SBOM only."""
    rc, out, err, s = run([os.path.join(bindir, "grype"), "sbom:" + sbom_path, "-q", "-o", "json"], 1800,
                          env={"GRYPE_DB_CACHE_DIR": os.path.join(work, "grype-db"), "GRYPE_DB_AUTO_UPDATE": "false"})
    if rc != 0:
        return {"error": "grype rc=%s %s" % (rc, err[-200:]), "seconds": s}
    try:
        matches = json.loads(out).get("matches") or []
    except ValueError:
        return {"error": "grype output not json", "seconds": s}
    seen = set()
    sev = collections.Counter()
    fix = collections.Counter()
    for m in matches:
        v = m.get("vulnerability") or {}
        key = (v.get("id"), (m.get("artifact") or {}).get("purl"))
        if key in seen:
            continue
        seen.add(key)
        sev[(v.get("severity") or "Unknown").lower()] += 1
        fix[((v.get("fix") or {}).get("state") or "unknown")] += 1
    return {"tool": "grype " + TOOLS["grype"]["version"], "seconds": s, "matches": len(seen),
            "by_severity": dict(sev), "by_fix_state": dict(fix)}


FREE_MAIL = set("""gmail.com googlemail.com hotmail.com hotmail.fr hotmail.it hotmail.de hotmail.co.uk outlook.com outlook.fr
outlook.de outlook.it live.com live.fr live.it live.nl msn.com yahoo.com yahoo.fr yahoo.it yahoo.de yahoo.es yahoo.co.uk
ymail.com icloud.com me.com mac.com protonmail.com protonmail.ch proton.me pm.me gmx.de gmx.net gmx.com gmx.at gmx.ch
gmx.fr web.de mail.ru yandex.ru yandex.com free.fr orange.fr laposte.net wanadoo.fr sfr.fr neuf.fr bbox.fr libero.it
tiscali.it alice.it virgilio.it tin.it posteo.de posteo.net tutanota.com tutanota.de tuta.io tutamail.com hey.com
fastmail.com fastmail.fm aol.com qq.com 163.com 126.com t-online.de freenet.de seznam.cz centrum.cz wp.pl o2.pl
interia.pl onet.pl mailbox.org riseup.net disroot.org abv.bg mail.bg inbox.lv mail.ee hot.ee telenet.be skynet.be
ziggo.nl xs4all.nl kpnmail.nl home.nl hetnet.nl sapo.pt mail.com email.com zoho.com duck.com mailo.com murena.io
naver.com foxmail.com sina.com rediffmail.com bluewin.ch hispeed.ch""".split())

PUBLIC_RE = re.compile(r"""(
 (^|\.)gov(\.[a-z]{2})?$ | (^|\.)gouv\.[a-z]{2,3}$ | (^|\.)gob\.[a-z]{2}$ | (^|\.)govt\.[a-z]{2}$ | (^|\.)gv\.at$ |
 (^|\.)europa\.eu$ | (^|\.)bund\.de$ | (^|\.)admin\.ch$ | (^|\.)overheid\.nl$ | (^|\.)rijksoverheid\.nl$ |
 (^|\.)(minbzk|minvws|minienw|minjenv|minfin|rijkswaterstaat|belastingdienst|logius|ictu|vng|vngrealisatie|kadaster|cbs|rvo|duo|rws|geonovum|forumstandaardisatie)\.nl$ |
 (^|\.)(amsterdam|utrecht|denhaag|rotterdam|eindhoven|haarlem|nijmegen|groningen|tilburg|arnhem|zwolle|leiden|delft)\.nl$ |
 (^|\.)(fgov|vlaanderen|belgium|wallonie|brussels|imio|digipolis|stad\.gent|antwerpen|bosa\.fgov)\.be$ | (^|\.)(etat|public)\.lu$ |
 (^|\.)government\.bg$ | (^|\.)(eesti|ria|riik|rmit|rik|tehik|smit)\.ee$ | (^|\.)(dvv|vrk|hel|vm|valtori|kela|vero|espoo|tampere|turku|oulu|hsl)\.fi$ |
 (^|\.)(digg|helsingborg|stockholm|goteborg|skatteverket|lantmateriet|sundsvall|msb|arbetsformedlingen|trafikverket|skolverket|riksarkivet)\.se$ |
 (^|\.)(digst|kombit|os2|aarhus|kk|sdfi|sdfe|dst|ballerup|sundhedsdata)\.dk$ | (^|\.)kommune\.(dk|no)$ | (^|\.)(digdir|nav|ssb|brreg|kartverket)\.no$ |
 (^|\.)(bayern|berlin|hamburg|bremen|hessen|sachsen|thueringen|niedersachsen|nrw|muenchen|dataport|itzbund|zendis|fitko|govdigital|opencode|akdb|ekom21|regioit|krzn|kdo|landsh|schleswig-holstein|baden-wuerttemberg|bwl|rlp|saarland|brandenburg|sachsen-anhalt|mecklenburg-vorpommern|stuttgart|koeln|stadt-koeln|leipzig|dortmund|frankfurt)\.de$ |
 (^|\.)(insee|ign|ademe|cerema|anssi|cnil|shom|meteo|brgm|ifremer|ineris|data\.gouv|numerique\.gouv|beta\.gouv|sgmap|modernisation\.gouv|adullact|dinum|education|ac-[a-z-]+|assurance-maladie|pole-emploi|francetravail|urssaf|caf|cnaf|cnamts|bnf|culture|justice|interieur|diplomatie|finances|sante|agriculture|developpement-durable|bordeaux-metropole|grandlyon|nantesmetropole|paris|rennesmetropole|toulouse-metropole|strasbourg|montpellier3m|cdc|caissedesdepots)\.(fr|eu)$ |
 (^|\.)(governo|agid|istat|inps|inail|sogei|pagopa|consip|agenziaentrate|aci|csi|lepida|insiel|liguriadigitale|ariaspa|lazioinnova|laziocrea|trentinodigitale|siag|informatica\.trentina)\.it$ |
 (^|\.)(regione|comune|provincia|cittametropolitana|provinz|gemeinde)\.[a-z0-9.-]+\.it$ |
 (^|\.)(ama|dgt|fccn|fct|incm|ine|dge|azores|agif)\.pt$ | (^|\.)(juntadeandalucia|gencat|euskadi|xunta|jcyl|carm|aragon|madrid|bcn|red|aoc|ctti|caib|gva|navarra|larioja|asturias|jccm|juntaex|gobiernodecanarias|cantabria)\.(es|cat|eus|gal)$ |
 (^|\.)(mita|nic|grnet|gsis|ktpae|eellak|ellak)\.(gr|mt)$ | (^|\.)(nases|mirri|statistics|slovensko|minv|finance)\.sk$ | (^|\.)(mvcr|mfcr|nukib|dia|czso|cuzk|praha|brno)\.cz$ |
 (^|\.)(mc|coi|nask|cez|gus|ezdrowie|kprm)\.(gov\.)?pl$ | (^|\.)(carnet|srce|rdd)\.hr$ | (^|\.)(sigov|arnes)\.si$ | (^|\.)(nisz|kifu|idomsoft)\.hu$ |
 (^|\.)(un|who|worldbank|oecd|esa|cern|ecb|eib|coe|itu|unicef|undp|fao|wfp|iaea|ecmwf|eumetsat)\.(org|int|ch)$ | (^|\.)nhs\.(uk|net)$ | (^|\.)(mil|nato\.int)$
)""", re.X)

ACADEMIC_RE = re.compile(r"""(
 (^|\.)edu(\.[a-z]{2})?$ | (^|\.)ac\.[a-z]{2}$ | (^|\.)(univ|u|uni|tu|fh|hs|th|ens|insa|iut|ec|centrale|mines|telecom|imt)-[a-z0-9-]+\.[a-z]{2,3}$ |
 (^|\.)uni[a-z0-9-]*\.(it|ch|de|at|es|lu|li|ee|si|hr|cz|sk|pl|hu|lv|lt|bg|ro|gr|no|dk)$ | (^|\.)u[a-z]{1,6}\.(es|pt|nl|be|cat)$ |
 (^|\.)(inria|cnrs|inrae|inra|irstea|in2p3|cea|esrf|pasteur|inserm|ird|cirad|onera|irisa|loria|lirmm|laas|lip6|irit|imag|polytechnique|sorbonne-universite|universite-paris-saclay|u-psud|ens|enpc|ensta|centralesupelec|huma-num|renater|obspm|ipgp|synchrotron-soleil|ill|ifpen|cnes|mnhn|ehess|sciencespo|unistra|unicaen|utc|utt|insa-lyon|grenoble-inp|psl|dauphine|ined|abes|ccsd|softwareheritage)\.(fr|eu|org)$ |
 (^|\.)(ethz|epfl|unibe|uzh|unil|unige|unibas|usi|zhaw|fhnw|hes-so|psi|empa|switch|supsi|ost|hslu|bfh)\.ch$ |
 (^|\.)(mpg|fraunhofer|helmholtz|dlr|kit|rwth-aachen|tum|lmu|fu-berlin|hu-berlin|desy|fz-juelich|gwdg|dfki|awi|ufz|gfz-potsdam|hzdr|zib|leibniz-[a-z-]+|tib|dkfz|embl|gsi|ptb|hpi)\.(de|eu|org)$ |
 (^|\.)(polimi|polito|cnr|infn|enea|cineca|garr|sissa|sns|ingv|inaf|iit|fbk|eurac|crs4)\.(it|eu|edu)$ |
 (^|\.)(tudelft|uva|vu|uu|rug|ru|utwente|tue|wur|leidenuniv|universiteitleiden|maastrichtuniversity|tilburguniversity|eur|surf|surfsara|cwi|tno|knmi|rivm|esciencecenter|nikhef|dans\.knaw|knaw|kuleuven|ugent|ulb|uclouvain|uliege|vub|uantwerpen|uhasselt|imec|sciensano|belnet|vito)\.(nl|be|ac\.be)$ |
 (^|\.)(ut|taltech|ttu|tlu)\.ee$ | (^|\.)(helsinki|aalto|tuni|oulu|jyu|utu|csc|vtt|fmi|luke|syke|abo|uef|lut)\.fi$ |
 (^|\.)(kth|uu|lu|gu|chalmers|liu|su|umu|slu|ki|ri|sunet|smhi)\.se$ | (^|\.)(ku|dtu|au|aau|sdu|itu|ruc|cbs|deic)\.dk$ | (^|\.)(uio|ntnu|uib|uit|sintef|sikt|met|nr)\.no$ |
 (^|\.)(ntua|auth|uoa|upatras|uoc|forth|athenarc|demokritos|certh|tuc|aueb|unipi|hua|ihu)\.gr$ | (^|\.)(csic|bsc|upc|upm|uam|ucm|uab|upv|us|ugr|uvigo|usc|ehu|unizar|uniovi|uji|uc3m|urjc|cesga|rediris|ciemat|icfo|cttc|i2cat|tecnalia)\.(es|cat|eus)$ |
 (^|\.)(ulisboa|up|uc|uminho|ua|inesctec|inesc-id|tecnico\.ulisboa|lip|lnec|ipma)\.pt$ | (^|\.)(cuni|cvut|muni|vut|cesnet|vsb|zcu|upol|cas)\.cz$ |
 (^|\.)(tuwien|univie|tugraz|jku|uibk|ait|oeaw|boku|ist|plus|fh-[a-z-]+)\.ac\.at$ | (^|\.)(agh|pw|uw|uj|pwr|put|pg|icm|psnc|man\.poznan|ncbj|opi\.org)\.(edu\.)?pl$ |
 (^|\.)(ucd|tcd|ucc|nuigalway|universityofgalway|dcu|ul|maynoothuniversity|tudublin|heanet|ichec|insight-centre|adaptcentre)\.(ie|org)$ |
 (^|\.)(uni|list|lih|liser)\.lu$ | (^|\.)(ijs|uni-lj|um|arnes)\.si$ | (^|\.)(irb|fer|unizg|srce)\.hr$ | (^|\.)(bme|elte|sztaki|u-szeged|unideb|kfki)\.hu$
)""", re.X)

NOREPLY_RE = re.compile(r"(^|\.)(noreply|no-reply|users\.noreply)\.|^noreply\.|(^|\.)noreply\.[a-z.]+$|^users\.noreply\.")


def classify_email(addr):
    """E-mail address -> (class, is_bot). Only the class leaves this function."""
    addr = addr.strip().lower()
    local, _, dom = addr.rpartition("@")
    bot = "[bot]" in local or local.endswith("-bot") or local in ("bot", "renovate", "dependabot", "weblate", "noreply", "no-reply", "gitlab-bot", "github-actions")
    if not dom or "." not in dom or dom.endswith((".local", ".localdomain", ".lan", ".internal", ".invalid", ".home", ".example")) \
            or dom in ("localhost", "example.com", "example.org", "none", "users.noreply.localhost"):
        return "invalid-or-local", bot
    if "noreply" in dom or "no-reply" in dom or local in ("noreply", "no-reply"):
        return "noreply", bot
    if dom in FREE_MAIL:
        return "free-mail", bot
    if PUBLIC_RE.search(dom):
        return "public-body", bot
    if ACADEMIC_RE.search(dom):
        return "academic-research", bot
    return "company-or-other", bot


def measure_commits(hist, now):
    since = now - 365 * 86400
    rc, out, err, s = run(["git", "-C", hist, "log", "--no-merges", "--format=%at%x09%ae", "HEAD"], 300)
    if rc != 0:
        return {"error": "git log rc=%s %s" % (rc, err[-200:])}
    total = last12 = bots12 = 0
    first = last = None
    # the distinct (domain) sets live in memory only; only their sizes are returned
    doms_all = collections.defaultdict(set)
    doms_12 = collections.defaultdict(set)
    commits_12 = collections.Counter()
    commits_all = collections.Counter()
    for line in out.decode("utf-8", "replace").splitlines():
        ts, _, mail = line.partition("\t")
        try:
            ts = int(ts)
        except ValueError:
            continue
        total += 1
        first = ts if first is None or ts < first else first
        last = ts if last is None or ts > last else last
        cls, bot = classify_email(mail)
        dom = mail.rpartition("@")[2].lower()
        commits_all[cls] += 1
        doms_all[cls].add(dom)
        if ts >= since:
            last12 += 1
            commits_12[cls] += 1
            doms_12[cls].add(dom)
            bots12 += bot
    rc, out, err, _ = run(["git", "-C", hist, "tag", "-l"], 60)
    tags = len(out.decode("utf-8", "replace").split()) if rc == 0 else None
    d = lambda t: datetime.datetime.fromtimestamp(t, datetime.timezone.utc).strftime("%Y-%m-%d") if t else None
    ranked = [c for c, _ in commits_12.most_common() if c not in ("noreply", "invalid-or-local")]
    return {
        "commits_total_no_merges": total, "first_commit": d(first), "last_commit": d(last),
        "commits_last_12m": last12, "bot_commits_last_12m": bots12, "tags": tags,
        "commits_last_12m_by_domain_class": dict(commits_12.most_common()),
        "distinct_domains_last_12m_by_class": {k: len(v) for k, v in sorted(doms_12.items())},
        "distinct_domains_all_time_by_class": {k: len(v) for k, v in sorted(doms_all.items())},
        "commits_all_time_by_domain_class": dict(commits_all.most_common()),
        "leading_class_last_12m": ranked[0] if ranked else None,
        "note": "author e-mail domains reduced to a class in memory; no address or domain stored",
    }


# --------------------------------------------------------------------------
# run
# --------------------------------------------------------------------------

def github_size_kb(url):
    p = urllib.parse.urlparse(url).path.strip("/")
    with polite("api.github.com"):
        try:
            d = json.loads(fetch("https://api.github.com/repos/" + p, 30))
            return d.get("size"), None
        except urllib.error.HTTPError as e:
            return None, "api http %s" % e.code
        except Exception as e:  # noqa
            return None, "api %s" % type(e).__name__


def analyse(item, work, now, date):
    sid = item["sw_id"]
    raw_path = os.path.join(work, "raw", sid + ".json")
    if os.path.exists(raw_path):
        return "cached"
    bindir = os.path.join(work, "bin")
    cdir = os.path.join(work, "clones", sid)
    hdir = os.path.join(work, "clones", sid + ".hist.git")
    for p in (cdir, hdir):
        shutil.rmtree(p, ignore_errors=True)
    res = {"sw_id": sid, "upstream_repo": item["upstream_repo"], "host": item["host"], "forge": item["forge"],
           "country": item["country"], "primary_catalogue": item["primary_catalogue"],
           "date": date, "method": METHOD, "generated_by": MODEL_NOTE, "result": "ok", "timing_s": {}, "disk_mb": {}}
    t_all = time.time()
    try:
        if du_mb(work) / 1000 > DISK_CAP_GB - 2:
            res["result"] = "skipped-disk-cap"
            return res["result"]          # not cached: retried on the next run
        url = item["upstream_repo"].rstrip("/")
        if item["forge"] == "github":
            kb, err = github_size_kb(url)
            res["forge_api_size_mb"] = round(kb / 1000, 1) if kb is not None else None
            if err:
                res["forge_api_note"] = err
            if kb is not None and kb / 1000 > MAX_REPO_MB:
                res["result"] = "skipped-too-large"
                return finish(res, raw_path, None, t_all)
        git_url = url if url.endswith(".git") else url + ".git"
        with polite(item["host"]):
            rc, _, err, s = run(["git", "clone", "--quiet", "--depth", "1", "--no-tags", git_url, cdir], CLONE_TIMEOUT)
        res["timing_s"]["clone_shallow"] = s
        if rc != 0:
            res["result"] = "clone-failed"
            res["error"] = re.sub(r"https?://\S+", "<url>", err)[-300:]
            return finish(res, raw_path, None, t_all)
        res["disk_mb"]["shallow_clone"] = du_mb(cdir)
        res["disk_mb"]["worktree"] = round(res["disk_mb"]["shallow_clone"] - du_mb(os.path.join(cdir, ".git")), 2)
        rc, out, _, _ = run(["git", "-C", cdir, "rev-parse", "HEAD"], 30)
        res["head_commit"] = out.decode().strip() if rc == 0 else None
        if res["disk_mb"]["shallow_clone"] > MAX_REPO_MB:
            res["result"] = "skipped-too-large"
            return finish(res, raw_path, None, t_all)
        if not [x for x in os.listdir(cdir) if x != ".git"]:
            res["result"] = "empty-repo"
            return finish(res, raw_path, None, t_all)

        t = time.time()
        res["licences"] = measure_licences(cdir, item.get("declared_licence_spdx") or [])
        res["practice"] = measure_practice(cdir)
        res["timing_s"]["licences_practice"] = round(time.time() - t, 1)
        res["stack"] = measure_stack(cdir, bindir)
        res["timing_s"]["scc"] = res["stack"].get("seconds")
        sbom_path = os.path.join(work, "sboms", sid + ".cdx.json")
        res["sbom"], pkgs = measure_sbom(cdir, bindir, sbom_path)
        res["timing_s"]["syft"] = res["sbom"].get("seconds")
        private = {"sw_id": sid, "packages": pkgs}
        # vulnerabilities are NOT matched per repository: see cmd_vulns (one merged, anonymous SBOM)

        # history: commits only (treeless partial clone), enough for who-commits and tags
        with polite(item["host"]):
            rc, _, err, s = run(["git", "clone", "--quiet", "--bare", "--filter=tree:0", "--single-branch", git_url, hdir], CLONE_TIMEOUT)
        res["timing_s"]["clone_history_treeless"] = s
        if rc != 0:
            res["commits"] = {"error": re.sub(r"https?://\S+", "<url>", err)[-300:]}
        else:
            res["disk_mb"]["history_treeless"] = du_mb(hdir)
            pack = os.path.join(hdir, "objects", "pack")
            res["history_filter_honoured"] = any(x.endswith(".promisor") for x in os.listdir(pack)) if os.path.isdir(pack) else None
            res["commits"] = measure_commits(hdir, now)
        res["practice"]["release_tags"] = (res.get("commits") or {}).get("tags")
        return finish(res, raw_path, private, t_all)
    except Exception as e:  # never drop a failure
        res["result"] = "driver-error"
        res["error"] = "%s: %s" % (type(e).__name__, str(e)[:200])
        return finish(res, raw_path, None, t_all)
    finally:
        for p in (cdir, hdir):
            shutil.rmtree(p, ignore_errors=True)


def finish(res, raw_path, private, t_all):
    res["timing_s"]["total"] = round(time.time() - t_all, 1)
    if private is not None:
        pp = os.path.join(os.path.dirname(os.path.dirname(raw_path)), "private", res["sw_id"] + ".json")
        json.dump(private, open(pp + ".tmp", "w"))
        os.replace(pp + ".tmp", pp)
    json.dump(res, open(raw_path + ".tmp", "w"), ensure_ascii=False)
    os.replace(raw_path + ".tmp", raw_path)
    return res["result"]


def cmd_run(a):
    work = os.path.abspath(a.work)
    for d in ("raw", "private", "sboms", "clones"):
        os.makedirs(os.path.join(work, d), exist_ok=True)
    st = os.statvfs(work)
    free_gb = st.f_bavail * st.f_frsize / 1e9
    if free_gb < DISK_CAP_GB + 20:
        sys.exit("not enough free disk (%.0f GB)" % free_gb)
    items = [json.loads(l) for l in open(a.sample, encoding="utf-8")]
    if a.limit:
        items = items[:a.limit]
    now = int(datetime.datetime.strptime(a.date, "%Y-%m-%d").replace(tzinfo=datetime.timezone.utc).timestamp())
    t0 = time.time()
    counts = collections.Counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=min(2, a.workers)) as ex:
        futs = {ex.submit(analyse, it, work, now, a.date): it for it in items}
        for f in concurrent.futures.as_completed(futs):
            r = f.result()
            counts[r] += 1
            print("%5.0fs %-22s %s" % (time.time() - t0, r, futs[f]["upstream_repo"]), flush=True)
    wall = round(time.time() - t0, 1)
    log = os.path.join(work, "runs.jsonl")
    open(log, "a").write(json.dumps({"date": a.date, "wall_s": wall, "results": counts, "workers": min(2, a.workers)}) + "\n")
    print("done", dict(counts), "wall", wall, "s; work dir", du_mb(work), "MB")


# --------------------------------------------------------------------------
# summarise
# --------------------------------------------------------------------------

def pct(n, d):
    return round(100.0 * n / d, 1) if d else None


def dist(values):
    v = sorted(x for x in values if x is not None)
    if not v:
        return None
    q = lambda p: v[min(len(v) - 1, int(p * len(v)))]
    return {"n": len(v), "min": v[0], "median": statistics.median(v), "mean": round(statistics.mean(v), 2),
            "p90": q(0.9), "max": v[-1], "sum": round(sum(v), 1)}


def cmd_summarise(a):
    work = os.path.abspath(a.work)
    items = [json.loads(l) for l in open(a.sample, encoding="utf-8")]
    rows, missing = [], 0
    for it in items:
        p = os.path.join(work, "raw", it["sw_id"] + ".json")
        if not os.path.exists(p):
            missing += 1
            continue
        rows.append(json.load(open(p)))
    ok = [r for r in rows if r["result"] == "ok"]
    n = len(ok)
    for r in ok:   # verdict recomputed from the stored evidence, so a fix to fam() needs no re-clone
        L = r["licences"]
        basis = L["detected_root"] or L["detected_in_files"] or sorted(
            {x for h in L["spdx_headers"]["ids"] for x in re.split(r"\s+(?:OR|AND|WITH)\s+", h)})
        L["verdict"] = licence_verdict(L["declared"], basis, bool(L["licence_files"]))
        L["mismatch"] = L["verdict"] == "mismatch"
    # --- aggregated vulnerabilities and shared packages (private inputs) ---
    pkg_repos = collections.Counter()
    for r in ok:
        p = os.path.join(work, "private", r["sw_id"] + ".json")
        if os.path.exists(p):
            for name in json.load(open(p)).get("packages") or []:
                pkg_repos[name] += 1
    vagg = {}
    vp = os.path.join(work, "private", "vuln-aggregate.json")
    if os.path.exists(vp):
        vagg = json.load(open(vp))
    sev = vagg.get("by_severity") or {}
    prac_keys = ["readme", "licence_file", "contributing", "code_of_conduct", "changelog", "security_policy", "ci", "tests",
                 "publiccode_yml", "codemeta_or_citation", "dockerfile_or_compose", "helm_chart", "ansible", "openapi_file",
                 "dependabot_or_renovate"]
    practice = {k: {"n": sum(1 for r in ok if r["practice"].get(k)), "pct": pct(sum(1 for r in ok if r["practice"].get(k)), n)} for k in prac_keys}
    with_tags = sum(1 for r in ok if (r["practice"].get("release_tags") or 0) > 0)
    practice["release_tags"] = {"n": with_tags, "pct": pct(with_tags, n)}
    lic = collections.Counter(r["licences"]["verdict"] for r in ok)
    eco = collections.Counter()
    eco_repos = collections.Counter()
    for r in ok:
        for e, c in (r["sbom"].get("ecosystems") or {}).items():
            eco[e] += c
            eco_repos[e] += 1
    langs = collections.Counter(r["stack"].get("main_programming_language") or "none" for r in ok)
    cls12 = collections.Counter()
    lead = collections.Counter()
    dom12 = collections.Counter()
    for r in ok:
        c = r.get("commits") or {}
        cls12.update(c.get("commits_last_12m_by_domain_class") or {})
        dom12.update(c.get("distinct_domains_last_12m_by_class") or {})
        lead[c.get("leading_class_last_12m") or ("no-commits-12m" if "error" not in c else "history-failed")] += 1
    pop = {}
    pp = os.path.join(os.path.dirname(os.path.abspath(a.sample)), "pilot-population.json")
    if os.path.exists(pp):
        pop = json.load(open(pp))
    N = pop.get("eligible_records")
    tot_t = dist([r["timing_s"].get("total") for r in ok])
    sh = dist([r["disk_mb"].get("shallow_clone") for r in ok])
    hi = dist([r["disk_mb"].get("history_treeless") for r in ok])
    sb = dist([r["sbom"].get("sbom_kb") for r in ok])
    extrap = None
    if N and n:
        share_ok = n / len(rows)
        est = N * share_ok
        extrap = {
            "population_eligible": N, "expected_analysable": round(est),
            "basis": "sample means x eligible records x share analysed ok; repos > %d MB excluded, so disk is a LOWER bound" % MAX_REPO_MB,
            "disk_gb_shallow_clones_kept": round(est * sh["mean"] / 1000, 1),
            "disk_gb_treeless_history_kept": round(est * hi["mean"] / 1000, 1) if hi else None,
            "disk_gb_sboms_kept": round(est * sb["mean"] / 1e6, 2) if sb else None,
            "hours_serial_one_worker": round(est * tot_t["mean"] / 3600, 1),
            "hours_two_workers_observed_rate": None,
        }
        runs = os.path.join(work, "runs.jsonl")
        if os.path.exists(runs):
            full = [json.loads(l) for l in open(runs)]
            full = [x for x in full if sum(v for k, v in x["results"].items() if k != "cached") >= len(rows) * 0.8]
            if full:
                per = full[-1]["wall_s"] / sum(v for k, v in full[-1]["results"].items() if k != "cached")
                extrap["observed_wall_s_per_repo_two_workers"] = round(per, 1)
                extrap["hours_two_workers_observed_rate"] = round(N * per / 3600, 1)
    gdb = {}
    try:
        gdb = json.load(open(os.path.join(work, "grype-db-status.json")))
    except Exception:  # noqa
        pass
    summary = {
        "date": a.date, "method": METHOD, "generated_by": MODEL_NOTE, "issue": 35,
        "tools": {k: v["version"] for k, v in TOOLS.items()},
        "grype_db": {k: gdb.get(k) for k in ("schemaVersion", "built", "from") if k in gdb},
        "population": pop,
        "sample": {"drawn": len(items), "processed": len(rows), "not_processed": missing,
                   "results": dict(collections.Counter(r["result"] for r in rows).most_common()),
                   "analysed_ok": n},
        "licences": {"verdicts": dict(lic.most_common()), "mismatch_n": lic.get("mismatch", 0), "mismatch_pct": pct(lic.get("mismatch", 0), n),
                     "repos_with_any_spdx_header": sum(1 for r in ok if r["licences"]["spdx_headers"]["files_with_header"]),
                     "repos_with_reuse_licenses_dir": sum(1 for r in ok if r["licences"]["reuse_licenses_dir"]),
                     "repos_with_unidentified_licence_file": sum(1 for r in ok if r["licences"]["licence_files_unidentified"])},
        "sbom": {"repos_with_sbom": sum(1 for r in ok if "error" not in r["sbom"]),
                 "repos_with_zero_components": sum(1 for r in ok if r["sbom"].get("components") == 0),
                 "components": dist([r["sbom"].get("components") for r in ok]),
                 "components_by_ecosystem": dict(eco.most_common(12)),
                 "repos_by_ecosystem": dict(eco_repos.most_common(12)),
                 "packages_shared_by_3_or_more_repos": sum(1 for _, c in pkg_repos.items() if c >= 3),
                 "most_shared_packages": [{"package": p, "repos": c} for p, c in pkg_repos.most_common(15) if c >= 3]},
        "vulnerabilities_aggregated": {
            "note": "known vulnerabilities matched by grype on ONE merged SBOM of the whole sample (components deduplicated by purl, no link to a repository); no per-repository figure is computed or published (target-list risk). A match is a (vulnerability, package version) pair; it includes development dependencies and lock-file pins and is not proof of exploitability.",
            "status": ("error: " + vagg["error"]) if "error" in vagg else ("done" if vagg else "not run"),
            "sboms_merged": vagg.get("sboms_merged"), "distinct_package_versions": vagg.get("distinct_package_versions"),
            "matches_by_severity": {k: sev.get(k, 0) for k in ("critical", "high", "medium", "low", "negligible", "unknown")} if vagg and "error" not in vagg else None,
            "matches_total": vagg.get("matches"), "matches_by_fix_state": vagg.get("by_fix_state"),
            "grype_seconds_one_batch": vagg.get("seconds"),
        },
        "stack": {"main_programming_language": dict(langs.most_common()),
                  "code_lines": dist([r["stack"].get("code_lines") for r in ok])},
        "practice": practice,
        "commits": {"repos_with_history": sum(1 for r in ok if "error" not in (r.get("commits") or {"error": 1})),
                    "history_filter_honoured": dict(collections.Counter(str(r.get("history_filter_honoured")) for r in ok)),
                    "repos_with_commits_last_12m": sum(1 for r in ok if (r.get("commits") or {}).get("commits_last_12m")),
                    "commits_last_12m": dist([(r.get("commits") or {}).get("commits_last_12m") for r in ok]),
                    "commits_last_12m_by_domain_class": dict(cls12.most_common()),
                    "distinct_domains_last_12m_by_class_summed_over_repos": dict(dom12.most_common()),
                    "repos_by_leading_class_last_12m": dict(lead.most_common())},
        "cost": {"seconds_per_repo_total": tot_t,
                 "seconds_by_stage_mean": {k: round(statistics.mean([r["timing_s"].get(k) or 0 for r in ok]), 2) for k in
                                           ("clone_shallow", "licences_practice", "scc", "syft", "clone_history_treeless")} if ok else None,
                 "disk_mb_shallow_clone": sh, "disk_mb_history_treeless": hi, "sbom_kb": sb,
                 "forge_api_size_mb_github": dist([r.get("forge_api_size_mb") for r in rows])},
        "extrapolation": extrap,
        "failures": [{"sw_id": r["sw_id"], "host": r["host"], "result": r["result"], "error": r.get("error"),
                      "forge_api_size_mb": r.get("forge_api_size_mb"), "shallow_clone_mb": (r.get("disk_mb") or {}).get("shallow_clone")}
                     for r in rows if r["result"] != "ok"] +
                    [{"sw_id": r["sw_id"], "host": r["host"], "result": "partial", "error": "%s: %s" % (k, r[k]["error"])}
                     for r in ok for k in ("stack", "sbom", "commits") if "error" in (r.get(k) or {})],
    }
    outdir = a.out or work
    with open(os.path.join(outdir, "pilot-results.jsonl"), "w", encoding="utf-8") as f:
        for r in rows:
            assert "vulnerabilities" not in r
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
    json.dump(summary, open(os.path.join(outdir, "pilot-summary.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps(summary, indent=1, ensure_ascii=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    today = datetime.date.today().isoformat()
    s = sub.add_parser("sample")
    s.add_argument("--seed", default="eureuse-35-pilot-2026-12-27")
    s.add_argument("-n", type=int, default=60)
    s.add_argument("--github-cap", type=int, default=28)
    s.add_argument("--host-cap", type=int, default=4)
    s.add_argument("--catalogue-cap", type=int, default=7)
    s.add_argument("--country-cap", type=int, default=6)
    s.add_argument("--date", default=today)
    s.set_defaults(fn=cmd_sample)
    for name, fn in (("setup", cmd_setup), ("run", cmd_run), ("vulns", cmd_vulns), ("summarise", cmd_summarise)):
        p = sub.add_parser(name)
        p.add_argument("--work", default=os.path.expanduser("~/eureuse-mirror-pilot"))
        p.add_argument("--sample", default=os.path.join(HERE, "pilot-sample.jsonl"))
        p.add_argument("--date", default=today)
        p.add_argument("--workers", type=int, default=2)
        p.add_argument("--limit", type=int, default=0)
        p.add_argument("--out", default=None)
        p.set_defaults(fn=fn)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
