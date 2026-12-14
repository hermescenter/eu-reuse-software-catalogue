"""Track S, step 3: repository health check for every distinct repo URL in listings-*.jsonl.

Calm by design: at most 4 checks in parallel overall and >= 5 s between two requests to the same host
(datacenter and residential routes paced separately). Resumable: results are appended to
repo-health.jsonl as they arrive and already-checked repos are skipped.

Per repo:
  result_dc  = `git ls-remote --heads <url>` from the server (GIT_TERMINAL_PROMPT=0, timeout 60 s), classified as
               ok | empty-repo | auth-required | not-found | dns-fail | tls-fail | timeout | conn-refused |
               http-error-<code> | not-git | error
  result_res = same command through the residential SOCKS tunnel (via-casa, socks5h://127.0.0.1:1080), only when
               result_dc is not ok/empty-repo
  scope      = ok | datacenter_blocked (only the residential route works) | auth-required (both routes) |
               gone (both routes: not-found or DNS failure) | blocked_everywhere (other errors) | unknown (tunnel down)
  archived, licence_detected, default_branch, renamed_to: forge API (GitHub GraphQL in batches of 100 through gh;
               GitLab /projects/:path?license=true for repos with a declared licence or a GitLab forge listing)

github.com: the GitHub GraphQL API is the authoritative check (existence, archived, empty, licence, renames) for
all repos; `git ls-remote` is run for GitHub repos only when the API reports a problem, unless --github-ls-remote
is given (then every GitHub repo is also ls-remoted at 5 s/host: ~17 h for 12k repos).

Usage: python3 repo_health.py [--limit N] [--github-ls-remote] [--hosts h1,h2] [--no-res]
"""
import json, os, re, subprocess, sys, threading, time, urllib.parse, collections
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "harvest"))
from common import SW, DATE, fetch, norm_repo, load_json, save_json

OUT = os.path.join(SW, "repo-health.jsonl")
GH_CACHE = os.path.join(SW, "raw", "github-graphql.json")
PACE = 5.0
MAXPAR = 4

def classify(rc, out, err):
    e = (err or "").lower()
    if rc == 0: return "ok" if out.strip() else "empty-repo"
    if rc == 124 or "timed out" in e or "timeout" in e: return "timeout"
    m = re.search(r"requested url returned error: (\d+)", e)
    if m:
        c = m.group(1)
        if c == "404": return "not-found"
        if c == "401": return "auth-required"
        return "http-error-" + c
    if "could not resolve host" in e or "name or service not known" in e: return "dns-fail"
    if "ssl" in e or "certificate" in e or "tls" in e or "gnutls" in e: return "tls-fail"
    if "connection refused" in e: return "conn-refused"
    if "terminal prompts disabled" in e or "could not read username" in e or "authentication failed" in e: return "auth-required"
    if "not found" in e or "does not exist" in e or "repository not found" in e: return "not-found"
    if "not appear to be a git repository" in e or "not valid: is this a git repository" in e or "dumb http" in e: return "not-git"
    if "failed to connect" in e or "couldn't connect" in e or "connection reset" in e or "network is unreachable" in e: return "conn-refused"
    if "proxy" in e or "socks" in e: return "proxy-error"
    return "error"

def derive_scope(row):
    """scope from the two routes: ok | datacenter_blocked | auth-required | gone | blocked_everywhere | unknown"""
    dc, res = row.get("result_dc"), row.get("result_res")
    if res == "proxy-error" and "connection to proxy closed" in (row.get("res_msg") or "") and dc == "dns-fail": res = row["result_res"] = "dns-fail"
    if dc in ("ok", "empty-repo"): return "ok"
    if res in ("ok", "empty-repo"): return "datacenter_blocked"
    if res is None or res == "proxy-error": return "unknown"
    if dc == "auth-required" and res == "auth-required": return "auth-required"
    if dc in ("not-found", "dns-fail") and res in ("not-found", "dns-fail"): return "gone"
    return "blocked_everywhere"

