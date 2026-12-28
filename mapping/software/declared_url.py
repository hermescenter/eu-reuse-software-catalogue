"""Declared url of listings whose source reads publiccode.yml but does not expose its `url` (#37, F14 part 1).

The EU OSS Catalogue, the Dutch OSS register and OpenCatalogi show the repository but not the `url` the file declares.
We read publiccode.yml (or publiccode.yaml) from the default branch of that repository ourselves:
  GitHub  - GraphQL, 40 repositories per query (object(expression: "HEAD:publiccode.yml"))
  GitLab  - /api/v4/projects/:path/repository/files/publiccode.yml/raw?ref=HEAD (one request per repository)
Polite: >= 5 s between requests to the same host. No LLM. Resumable: cache in declared-urls.jsonl.
`--retry` reads again the rows with a transient error or a mis-parsed block scalar; `--github-only` skips GitLab.
Writes mapping/software/declared-urls.jsonl: repo_key, declared_url, file, checked, method (or error).
"""
import glob, json, os, re, subprocess, sys, time, datetime, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "declared-urls.jsonl")
UA = "eureuse-bot (+https://eureuse.eu)"
GITLAB_HOSTS = ("gitlab.com", "gitlab.opencode.de", "code.europa.eu", "gitlab.adullact.net", "koodivaramu.eesti.ee")
TODAY = datetime.date.today().isoformat()
last = {}

def pace(host, s=5.0):
    w = s - (time.time() - last.get(host, 0))
    if w > 0: time.sleep(w)
    last[host] = time.time()

def top_url(text):
    """Top-level `url` of a publiccode.yml, read without a YAML parser. A block scalar (`url: >-` or `url: |`
    with the value on the next indented lines) is followed to its first non-empty line."""
    lines = (text or "").splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^url:\s*['\"]?([^'\"\s#]*)", line)
        if not m: continue
        v = m.group(1)
        if re.fullmatch(r"[>|][+-]?\d?", v) or (v == "" and not line.split("#")[0].rstrip().endswith(("''", '""'))):
            for nxt in lines[i + 1:]:
                if not nxt.strip(): continue
                if not nxt.startswith((" ", "\t")): break
                return nxt.strip().strip("'\"").split()[0] or None
            return None
        return v or None
    return None

def needs_retry(row):
    """Cached rows worth reading again (--retry): a block-scalar marker stored as the url by the earlier parser,
    or a transient error (HTTP 429/5xx, timeout)."""
    u, e = row.get("declared_url"), row.get("error") or ""
    if u and re.fullmatch(r"[>|][+-]?\d?", u): return True
    return bool(re.match(r"HTTP (429|5\d\d)", e)) or "timed out" in e

def repo_key(u):
    u = (u or "").strip().lower(); u = re.sub(r"^[a-z+]+://", "", u); u = re.sub(r"\.git$", "", u.rstrip("/"))
    return u.rstrip("/")

def candidates():
    raw = json.load(open(os.path.join(HERE, "raw", "nl-oss-register.json")))
    out = {}
    for f in glob.glob(os.path.join(HERE, "listings-*.jsonl")):
        for l in open(f):
            r = json.loads(l); ex = r.get("extra") or {}
            if ex.get("pc_url") or not r.get("repo_url"): continue
            mf = r.get("metadata_format") or ""
            if mf.startswith("publiccode") or (r["catalogue_id"] == "nl-oss-register" and (raw.get(r.get("catalogue_entry_id")) or {}).get("publiccode")):
                out[repo_key(r["repo_url"])] = r["repo_url"]
    return out

