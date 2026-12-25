"""Step 1 of #41: find the forges of in-house IT companies and cost-sharing bodies that have none recorded.

No LLM. For every body in mapping/data/cost-sharing-bodies.jsonl without `forges`:
  selfhosted  forge subdomains of the body's own domain (gitlab., git., code., ...): DNS, then the public
              GitLab (/api/v4/projects) or Gitea/Forgejo (/api/v1/version) API. One request per host.
  github      organisations found by e-mail domain, domain label, acronym and name; accepted only if the
              organisation's declared website or public e-mail is on the body's domain (checked in code).
  gitlab      gitlab.com groups found by domain label and acronym; accepted only if the group's description
              contains the body's domain.
Name-only matches are kept as `candidate`, never as `found`.
Writes forge-discovery.jsonl (one row per body and phase, append-only, resumable).
Polite: >= 5 s between requests to the same host, Retry-After honoured, no login except `gh` for the GitHub API.
Usage: python3 forge_discovery.py --phase selfhosted|github|gitlab [--limit N]
"""
import json, os, re, socket, subprocess, sys, time, datetime, uuid, urllib.parse, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
BODIES = os.path.join(ROOT, "mapping", "data", "cost-sharing-bodies.jsonl")
OUT = os.path.join(HERE, "forge-discovery.jsonl")
PACE = 5.0
UA = "eureuse-forge-discovery/1.0 (+https://eureuse.eu/en/contribute/)"
SUBS = ["gitlab", "git", "code", "forge", "gitea", "forgejo", "codigo", "codice", "sources", "dev"]
_last = {}

def pace(host):
    w = PACE - (time.time() - _last.get(host, 0))
    if w > 0: time.sleep(w)
    _last[host] = time.time()

def http(url, timeout=20):
    host = urllib.parse.urlparse(url).hostname
    for _ in range(3):
        pace(host)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.status, dict(r.headers), r.read(200000).decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            ra = e.headers.get("Retry-After")
            if e.code in (429, 503) and ra and ra.isdigit() and int(ra) <= 900:
                time.sleep(int(ra)); continue
            return e.code, dict(e.headers or {}), ""
        except Exception as e:
            return None, {}, type(e).__name__
    return None, {}, "retry-after"

def gh(path):
    pace("api.github.com")
    for _ in range(3):
        p = subprocess.run(["gh", "api", "-X", "GET", "-H", "Accept: application/vnd.github+json", path],
                           capture_output=True, text=True, timeout=120)
        if p.returncode == 0: return json.loads(p.stdout)
        err = (p.stderr or p.stdout).lower()
        if "rate limit" in err or "secondary" in err: time.sleep(600); continue
        return None
    return None

def host_of(u):
    h = (urllib.parse.urlparse(u if "//" in u else "https://" + u).hostname or "").lower()
    return h[4:] if h.startswith("www.") else h

def same_domain(a, b):
    a, b = host_of(a), host_of(b)
    return bool(a and b) and (a == b or a.endswith("." + b) or b.endswith("." + a))

def terms(body):
    dom = host_of(body["website"])
    label = dom.split(".")[0]
    acr = re.findall(r"\(([^)]{2,20})\)", body["name"])
    name = re.sub(r"\(.*?\)", "", body["name"]).strip()
    out = []
    for t in [label] + acr:
        t = t.strip()
        if len(t) >= 3 and t.lower() not in [o.lower() for o in out]: out.append(t)
    return dom, out, name

def resolves(h):
    try: socket.getaddrinfo(h, 443); return True
    except Exception: return False

def selfhosted(body):
    dom, _, _ = terms(body)
    tried, found = [], []
    if resolves("eureuse-%s.%s" % (uuid.uuid4().hex[:8], dom)):
        return {"status": "skipped", "note": "wildcard DNS on %s" % dom, "tried": []}
    for s in SUBS:
        h = "%s.%s" % (s, dom)
        if not resolves(h): tried.append(h + " (no DNS)"); continue
        st, hd, txt = http("https://%s/api/v4/projects?per_page=1&visibility=public" % h)
        if st == 200 and txt.lstrip().startswith("["):
            total = hd.get("X-Total") or hd.get("x-total")
            found.append({"url": "https://" + h, "kind": "gitlab", "public_projects": int(total) if total and total.isdigit() else (None if txt.strip() != "[]" else 0)})
            continue
        st2, _, txt2 = http("https://%s/api/v1/version" % h)
        if st2 == 200 and '"version"' in txt2:
            st3, _, txt3 = http("https://%s/api/v1/repos/search?limit=1" % h)
            n = None
            try: n = len(json.loads(txt3).get("data") or [])
            except Exception: pass
            found.append({"url": "https://" + h, "kind": "gitea/forgejo", "public_projects": n})
            continue
        tried.append("%s (DNS ok, API %s/%s)" % (h, st, st2))
    return {"status": "found" if found else "none-found", "found": found, "tried": tried}