def ls_remote(url, residential=False):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_ASKPASS="/bin/true", SSH_ASKPASS="/bin/true", GCM_INTERACTIVE="never")
    cmd = ["timeout", "60", "git", "-c", "credential.helper=", "-c", "http.lowSpeedLimit=1", "-c", "http.lowSpeedTime=50"]
    if residential: cmd += ["-c", "http.proxy=socks5h://127.0.0.1:1080"]
    cmd += ["ls-remote", "--heads", url]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=75, env=env)
        return classify(p.returncode, p.stdout, p.stderr), (p.stderr or "").strip().splitlines()[-1:] if p.returncode else [], len(p.stdout.splitlines())
    except subprocess.TimeoutExpired:
        return "timeout", ["timeout"], 0

def tunnel_up():
    try:
        return subprocess.run(["via-casa", "stato"], capture_output=True, timeout=30).returncode == 0
    except Exception:
        return False

# ------------------------------------------------------------------ inputs
def repos_from_listings():
    import glob
    repos = collections.OrderedDict()
    for f in sorted(glob.glob(os.path.join(SW, "listings-*.jsonl"))):
        for line in open(f, encoding="utf-8"):
            x = json.loads(line)
            k = x.get("repo_key")
            if not k: continue
            r = repos.setdefault(k, {"url": None, "declared": set(), "catalogues": set()})
            u = x.get("repo_url")
            if u and (r["url"] is None or len(u) < len(r["url"])): r["url"] = u
            if x.get("licence_as_listed") and not x["catalogue_id"].startswith(("fr-code-gouv",)) and "GitHub repository" not in (x.get("metadata_format") or ""):
                r["declared"].add(x["licence_as_listed"])
            r["catalogue"] = r.get("catalogue") or x["catalogue_id"]
            r["catalogues"].add(x["catalogue_id"])
    return repos

def git_url(u, key):
    u = (u or "").strip()
    if u.startswith("git@"): u = "https://" + u[4:].replace(":", "/", 1)
    if not re.match(r"^https?://", u): u = "https://" + key
    p = urllib.parse.urlsplit(u)
    path = re.split(r"/-/|/(?:tree|blob|src)/", p.path)[0].rstrip("/")
    return "%s://%s%s" % (p.scheme, p.netloc, path)

# ------------------------------------------------------------------ GitHub GraphQL
def github_batch(keys):
    cache = load_json(GH_CACHE, {})
    todo = [k for k in keys if k not in cache]
    for i in range(0, len(todo), 100):
        chunk = todo[i:i + 100]
        parts = []
        for j, k in enumerate(chunk):
            _, owner, name = (k.split("/") + ["", ""])[:3]
            parts.append('r%d: repository(owner: %s, name: %s) { nameWithOwner url isArchived isEmpty isFork isMirror mirrorUrl isDisabled pushedAt '
                         'licenseInfo { spdxId key } parent { url } defaultBranchRef { name } }' % (j, json.dumps(owner), json.dumps(name)))
        q = "query {" + " ".join(parts) + "}"
        for attempt in range(4):
            p = subprocess.run(["gh", "api", "graphql", "-f", "query=" + q], capture_output=True, text=True, timeout=180)
            try:
                d = json.loads(p.stdout)
            except Exception:
                d = None
            if d and "data" in d: break
            time.sleep(30 * (attempt + 1))
        data = (d or {}).get("data") or {}
        errs = {e.get("path", [""])[0]: e.get("type") for e in (d or {}).get("errors", []) if e.get("path")}
        for j, k in enumerate(chunk):
            v = data.get("r%d" % j)
            cache[k] = v if v else {"_error": errs.get("r%d" % j, "NOT_FOUND" if d else "API_FAIL")}
        save_json(GH_CACHE, cache)
        print("graphql", i + len(chunk), "/", len(todo), flush=True)
        time.sleep(2)
    return cache