def github(keys, f):
    for i in range(0, len(keys), 40):
        chunk = keys[i:i + 40]; parts = []
        for j, k in enumerate(chunk):
            o, n = k.split("/")[1:3]
            parts.append('r%d: repository(owner: %s, name: %s) { a: object(expression: "HEAD:publiccode.yml") { ... on Blob { text } } b: object(expression: "HEAD:publiccode.yaml") { ... on Blob { text } } }' % (j, json.dumps(o), json.dumps(n)))
        pace("api.github.com")
        p = subprocess.run(["gh", "api", "graphql", "-f", "query={ %s }" % " ".join(parts)], capture_output=True, text=True, timeout=180)
        data = (json.loads(p.stdout or "{}").get("data") or {}) if p.stdout else {}
        for j, k in enumerate(chunk):
            node = data.get("r%d" % j)
            row = {"repo_key": k, "checked": TODAY, "method": "GitHub GraphQL HEAD:publiccode.yml"}
            if node is None: row["error"] = "repository not readable"
            else:
                blob = node.get("a") or node.get("b")
                if not blob: row["error"] = "no publiccode.yml on the default branch"
                else:
                    row["file"] = "publiccode.yml" if node.get("a") else "publiccode.yaml"
                    row["declared_url"] = top_url(blob.get("text"))
            f.write(json.dumps(row) + "\n"); f.flush()
        print("github", i + len(chunk), "/", len(keys), flush=True)

def gitlab(keys, f):
    throttled = {}   # host -> consecutive HTTP 429; after 3 the host is left for the next run (rows stay pending)
    for n, k in enumerate(keys, 1):
        host, path = k.split("/", 1)
        if throttled.get(host, 0) >= 3: continue
        row = {"repo_key": k, "checked": TODAY, "method": "GitLab API repository/files raw"}
        for name in ("publiccode.yml", "publiccode.yaml"):
            url = "https://%s/api/v4/projects/%s/repository/files/%s/raw?ref=HEAD" % (host, urllib.parse.quote(path, safe=""), name)
            pace(host)
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60) as resp:
                    row["file"] = name; row["declared_url"] = top_url(resp.read().decode("utf-8", "replace")); row.pop("error", None); break
            except urllib.error.HTTPError as e:
                row["error"] = "HTTP %d" % e.code
                if e.code == 429:
                    throttled[host] = throttled.get(host, 0) + 1
                    try: ra = int(e.headers.get("Retry-After") or 60)
                    except ValueError: ra = 60
                    time.sleep(min(ra, 120))
                    if throttled[host] >= 3: print("gitlab", host, "throttled (HTTP 429 three times): left for the next run", flush=True)
                if e.code != 404: break
            except Exception as e:
                row["error"] = str(e)[:120]; break
        if row.get("error") == "HTTP 429": continue   # transient: not cached, read again at the next run
        throttled[host] = 0
        f.write(json.dumps(row) + "\n"); f.flush()
        if n % 50 == 0: print("gitlab", n, "/", len(keys), flush=True)

def main():
    done = set()
    if os.path.exists(OUT):
        rows = [json.loads(l) for l in open(OUT) if l.strip()]
        if "--retry" in sys.argv:      # drop the rows to read again, keep the rest
            keep = [r for r in rows if not needs_retry(r)]
            print("retry", len(rows) - len(keep), "rows", flush=True)
            tmp = OUT + ".tmp"
            with open(tmp, "w") as f:
                for r in keep: f.write(json.dumps(r) + "\n")
            os.replace(tmp, OUT); rows = keep
        done = {r["repo_key"] for r in rows}
    c = {k: v for k, v in candidates().items() if k not in done}
    gh_keys = sorted(k for k in c if k.startswith("github.com/") and k.count("/") == 2)
    gl_keys = sorted(k for k in c if k.split("/")[0] in GITLAB_HOSTS)
    other = len(c) - len(gh_keys) - len(gl_keys)
    print("github", len(gh_keys), "gitlab", len(gl_keys), "other hosts (not read)", other, flush=True)
    with open(OUT, "a") as f:
        github(gh_keys, f)
        if "--github-only" not in sys.argv: gitlab(gl_keys, f)

if __name__ == "__main__":
    main()
