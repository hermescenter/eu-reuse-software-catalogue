"""Phase 2 of #39, in code: what did each fork change? Classes from the paths and stats of the files touched.

Input : divergence.jsonl (phase 0, one row per declared GitHub fork) and retries.jsonl (second readings, optional:
        a retry supersedes the first reading of the same repository).
Output: classified.jsonl (one row per fork with ahead_by > 0) and summary.json.
No LLM, no network: every label is a rule on a file path, every number is a count. The rules are below and in
README.md; change them here and re-run, the output is deterministic (dates are measured against each row's `checked`).
Usage: python3 classify.py
"""
import collections, datetime, json, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "divergence.jsonl")
RETRIES = os.path.join(HERE, "retries.jsonl")
OUT = os.path.join(HERE, "classified.jsonl")
SUMMARY = os.path.join(HERE, "summary.json")
RULES_VERSION = "2026-12-27.1"
METHOD = "rules on file paths and line counts (mapping/upstreaming/classify.py), no LLM"
CLASSES = ["code", "tests", "config-deploy", "dependencies", "branding-theme", "translations", "docs", "data", "other"]

# ---------------------------------------------------------------- file rules (first match wins, in this order)
VENDOR_DIRS = {"vendor", "vendors", "node_modules", "pods", "third_party", "third-party", "thirdparty",
               "bower_components", "site-packages"}
TRANSL_DIRS = {"locale", "locales", "i18n", "l10n", "lang", "langs", "languages", "translations", "translation",
               "lc_messages", ".tx", "nls"}
TRANSL_EXT = {"po", "pot", "mo", "xliff", "xlf", "strings", "arb", "resx", "ts.qm", "qm"}
TRANSL_NAMES = {"transifex.yml", "crowdin.yml", "crowdin.yaml", ".weblate", "babel.cfg", "lingui.config.js"}
TRANSL_NAME_RE = re.compile(r"^(messages|strings|labels|translations?|lang|locale|i18n)[_\-.][a-z]{2}([_\-][a-z]{2})?\."
                            r"(properties|json|ya?ml|js|ts|php|xml|ini)$", re.I)
TEST_DIRS = {"test", "tests", "__tests__", "spec", "specs", "testing", "e2e", "cypress", "playwright", "fixtures",
             "__snapshots__", "testdata", "test-data", "unittests", "integration-tests", "androidtest"}
TEST_NAME_RE = re.compile(r"(^test_.*\.py$|_test\.(py|go|rb|php|js|ts|dart|cc|cpp)$|\.(test|spec)\.[cm]?[jt]sx?$|"
                          r"tests?\.(java|kt|cs|php|scala)$|\.feature$|\.snap$|^conftest\.py$|^phpunit\.xml(\.dist)?$|"
                          r"^(jest|karma|vitest|playwright|cypress)\.config\.[cm]?[jt]s$|^pytest\.ini$|^tox\.ini$|\.t$)", re.I)
DEP_NAMES = {"package.json", "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "npm-shrinkwrap.json", "bun.lockb",
             "composer.json", "composer.lock", "pipfile", "pipfile.lock", "poetry.lock", "pyproject.toml", "setup.py",
             "setup.cfg", "uv.lock", "gemfile", "gemfile.lock", "go.mod", "go.sum", "cargo.toml", "cargo.lock",
             "pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts",
             "gradle.properties", "gradle-wrapper.properties", "packages.config", "packages.lock.json", "podfile",
             "podfile.lock", "cartfile", "cartfile.resolved", "package.swift", "package.resolved", "pubspec.yaml",
             "pubspec.lock", "mix.exs", "mix.lock", "build.sbt", "environment.yml", "environment.yaml", "conda.yaml",
             ".gitmodules", "bower.json", "requirements.in", "constraints.txt", "renv.lock", "description",
             "buildout.cfg", "versions.cfg", "chart.lock", "directory.packages.props", "manifest.in", ".nvmrc",
             ".python-version", ".ruby-version", ".tool-versions", "flake.lock"}