# ------------------------------------------------------------------ GitLab API
def gitlab_project(base, path):
    u = "%s/api/v4/projects/%s?license=true" % (base, urllib.parse.quote(path, safe=""))
    st, b = fetch(u, pace=0, retries=2, timeout=60)
    if st != 200: return {"_status": st}
    try: d = json.loads(b)
    except Exception: return {"_status": "non-json"}
    lic = d.get("license") or {}
    return {"archived": d.get("archived"), "licence": (lic.get("key") or "").upper() or None if isinstance(lic, dict) else None,
            "default_branch": d.get("default_branch"), "empty_repo": d.get("empty_repo"), "web_url": d.get("web_url"),
            "forked_from": (d.get("forked_from_project") or {}).get("web_url")}

GITLAB_HOSTS_HINT = re.compile(r"(^gitlab\.|gitlab|^code\.europa\.eu$|^koodivaramu|^code\.gov\.cz$|^git\.egov\.bg$|forgemia|^forge\.apps\.education\.fr$|^oros-git|^riuso\.|framagit)")

# ------------------------------------------------------------------ scheduler
class Sched:
    def __init__(self): self.lock = threading.Lock(); self.next_ok = collections.defaultdict(float); self.busy = set()
    def acquire(self, host):
        while True:
            with self.lock:
                if host not in self.busy and time.time() >= self.next_ok[host]:
                    self.busy.add(host); return
            time.sleep(0.5)
    def release(self, host):
        with self.lock:
            self.busy.discard(host); self.next_ok[host] = time.time() + PACE

