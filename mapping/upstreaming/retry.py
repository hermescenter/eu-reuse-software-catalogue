"""#39 phase 0: second reading of the forks that failed in divergence.jsonl, for causes we can fix.

Two retryable kinds (see classify.py `error_kind`):
  - `dot-git-suffix`: the declared URL ended in ".git", so `GET /repos/owner/repo.git` gave 404 (our bug, fixed in
    divergence.py); retried without the suffix;
  - `network`: "error connecting to api.github.com" during the first run.
Not retried: `no-common-ancestor` (unrelated histories: a fact, not a failure), `compare-not-found` and plain
`not-found` (repository or branch gone/private).
Writes retries.jsonl (append-only, resumable; first readings in divergence.jsonl are kept as they are).
Polite: same 5 s pacing as divergence.py, and a hard cap on requests per run.
Usage: python3 retry.py [--max-requests 50]
"""
import json, os, sys
import divergence as D
from classify import error_kind

OUT = os.path.join(D.HERE, "retries.jsonl")

def main():
    cap = int(sys.argv[sys.argv.index("--max-requests") + 1]) if "--max-requests" in sys.argv else 50
    done = set()
    if os.path.exists(OUT):
        done = {json.loads(l)["fork"].lower() for l in open(OUT)}
    ok = set(); failed = {}
    for l in open(D.OUT):
        r = json.loads(l)
        if r["status"] in ("unreadable", "compare-failed"): failed[r["fork"]] = r
        else: ok.add(r["fork"].lower())
    todo = []
    for full, r in failed.items():
        kind = error_kind(r)
        n = D.norm(full)
        if kind in ("dot-git-suffix", "network") and n.lower() not in done and n.lower() not in ok:
            todo.append((0 if kind == "network" else 1, n, r, kind))
    todo.sort(key=lambda t: (t[0], t[1].lower()))
    print("retryable:", len(todo), "already retried:", len(done), "request cap:", cap, flush=True)
    n_rows = 0
    with open(OUT, "a") as f:
        for _, full, r, kind in todo:
            if D.REQUESTS[0] + 2 > cap: break
            row = D.read_fork(full, r["software_id"], r["upstream_relation_to"])
            row["retry_of"] = {"fork": r["fork"], "error_kind": kind, "first_checked": r.get("checked")}
            f.write(json.dumps(row, ensure_ascii=False) + "\n"); f.flush(); n_rows += 1
    print("retried:", n_rows, "requests:", D.REQUESTS[0], "left for a later run:", len(todo) - n_rows, flush=True)

if __name__ == "__main__":
    main()