DEP_NAME_RE = re.compile(r"(^requirements[\w.\-]*\.(txt|in)$|\.(csproj|vbproj|fsproj|gemspec|podspec)$|^dev-requirements\.txt$)", re.I)
DEPLOY_DIRS = {".github", ".gitlab", ".circleci", ".devcontainer", ".husky", ".vscode", ".idea", ".ci", "ci",
               "docker", "helm", "charts", "chart", "k8s", "kubernetes", "kustomize", "deploy", "deployment",
               "deployments", "ansible", "playbooks", "roles", "terraform", "infra", "infrastructure", "ops",
               "config", "conf", "configs", "settings", "env", "environments", "nginx", "apache", "systemd",
               ".claude", ".cursor", "openshift", "vagrant", "puppet", "salt"}
DOC_DIRS = {"docs", "doc", "documentation", "guide", "guides", "wiki", "manual", "readthedocs", "man", "adr"}
CONFIG_NAMES = {"dockerfile", "makefile", "gnumakefile", "jenkinsfile", "procfile", "vagrantfile", "codeowners",
                "cname", ".gitignore", ".gitattributes", ".dockerignore", ".editorconfig", ".eslintrc", ".eslintignore",
                ".prettierrc", ".prettierignore", ".npmrc", ".yarnrc", ".babelrc", ".browserslistrc", ".stylelintrc",
                ".htaccess", ".travis.yml", ".gitlab-ci.yml", "appveyor.yml", "azure-pipelines.yml", "renovate.json",
                ".pre-commit-config.yaml", ".flake8", ".pylintrc", ".rubocop.yml", ".coveragerc", "sonar-project.properties",
                "netlify.toml", "vercel.json", "app.json", "tsconfig.json", "jsconfig.json", ".npmignore", ".mailmap",
                ".gitkeep", ".keep", ".ds_store", "justfile", "taskfile.yml", "skaffold.yaml", "tiltfile"}
CONFIG_NAME_RE = re.compile(r"(^dockerfile([.\-].*)?$|\.dockerfile$|^docker-compose.*\.ya?ml$|^compose.*\.ya?ml$|^\.env(\..*)?$|"
                            r"^\.eslintrc\..*$|^\.prettierrc\..*$|^(webpack|vite|rollup|babel|postcss|tailwind|eslint|"
                            r"prettier|next|nuxt|svelte|astro|gulpfile|gruntfile)(\.config)?\.[cm]?[jt]s$|^tsconfig.*\.json$)", re.I)
CONFIG_EXT = {"yml", "yaml", "ini", "conf", "cfg", "toml", "properties", "env", "tf", "tfvars", "hcl", "sample",
              "example", "dist", "template", "config", "service", "plist", "pem", "der", "crt", "key", "editorconfig",
              "gitignore", "dockerignore", "gitattributes", "nix", "mk", "make", "props", "targets", "xcscheme",
              "xcconfig", "pbxproj", "xcworkspacedata", "entitlements", "tgz", "launch"}
DOC_EXT = {"md", "mdx", "rst", "adoc", "asciidoc", "txt", "pdf", "docx", "doc", "odt", "tex", "ipynb", "rmd", "qmd"}
DOC_NAME_RE = re.compile(r"^(readme|license|licence|copying|changelog|changes|history|news|authors|contributors|"
                         r"contributing|code_of_conduct|security|notice|todo|install|maintainers|governance|"
                         r"publiccode\.ya?ml|citation\.cff|codemeta\.json)([.\-_].*)?$", re.I)
THEME_DIRS = {"theme", "themes", "skin", "skins", "branding", "brand", "logo", "logos", "img", "imgs", "images",
              "icons", "fonts", "font", "css", "scss", "sass", "less", "styles", "stylesheets", "templates", "layouts"}
THEME_EXT = {"png", "jpg", "jpeg", "gif", "svg", "ico", "webp", "bmp", "avif", "psd", "ai", "sketch", "fig", "xcf",
             "woff", "woff2", "ttf", "otf", "eot", "css", "scss", "sass", "less", "styl",
             "html", "htm", "xhtml", "twig", "erb", "ftl", "jsp", "jspx", "ejs", "vm", "tpl", "tt", "mustache", "hbs",
             "handlebars", "jinja", "jinja2", "j2", "njk", "liquid", "phtml", "haml", "slim", "pug", "jade", "cshtml",
             "razor", "gohtml", "tmpl", "xsl", "xslt", "storyboard", "xib", "mp4", "webm", "mp3", "wav"}
