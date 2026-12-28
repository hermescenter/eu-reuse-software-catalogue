"""Read the top-level file list of every repository at its forge (#45): is there a licence file, a publiccode.yml, a README?

Why: catalogues often give no licence, and the licence of GitLab repositories was never read at the source. A page must
not tell a public body that something is missing when it is only missing in our data. No LLM, no clones.
  github   GraphQL, 50 repositories per request (root tree + detected licence)
  gitlab   /projects/:path/repository/tree, then /projects/:path?license=true only when a licence file exists
  forgejo  /repos/:owner/:name/contents
One worker per host, >= 5 s between requests to the same host, Retry-After honoured (up to 15 minutes); a host that
fails 5 times in a row is left for the next run. Writes root-files.jsonl: append-only, resumable, latest line wins.
`status`: ok | empty | not-readable (with the HTTP code: private, removed or tree closed to visitors).
Usage: python3 root_files.py github | other [--max-hours H]
"""
import collections, concurrent.futures as cf, datetime, json, os, re, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "root-files.jsonl")
UA = "eureuse-root-files/1.0 (+https://eureuse.eu/en/contribute/)"
LIC = re.compile(r"^(licen[cs]e|copying|unlicense|eupl|licencia|licenza|lizenz|licences?|licenses)([-_. ].*)?$", re.I)
META = {"publiccode.yml", "publiccode.yaml", "codemeta.json"}
FORGEJO = {"codeberg.org", "git.opencode.swiss", "code.overheid.nl"}
_lock = threading.Lock(); STOP = time.time() + 3600 * float(sys.argv[sys.argv.index("--max-hours") + 1] if "--max-hours" in sys.argv else 12)

def flags(names):
    return {"licence_file": next((n for n in names if LIC.match(n)), None), "metadata": sorted(n.lower() for n in names if n.lower() in META),
            "readme": any(n.lower().startswith("readme") for n in names)}

def save(key, **kw):
    with _lock, open(OUT, "a", encoding="utf-8") as f:
        f.write(json.dumps({"key": key, "checked": datetime.date.today().isoformat(), **kw}, ensure_ascii=False) + "\n")

class Host:
    def __init__(s, h): s.h, s.last = h, 0
    def get(s, path):
        for _ in range(3):
            time.sleep(max(0, 5 - (time.time() - s.last))); s.last = time.time()
            try:
                with urllib.request.urlopen(urllib.request.Request("https://" + s.h + path, headers={"User-Agent": UA, "Accept": "application/json"}), timeout=40) as r:
                    return r.status, json.loads(r.read(3_000_000))
            except urllib.error.HTTPError as e:
                ra = e.headers.get("Retry-After") or ""
                if e.code in (429, 503): time.sleep(min(int(ra), 900) if ra.isdigit() else 120); continue
                return e.code, None
            except Exception as e: err = type(e).__name__
            finally: s.last = time.time()
        return 429 if "err" not in locals() else err, None

def forge(h, keys):
    H, bad, n = Host(h), 0, 0
    for k in keys:
        if time.time() > STOP: return h, n, "time limit"
        path = k.split("/", 1)[1]; q = urllib.parse.quote(path, safe="")
        if h in FORGEJO: st, d = H.get("/api/v1/repos/%s/contents" % urllib.parse.quote(path))
        else: st, d = H.get("/api/v4/projects/%s/repository/tree?per_page=100" % q)
        if st == 200 and isinstance(d, list):
            fl = flags([x["name"] for x in d]); spdx = None
            if fl["licence_file"] and h not in FORGEJO:
                s2, p = H.get("/api/v4/projects/%s?license=true" % q)
                spdx = ((p or {}).get("license") or {}).get("key") if s2 == 200 and isinstance(p, dict) else None
            save(k, status="ok" if d else "empty", licence_key=spdx, **fl); bad = 0
        elif st in (401, 403, 404): save(k, status="not-readable", http=st); bad = bad + 1 if st != 404 else 0
        else: bad += 1
        n += 1
        if bad >= 5: return h, n, "stopped after 5 failures in a row (last: %s)" % st
    return h, n, "done"

def github(keys):
    bad = 0
    for i in range(0, len(keys), 50):
        if time.time() > STOP: break
        ch = keys[i:i + 50]; t0 = time.time()
        q = "query{" + " ".join('r%d:repository(owner:%s,name:%s){isEmpty licenseInfo{spdxId} object(expression:"HEAD:"){... on Tree{entries{name}}}}'
                                % (j, *(json.dumps(x) for x in k.split("/")[1:3])) for j, k in enumerate(ch)) + "}"
        p = subprocess.run(["gh", "api", "graphql", "-f", "query=" + q], capture_output=True, text=True, timeout=180)
        try: d = json.loads(p.stdout).get("data")
        except ValueError: d = None
        if not d:
            bad += 1; print("FAILED", i, p.stderr[:200], flush=True)
            if bad >= 3: sys.exit("three failures in a row, stopping")
            time.sleep(300); continue
        bad = 0
        for j, k in enumerate(ch):
            r = d.get("r%d" % j)
            if r is None: save(k, status="not-readable", http=404); continue
            names = [x["name"] for x in (r.get("object") or {}).get("entries") or []]
            save(k, status="empty" if r["isEmpty"] or not names else "ok", licence_key=(r.get("licenseInfo") or {}).get("spdxId"), **flags(names))
        if i % 1000 == 0: print("github", i + len(ch), "/", len(keys), flush=True)
        time.sleep(max(0, 6 - (time.time() - t0)))

def main():
    done = {json.loads(l)["key"] for l in open(OUT, encoding="utf-8")} if os.path.exists(OUT) else set()
    by = collections.defaultdict(list)
    for l in open(os.path.join(HERE, "software.jsonl"), encoding="utf-8"):
        u = json.loads(l).get("upstream_repo")
        if not u: continue
        k = re.sub(r"^https?://", "", u).rstrip("/").removesuffix(".git")
        if k.count("/") >= 2 and k not in done: by[k.split("/")[0].lower()].append(k)
    if sys.argv[1] == "github": github([k for k in by["github.com"] if k.count("/") == 2]); print("done", flush=True); return
    by.pop("github.com", None); by.pop("bitbucket.org", None); by.pop("sourceforge.net", None)
    print("hosts", len(by), "repositories", sum(map(len, by.values())), flush=True)
    with cf.ThreadPoolExecutor(len(by)) as ex:
        for f in cf.as_completed([ex.submit(forge, h, ks) for h, ks in by.items()]): print(*f.result(), flush=True)

if __name__ == "__main__": main()