def github(body):
    dom, ts, name = terms(body)
    queries = ['%s in:email type:org' % dom] + ['%s type:org' % t for t in ts] + ['"%s" in:name type:org' % name[:60]]
    logins, tried = [], []
    for q in queries:
        r = gh("search/users?per_page=5&q=" + urllib.parse.quote(q))
        tried.append(q)
        for it in (r or {}).get("items", [])[:4]:
            if it["login"] not in logins: logins.append(it["login"])
    found, cand = [], []
    for lg in logins[:6]:
        o = gh("orgs/" + lg) or {}
        site, mail = o.get("blog") or "", o.get("email") or ""
        rec = {"url": o.get("html_url") or "https://github.com/" + lg, "kind": "github",
               "public_repos": o.get("public_repos"), "declared_site": site or None, "declared_email_domain": mail.split("@")[-1] if mail else None}
        if (site and same_domain(site, dom)) or (mail and same_domain(mail.split("@")[-1], dom)):
            rec["match"] = "declared website or e-mail on %s" % dom; found.append(rec)
        elif o.get("login"):
            nm = (o.get("name") or "").lower()
            if any(t.lower() == lg.lower() or t.lower() in nm.split() for t in ts) or (name.lower() and name.lower() in nm):
                rec["match"] = "name only"; cand.append(rec)
    return {"status": "found" if found else ("candidate" if cand else "none-found"), "found": found, "candidates": cand, "tried": tried}

def gitlab(body):
    dom, ts, _ = terms(body)
    found, cand, tried = [], [], []
    for t in ts:
        st, _, txt = http("https://gitlab.com/api/v4/groups?per_page=20&search=" + urllib.parse.quote(t))
        tried.append("gitlab.com groups search=%s (%s)" % (t, st))
        try: gs = json.loads(txt) if st == 200 else []
        except Exception: gs = []
        for g in gs:
            rec = {"url": g.get("web_url"), "kind": "gitlab.com", "full_path": g.get("full_path")}
            desc = (g.get("description") or "").lower()
            if dom in desc:
                rec["match"] = "description names %s" % dom; found.append(rec)
            elif (g.get("path") or "").lower() == t.lower():
                rec["match"] = "name only"; cand.append(rec)
    return {"status": "found" if found else ("candidate" if cand else "none-found"), "found": found, "candidates": cand, "tried": tried}

PHASES = {"selfhosted": selfhosted, "github": github, "gitlab": gitlab}

def main():
    ph = sys.argv[sys.argv.index("--phase") + 1]
    lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    done = set()
    if os.path.exists(OUT):
        for l in open(OUT):
            x = json.loads(l); done.add((x["id"], x["phase"]))
    bodies = [json.loads(l) for l in open(BODIES)]
    todo = [b for b in bodies if not b.get("forges") and b.get("website") and (b["id"], ph) not in done]
    if lim: todo = todo[:lim]
    print(ph, "to check:", len(todo), flush=True)
    with open(OUT, "a") as f:
        for i, b in enumerate(todo, 1):
            res = PHASES[ph](b)
            row = {"id": b["id"], "country": b["country"], "name": b["name"], "website": b["website"],
                   "domain": host_of(b["website"]), "site_on_subpath": bool(urllib.parse.urlparse(b["website"]).path.strip("/")),
                   "phase": ph, "checked": datetime.date.today().isoformat(), **res}
            f.write(json.dumps(row, ensure_ascii=False) + "\n"); f.flush()
            if i % 10 == 0: print(ph, i, "/", len(todo), flush=True)

if __name__ == "__main__":
    main()