CODE_EXT = {"py", "pyx", "js", "mjs", "cjs", "jsx", "ts", "tsx", "java", "kt", "kts", "groovy", "scala", "clj",
            "php", "inc", "module", "install", "rb", "rake", "go", "rs", "c", "h", "cc", "cpp", "cxx", "hpp", "hxx",
            "cs", "vb", "fs", "swift", "m", "mm", "dart", "pl", "pm", "lua", "r", "jl", "f", "f90", "f95", "for",
            "sql", "plsql", "sh", "bash", "zsh", "ps1", "bat", "cmd", "vue", "svelte", "coffee", "elm", "ex", "exs",
            "erl", "hs", "ml", "sol", "rego", "xql", "xq", "xquery", "sparql", "bsh", "cmake", "gradle", "proto",
            "graphql", "gql", "wasm", "asm", "s", "pas", "abap", "cls", "trigger", "apex", "nim", "zig", "v", "sv",
            "vhd", "ino", "patch", "diff", "tcl", "awk", "sed", "gd", "glsl", "cu", "cuh", "pyi", "astro", "qml", "ui"}
COMPILED_EXT = {"java", "kt", "scala", "groovy", "py", "go", "c", "h", "cc", "cpp", "hpp", "cs", "rs", "rb", "swift", "m",
                "sh", "sql", "pl", "pm"}
DATA_EXT = {"json", "jsonl", "ndjson", "csv", "tsv", "xml", "geojson", "ttl", "jsonld", "rdf", "owl", "nt", "xsd",
            "xlsx", "xls", "ods", "parquet", "sqlite", "db", "dump", "shp", "dbf", "gpkg", "kml", "gml", "bib",
            "dae", "stl", "glb", "pcd", "ply", "laz", "xacro", "urdf", "rviz", "zip", "gz", "jar", "bin", "log",
            "map", "pal", "golden", "dat", "pickle", "pkl", "h5", "npy", "nc", "tif", "tiff"}


def classify_file(path):
    """One class per file; the rules are tried in this order and the first match wins."""
    p = path.lower()
    segs = p.split("/")
    name = segs[-1]
    dirs = set(segs[:-1])
    ext = name.rsplit(".", 1)[-1] if "." in name.strip(".") else ""
    if dirs & VENDOR_DIRS: return "dependencies"                       # vendored third-party code
    if ext in TRANSL_EXT or name in TRANSL_NAMES or TRANSL_NAME_RE.search(name): return "translations"
    if dirs & TRANSL_DIRS and ext not in COMPILED_EXT: return "translations"   # not org/apache/commons/lang/*.java
    if name in DEP_NAMES or DEP_NAME_RE.search(name): return "dependencies"
    if dirs & TEST_DIRS or TEST_NAME_RE.search(name) or "/src/test/" in "/" + p: return "tests"
    if dirs & DEPLOY_DIRS: return "config-deploy"
    if dirs & DOC_DIRS: return "docs"
    if name in CONFIG_NAMES or CONFIG_NAME_RE.search(name) or ext in CONFIG_EXT: return "config-deploy"
    if DOC_NAME_RE.search(name) or ext in DOC_EXT: return "docs"
    if name.endswith((".min.js", ".min.css", ".bundle.js", ".js.map", ".css.map")): return "other"   # built files
    if ext in THEME_EXT or (dirs & THEME_DIRS and ext not in CODE_EXT): return "branding-theme"
    if dirs & THEME_DIRS and dirs & {"theme", "themes", "skin", "skins", "branding", "brand"}: return "branding-theme"
    if ext in CODE_EXT: return "code"
    if ext in DATA_EXT: return "data"
    return "other"


# ---------------------------------------------------------------- failures
def error_kind(r):
    """Why a row is `unreadable` or `compare-failed` (from the stored error text, no network)."""
    e = (r.get("error") or "").lower()
    if "error connecting" in e or "timeout" in e or "timed out" in e: return "network"
    if "rate" in e and "limit" in e: return "rate-limited"
    if "no common ancestor" in e: return "no-common-ancestor"
    if r.get("status") == "unreadable" and r.get("fork", "").endswith(".git") and "404" in e: return "dot-git-suffix"
    if r.get("status") == "compare-failed" and "404" in e: return "compare-not-found"
    if "404" in e: return "not-found"
    return "other"


