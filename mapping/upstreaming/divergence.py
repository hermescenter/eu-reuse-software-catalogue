"""Phase 0 of #39: how far each declared GitHub fork has drifted from its upstream.

For every fork in mapping/software/relations.jsonl (type "fork", fork repository on github.com):
  1. GET /repos/{fork}            -> parent, default branches, pushed_at, archived
  2. GET /repos/{parent}/compare/{parent_branch}...{fork_owner}:{fork_branch}
                                   -> ahead_by, behind_by, status, files touched by the commits ahead
Writes mapping/upstreaming/divergence.jsonl (one line per fork, append-only, resumable).
No LLM. Polite: >= 5 s between requests to api.github.com (AGENTS.md rule 5). Needs `gh auth`.
Failed rows are never rewritten here: retry.py re-reads them into retries.jsonl, and classify.py lets a retry
supersede the first reading.
Usage: python3 divergence.py [--limit N]
"""
import json, os, subprocess, sys, time, datetime

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(HERE, "divergence.jsonl")
PACE = 5.0
_last = [0.0]
REQUESTS = [0]

def gh(path):
    wait = PACE - (time.time() - _last[0])
    if wait > 0: time.sleep(wait)
    _last[0] = time.time()
    REQUESTS[0] += 1
    for attempt in range(3):
        p = subprocess.run(["gh", "api", "-H", "Accept: application/vnd.github+json", path],
                           capture_output=True, text=True, timeout=120)
        if p.returncode == 0:
            return json.loads(p.stdout), None
        err = (p.stderr or p.stdout).strip()[:300]
        if "rate limit" in err.lower() or "secondary" in err.lower():
            time.sleep(600); continue
        return None, err
    return None, "rate-limited"

def forks():
    seen = {}
    for l in open(os.path.join(ROOT, "mapping/software/relations.jsonl")):
        r = json.loads(l)
        if r.get("type") != "fork": continue
        ev = (r.get("evidence_url") or "").rstrip("/")
        if not ev.startswith("https://github.com/"): continue
        full = norm("/".join(ev.split("/")[3:5]))
        if full.count("/") == 1: seen.setdefault(full, r)
    return seen

def norm(full):
    """owner/repo without a trailing .git (a declared URL ending in .git gave 404 on 237 rows of the first run)."""
    return full[:-4] if full.endswith(".git") else full

def read_fork(full, rel_from, rel_to):
    """One fork: 1 request (repos) + 1 request (compare) when it is still a fork."""
    row = {"fork": full, "fork_url": "https://github.com/" + full, "software_id": rel_from,
           "upstream_relation_to": rel_to, "checked": datetime.date.today().isoformat(),
           "method": "GitHub REST: repos + compare (fork default branch vs parent default branch)"}
    repo, err = gh("repos/" + full)
    if repo is None:
        row.update(status="unreadable", error=err)
    elif not repo.get("parent"):
        row.update(status="not-a-fork-now", pushed_at=repo.get("pushed_at"))
    else:
        par = repo["parent"]
        row.update(upstream=par["full_name"], upstream_url=par["html_url"],
                   upstream_archived=par.get("archived"), fork_archived=repo.get("archived"),
                   fork_pushed_at=repo.get("pushed_at"), fork_created_at=repo.get("created_at"),
                   fork_branch=repo.get("default_branch"), upstream_branch=par.get("default_branch"),
                   fork_stars=repo.get("stargazers_count"))
        cmp_, err = gh("repos/%s/compare/%s...%s:%s" % (par["full_name"], par["default_branch"],
                                                         repo["owner"]["login"], repo["default_branch"]))
        if cmp_ is None:
            row.update(status="compare-failed", error=err)
        else:
            files = cmp_.get("files") or []
            commits = cmp_.get("commits") or []
            row.update(status=cmp_.get("status"), ahead_by=cmp_.get("ahead_by"), behind_by=cmp_.get("behind_by"),
                       files_changed=len(files), files_truncated=len(files) >= 300,
                       files=[{"f": x["filename"], "s": x["status"], "a": x.get("additions"), "d": x.get("deletions")} for x in files[:300]],
                       last_ahead_commit=(commits[-1]["commit"]["committer"]["date"] if commits else None))
    return row

def main():
    lim = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    done = set()
    if os.path.exists(OUT):
        for l in open(OUT): done.add(norm(json.loads(l)["fork"]))
    todo = [(k, v) for k, v in sorted(forks().items()) if k not in done]
    if lim: todo = todo[:lim]
    print("forks to read:", len(todo), "already done:", len(done), flush=True)
    with open(OUT, "a") as f:
        for i, (full, rel) in enumerate(todo, 1):
            row = read_fork(full, rel["from"], rel["to"])
            f.write(json.dumps(row, ensure_ascii=False) + "\n"); f.flush()
            if i % 50 == 0: print(i, "/", len(todo), flush=True)

if __name__ == "__main__":
    main()