def main():
    args = sys.argv[1:]
    limit = int(args[args.index("--limit") + 1]) if "--limit" in args else None
    hosts_only = set(args[args.index("--hosts") + 1].split(",")) if "--hosts" in args else None
    gh_ls = "--github-ls-remote" in args
    use_res = "--no-res" not in args
    repos = repos_from_listings()
    done = {}
    if os.path.exists(OUT):
        for line in open(OUT, encoding="utf-8"):
            try: r = json.loads(line); done[r["key"]] = r
            except Exception: pass
        for r in done.values():   # re-derive scopes with the current rules, drop duplicate rows, retry proxy failures
            if r.get("method") != "github-graphql" or r.get("result_res"): r["scope"] = derive_scope(r)
        done = {k: r for k, r in done.items() if r.get("scope") != "unknown"}
        with open(OUT + ".tmp", "w", encoding="utf-8") as f:
            for r in done.values(): f.write(json.dumps(r, ensure_ascii=False) + "\n")
        os.replace(OUT + ".tmp", OUT)
    keys = [k for k in repos if k not in done and (not hosts_only or k.split("/")[0] in hosts_only)]
    if limit: keys = keys[:limit]
    print("repos", len(repos), "done", len(done), "todo", len(keys), flush=True)
    # GitHub first via GraphQL
    ghk = [k for k in keys if k.startswith("github.com/") and k.count("/") == 2]
    gh = github_batch(ghk) if ghk else {}
    wlock = threading.Lock()
    sched_dc, sched_res = Sched(), Sched()
    res_ok = use_res and tunnel_up()
    print("residential tunnel", "up" if res_ok else "down", flush=True)

    def write(row):
        with wlock:
            with open(OUT, "a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")

    def check(k):
        r = repos[k]; host = k.split("/")[0]; url = git_url(r["url"], k)
        row = {"key": k, "url": url, "host": host, "result_dc": None, "result_res": None, "scope": None, "archived": None,
               "licence_detected": None, "licence_declared": sorted(r["declared"]) or None, "catalogues": sorted(r["catalogues"]), "checked": DATE}
        if host == "github.com" and k in gh:
            g = gh[k]
            if g and not g.get("_error"):
                row.update(archived=g.get("isArchived"), licence_detected=(g.get("licenseInfo") or {}).get("spdxId"),
                           default_branch=(g.get("defaultBranchRef") or {}).get("name"), fork_of=(g.get("parent") or {}).get("url"),
                           mirror_of=g.get("mirrorUrl"), pushed_at=g.get("pushedAt"), method="github-graphql")
                if g.get("nameWithOwner", "").lower() != "/".join(k.split("/")[1:3]): row["renamed_to"] = g.get("url")
                if g.get("isDisabled"): row["result_dc"] = "http-error-451"
                else: row["result_dc"] = "empty-repo" if g.get("isEmpty") else "ok"
                if row["licence_detected"] == "NOASSERTION": row["licence_detected"] = "NOASSERTION (licence file not recognised)"
                if not gh_ls:
                    row["scope"] = "ok"; write(row); return
            else:
                row["api_error"] = g.get("_error") if g else "API_FAIL"
        elif GITLAB_HOSTS_HINT.search(host) and (r["declared"] or any(c in ("de-opencode-softwareverzeichnis", "it-developers-italia", "eu-oss-catalogue") for c in r["catalogues"])):
            base = "https://" + host; path = "/".join(k.split("/")[1:])
            sched_dc.acquire(host)
            try: gl = gitlab_project(base, path)
            finally: sched_dc.release(host)
            if "_status" not in gl:
                row.update(archived=gl["archived"], licence_detected=gl["licence"], default_branch=gl["default_branch"], method="gitlab-api")
                if gl.get("forked_from"): row["fork_of"] = gl["forked_from"]
            else:
                row["api_error"] = gl["_status"]
        sched_dc.acquire(host)
        try: res, msg, nheads = ls_remote(url)
        finally: sched_dc.release(host)
        if row["result_dc"] is None or gh_ls: row["result_dc"] = res
        row["dc_msg"] = (msg[0][:160] if msg else None); row["heads"] = nheads
        if row["result_dc"] in ("ok", "empty-repo"):
            row["scope"] = "ok"
        elif res_ok:
            sched_res.acquire(host)
            try: rres, rmsg, _ = ls_remote(url, residential=True)
            finally: sched_res.release(host)
            row["result_res"] = rres; row["res_msg"] = rmsg[0][:160] if rmsg else None
            row["scope"] = derive_scope(row)
        else:
            row["scope"] = "unknown"
        write(row)

    # dispatch: 4 workers; order keys host-interleaved so all workers are not waiting on one host
    byhost = collections.defaultdict(collections.deque)
    for k in keys: byhost[k.split("/")[0]].append(k)
    order = []
    while byhost:
        for h in list(byhost):
            order.append(byhost[h].popleft())
            if not byhost[h]: del byhost[h]
    # GitHub repos fully answered by GraphQL are cheap: do them inline first
    rest = []
    for k in order:
        if k.startswith("github.com/") and k in gh and not gh[k].get("_error") and not gh_ls: check(k)
        else: rest.append(k)
    print("github via API done; ls-remote queue", len(rest), flush=True)
    # dispatcher: a free worker takes the next repo of any host that is not in use and whose 5 s pause has elapsed
    # (host with most remaining work first), so <= 4 checks run at once and never two on the same host
    queues = collections.defaultdict(collections.deque)
    for k in rest: queues[k.split("/")[0]].append(k)
    qlock = threading.Lock(); inuse = set(); ready = collections.defaultdict(float); n = [0]
    def take():
        while True:
            with qlock:
                if not queues: return None, None
                now = time.time()
                cands = [h for h in queues if h not in inuse and ready[h] <= now]
                if cands:
                    h = max(cands, key=lambda x: len(queues[x]))
                    k = queues[h].popleft()
                    if not queues[h]: del queues[h]
                    inuse.add(h); return h, k
            time.sleep(0.3)
    def worker():
        while True:
            h, k = take()
            if k is None: return
            try: check(k)
            except Exception as e: print("ERR", k, e, flush=True)
            with qlock:
                inuse.discard(h); ready[h] = time.time() + PACE
                n[0] += 1
                if n[0] % 200 == 0: print("checked", n[0], "/", len(rest), time.strftime("%H:%M:%S"), flush=True)
    ts = [threading.Thread(target=worker) for _ in range(MAXPAR)]
    for t in ts: t.start()
    for t in ts: t.join()
    print("done", flush=True)

if __name__ == "__main__":
    main()