# ---------------------------------------------------------------- score
def bucket(v, edges, labels):
    for e, l in zip(edges, labels):
        if v <= e: return l
    return labels[-1]

def days_between(iso_ts, iso_day):
    if not iso_ts or not iso_day: return None
    return (datetime.date.fromisoformat(iso_day) - datetime.date.fromisoformat(iso_ts[:10])).days

def upstream_interest(code_files, code_lines, code_share, tests_with_code, has_transl, age_days, behind, archived):
    """score = round(content x recency x upstream_open x distance), 0-100. Every part is returned."""
    if code_files == 0: size = 0
    elif code_lines < 10: size = 25
    elif code_lines < 100: size = 40
    elif code_lines < 2000: size = 60          # a patch or a feature somebody can review
    elif code_lines < 20000: size = 45
    else: size = 25                            # a rewrite or a product line: hard to merge as it is
    content = min(100, size + round(25 * code_share) * (1 if code_files else 0)
                  + (5 if tests_with_code else 0) + (10 if has_transl else 0))
    if age_days is None: recency = 0.2
    elif age_days <= 365: recency = 1.0
    elif age_days <= 730: recency = 0.8
    elif age_days <= 1095: recency = 0.6
    elif age_days <= 1825: recency = 0.4
    else: recency = 0.2
    upstream_open = 0.1 if archived else 1.0
    b = behind or 0
    distance = 1.0 if b <= 100 else 0.85 if b <= 1000 else 0.65 if b <= 5000 else 0.4
    return round(content * recency * upstream_open * distance), {
        "content": content, "code_size_points": size, "recency": recency,
        "upstream_open": upstream_open, "distance": distance}


# ---------------------------------------------------------------- main
def load():
    """Last reading per repository wins; a first reading with a `.git` name is replaced by its retry."""
    rows = collections.OrderedDict()
    first_pass = collections.Counter()
    for l in open(SRC):
        r = json.loads(l); first_pass[r["status"]] += 1
        rows[r["fork"].lower()] = r
    for k in [k for k in rows if k.endswith(".git") and k[:-4] in rows]:
        del rows[k]                      # the same repository was also declared without .git and read
    retried = 0
    if os.path.exists(RETRIES):
        for l in open(RETRIES):
            r = json.loads(l)
            old = (r.get("retry_of") or {}).get("fork", r["fork"]).lower()
            if old in rows and old != r["fork"].lower(): del rows[old]
            rows[r["fork"].lower()] = r; retried += 1
    return list(rows.values()), first_pass, retried

def classify(r):
    files = r.get("files") or []
    cf = collections.Counter(); cl = collections.Counter()
    added = deleted = 0
    for f in files:
        c = classify_file(f["f"])
        a, d = f.get("a") or 0, f.get("d") or 0
        cf[c] += 1; cl[c] += a + d; added += a; deleted += d
    n = len(files)
    code_share = round(cf["code"] / n, 3) if n else 0.0
    lines = added + deleted
    ahead = r["ahead_by"]
    # compare returns at most 250 commits: beyond that the date of the last commit read is a lower bound
    last = r.get("last_ahead_commit")
    lower_bound = ahead > 250
    if lower_bound and (r.get("fork_pushed_at") or "") > (last or ""):
        last = r["fork_pushed_at"]
    age = days_between(last, r.get("checked"))
    score, parts = upstream_interest(cf["code"], cl["code"], code_share, bool(cf["code"] and cf["tests"]),
                                     bool(cf["translations"]), age, r.get("behind_by"), r.get("upstream_archived"))
    classes = [c for c in CLASSES if cf[c]] or ["no-file-change"]
    primary = max(CLASSES, key=lambda c: (cf[c], cl[c], -CLASSES.index(c))) if n else "no-file-change"
    return {
        "fork": r["fork"], "fork_url": r["fork_url"], "software_id": r["software_id"],
        "upstream": r.get("upstream"), "upstream_url": r.get("upstream_url"),
        "upstream_relation_to": r.get("upstream_relation_to"),
        "status": r["status"], "ahead_by": ahead, "behind_by": r.get("behind_by"),
        "classes": classes, "primary_class": primary,
        "class_files": {c: cf[c] for c in CLASSES if cf[c]}, "class_lines": {c: cl[c] for c in CLASSES if cf[c]},
        "files_changed": n, "files_truncated": bool(r.get("files_truncated")),
        "lines_added": added, "lines_deleted": deleted,
        "size": "none" if n == 0 else bucket(lines, [9, 99, 999, 9999], ["xs (<10 lines)", "s (10-99)", "m (100-999)", "l (1,000-9,999)", "xl (10,000+)"]),
        "code_files": cf["code"], "code_lines": cl["code"], "code_share": code_share,
        "last_ahead_commit": last, "last_ahead_is_lower_bound": lower_bound, "days_since_last_ahead": age,
        "upstream_archived": r.get("upstream_archived"), "fork_archived": r.get("fork_archived"),
        "upstream_interest": score, "upstream_interest_parts": parts,
        "divergence_checked": r.get("checked"), "classified": datetime.date.today().isoformat(),
        "method": METHOD, "rules_version": RULES_VERSION,
    }

def main():
    rows, first_pass, retried = load()
    status = collections.Counter(r["status"] for r in rows)
    failures = [r for r in rows if r["status"] in ("unreadable", "compare-failed")]
    kinds = collections.Counter((r["status"], error_kind(r)) for r in failures)
    ahead_rows = [r for r in rows if (r.get("ahead_by") or 0) > 0]
    out = sorted((classify(r) for r in ahead_rows), key=lambda c: c["fork"].lower())
    with open(OUT, "w") as f:
        for c in out: f.write(json.dumps(c, ensure_ascii=False) + "\n")

    readable = [r for r in rows if r.get("ahead_by") is not None]
    A_E, A_L = [0, 1, 5, 20, 100, 1000], ["0", "1", "2-5", "6-20", "21-100", "101-1000", "1001+"]
    B_E, B_L = [0, 10, 100, 1000, 5000], ["0", "1-10", "11-100", "101-1000", "1001-5000", "5001+"]
    def dist(vals, edges, labels):
        c = collections.Counter(bucket(v, edges, labels) for v in vals)
        return {l: c.get(l, 0) for l in labels}
    def median(v):
        v = sorted(v); return v[len(v) // 2] if v else None
    with_files = [c for c in out if c["files_changed"]]
    class_counts = {c: sum(1 for x in out if c in x["classes"]) for c in CLASSES + ["no-file-change"]}
    only = collections.Counter(x["classes"][0] for x in out if len(x["classes"]) == 1)
    per_up = collections.defaultdict(lambda: {"forks_read": 0, "forks_ahead": 0, "forks_ahead_with_code": 0,
                                              "best_score": 0, "upstream_archived": None, "forks": []})
    for r in rows:
        if r.get("upstream"):
            u = per_up[r["upstream"]]; u["forks_read"] += 1; u["upstream_archived"] = r.get("upstream_archived")
            u["upstream_relation_to"] = r.get("upstream_relation_to")
    for c in out:
        u = per_up[c["upstream"]]
        u["forks_ahead"] += 1; u["forks_ahead_with_code"] += 1 if c["code_files"] else 0
        u["best_score"] = max(u["best_score"], c["upstream_interest"])
        u["forks"].append({"fork": c["fork"], "software_id": c["software_id"], "ahead_by": c["ahead_by"],
                           "score": c["upstream_interest"]})
    ups = sorted(per_up.items(), key=lambda kv: (-kv[1]["forks_ahead"], -kv[1]["forks_ahead_with_code"], kv[0].lower()))
    for _, u in ups: u["forks"].sort(key=lambda x: (-x["score"], x["fork"].lower()))
    top = sorted(out, key=lambda c: (-c["upstream_interest"], -c["code_share"], c["fork"].lower()))[:50]
    summary = {
        "generated": datetime.date.today().isoformat(), "method": METHOD, "rules_version": RULES_VERSION, "issue": "#39",
        "scope": "declared GitHub forks of the index (relations of type fork); fork default branch vs upstream default branch",
        "rows_first_reading": sum(first_pass.values()), "forks": len(rows), "first_reading_status": dict(first_pass.most_common()), "retried": retried,
        "status": dict(status.most_common()),
        "failures": {
            "total": len(failures),
            "kinds": [{"status": s, "kind": k, "n": n} for (s, k), n in kinds.most_common()],
            "retryable": sum(n for (s, k), n in kinds.items() if k in ("dot-git-suffix", "network")),
            "explained": {
                "dot-git-suffix": "declared URL ended in .git, so the API path was wrong (our bug, fixed in divergence.py; retry.py re-reads them)",
                "network": "connection error to api.github.com during the first run",
                "no-common-ancestor": "GitHub marks the repository as a fork but the two default branches share no history (rewritten or replaced history): not comparable through the API",
                "compare-not-found": "the fork is readable but the compare call gave 404 (upstream renamed, private or without that branch)",
                "not-found": "repository not found (deleted, renamed or private)"}},
        "readable": len(readable),
        "ahead_gt0": len(out), "ahead_only": sum(1 for c in out if c["status"] == "ahead"),
        "diverged": sum(1 for c in out if c["status"] == "diverged"),
        "ahead_by_distribution": dist([r["ahead_by"] for r in readable], A_E, A_L),
        "behind_by_distribution": dist([r["behind_by"] or 0 for r in readable], B_E, B_L),
        "ahead_by_median_when_ahead": median([c["ahead_by"] for c in out]),
        "behind_by_median_when_ahead": median([c["behind_by"] or 0 for c in out]),
        "class_counts": class_counts, "primary_class_counts": dict(collections.Counter(c["primary_class"] for c in out).most_common()),
        "single_class_forks": dict(only.most_common()),
        "with_code": sum(1 for c in out if c["code_files"]),
        "without_code": sum(1 for c in out if not c["code_files"]),
        "code_share_distribution": dist([c["code_share"] for c in with_files], [0, 0.25, 0.5, 0.75], ["0", "0-25%", "25-50%", "50-75%", "75-100%"]),
        "size_distribution": dict(collections.Counter(c["size"] for c in out).most_common()),
        "lines_added_total": sum(c["lines_added"] for c in out), "lines_deleted_total": sum(c["lines_deleted"] for c in out),
        "files_truncated_at_300": sum(1 for c in out if c["files_truncated"]),
        "last_ahead_lower_bound": sum(1 for c in out if c["last_ahead_is_lower_bound"]),
        "staleness_years_since_last_ahead": dist([c["days_since_last_ahead"] if c["days_since_last_ahead"] is not None else 10**6 for c in out],
                                                 [365, 730, 1095, 1825, 10**5], ["<=1y", "1-2y", "2-3y", "3-5y", ">5y", "unknown"]),
        "upstream_archived_when_ahead": sum(1 for c in out if c["upstream_archived"]),
        "fork_archived_when_ahead": sum(1 for c in out if c["fork_archived"]),
        "score_distribution": dist([c["upstream_interest"] for c in out], [0, 19, 39, 59, 79], ["0", "1-19", "20-39", "40-59", "60-79", "80-100"]),
        "upstreams": len(per_up), "upstreams_with_fork_ahead": sum(1 for _, u in ups if u["forks_ahead"]),
        "upstreams_with_2plus_forks_ahead": sum(1 for _, u in ups if u["forks_ahead"] >= 2),
        "per_upstream_top": [dict(upstream=k, **{**u, "forks": u["forks"][:10]}) for k, u in ups[:40]],
        "top50": [{k: c[k] for k in ("fork", "software_id", "upstream", "upstream_relation_to", "upstream_interest", "ahead_by",
                                     "behind_by", "classes", "code_files", "code_lines", "code_share", "lines_added",
                                     "lines_deleted", "last_ahead_commit", "files_truncated")} for c in top],
    }
    with open(SUMMARY, "w") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1); f.write("\n")
    print(json.dumps({k: v for k, v in summary.items() if k not in ("per_upstream_top", "top50", "failures")}, indent=1))
    print(json.dumps(summary["failures"]["kinds"]))

if __name__ == "__main__":
    main()
