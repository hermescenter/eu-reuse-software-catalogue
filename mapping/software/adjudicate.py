#!/usr/bin/env python3
"""Automated adjudication of candidate software matches (#24): no human review.

For every candidate relation in relations.jsonl (same / mirror / same-name-different-software):
  1. forge evidence for both repositories (GitHub via gh, GitLab v4; polite pacing): description, homepage,
     fork parent, mirror flag, created date, last 100 commit SHAs;
  2. rules in code: shared commits -> same codebase (identical head: mirror; otherwise fork);
     GitHub fork parent pointing at the other -> fork;
  3. otherwise an LLM (claude -p, JSON schema, batches of 15 pairs) judges from both records:
     same software in another repository / different software with the same name / unclear.
Output: adjudications.jsonl (one row per pair, resumable). build_software.py applies it.
Run: python3 mapping/software/adjudicate.py [--limit N] [--no-llm]
"""
import argparse, json, os, re, subprocess, sys, time, urllib.parse
from concurrent.futures import ThreadPoolExecutor
import collections, threading
_HOST_LOCK = collections.defaultdict(threading.Lock)   # one request at a time per host (>=5 s pacing in common.fetch)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "harvest"))
import common  # noqa: E402

OUT = os.path.join(HERE, "adjudications.jsonl")
CACHE = os.path.join(HERE, "raw", "adjudicate")
CWD = os.path.join(HERE, "raw", "_claude_cwd")     # empty dir: claude -p in a huge dir eats RAM
MODEL = os.environ.get("ADJUDICATE_MODEL", "claude-sonnet-5-5")
TODAY = time.strftime("%Y-%m-%d")
os.makedirs(CACHE, exist_ok=True); os.makedirs(CWD, exist_ok=True)


def cached(key, fn):
    p = os.path.join(CACHE, re.sub(r"[^A-Za-z0-9._-]", "_", key)[:180] + ".json")
    if os.path.exists(p):
        return json.load(open(p))
    v = fn()
    if not v.get("error"): json.dump(v, open(p, "w"))      # errors are retried next run
    return v


def gh(path):
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True, timeout=120)
    if r.returncode != 0:
        if "rate limit" in r.stderr.lower(): time.sleep(900); return gh(path)
        return None
    try: return json.loads(r.stdout)
    except Exception: return None


def repo_info(url):
    """Forge facts about one repository URL, or {'forge': None} if not a supported forge."""
    k = common.norm_repo(url or "")
    if not k: return {"forge": None}
    host, _, path = k.partition("/")
    if host == "github.com" and path.count("/") == 1:
        def f():
            r = gh(f"repos/{path}")
            if not r: return {"forge": "github", "error": "not found"}
            c = gh(f"repos/{path}/commits?per_page=100") or []
            readme = subprocess.run(["gh", "api", f"repos/{path}/readme", "-H", "Accept: application/vnd.github.raw"],
                                    capture_output=True, text=True, timeout=60).stdout[:1500]
            return {"forge": "github", "full_name": r.get("full_name"), "description": r.get("description"), "homepage": r.get("homepage"),
                    "fork": r.get("fork"), "parent": (r.get("parent") or {}).get("full_name"), "source": (r.get("source") or {}).get("full_name"),
                    "mirror_url": r.get("mirror_url"), "created": r.get("created_at"), "pushed": r.get("pushed_at"),
                    "licence": (r.get("license") or {}).get("spdx_id"), "owner_type": (r.get("owner") or {}).get("type"),
                    "commits": [x["sha"] for x in c if isinstance(x, dict) and x.get("sha")], "readme": common.mask(readme)}
        return cached("gh_" + path, f)
    if "gitlab" in host or host in ("code.europa.eu", "git.opencode.de") or host.startswith(("git.", "forge", "code.")):
        def f():
            base = "https://" + host; enc = urllib.parse.quote(path, safe="")
            res = False
            st, b = common.fetch(f"{base}/api/v4/projects/{enc}", timeout=40, retries=2)
            if st in (0, 403, 429, 503):
                res = True; st, b = common.fetch(f"{base}/api/v4/projects/{enc}", timeout=40, retries=1, residential=True)
            if st != 200: return {"forge": "gitlab", "error": f"HTTP {st}"}
            try: r = json.loads(b)
            except ValueError: return {"forge": None, "error": "not a GitLab API (HTML answer)"}   # e.g. forge.* hosts that are not GitLab
            st, b = common.fetch(f"{base}/api/v4/projects/{r['id']}/repository/commits?per_page=100", timeout=40, retries=2, residential=res)
            c = json.loads(b) if st == 200 else []
            return {"forge": "gitlab", "full_name": r.get("path_with_namespace"), "description": r.get("description"),
                    "fork": bool(r.get("forked_from_project")), "parent": (r.get("forked_from_project") or {}).get("web_url"),
                    "mirror_url": r.get("import_url") if r.get("mirror") else None, "created": r.get("created_at"),
                    "pushed": r.get("last_activity_at"), "commits": [x["id"] for x in c if isinstance(x, dict) and x.get("id")]}
        with _HOST_LOCK[host]:
            return cached("gl_" + k, f)
    return {"forge": None}


def rules(a, b, ia, ib):
    ca, cb = ia.get("commits") or [], ib.get("commits") or []
    if ca and cb:
        shared = len(set(ca) & set(cb))
        if shared:
            if ca[0] == cb[0]:
                return {"decision": "mirror", "method": f"identical head commit, {shared} shared commits"}
            return {"decision": "fork", "method": f"{shared} shared commits, heads differ"}
    for x, y in ((ia, ib), (ib, ia)):
        if x.get("parent") and y.get("full_name") and (x["parent"] == y["full_name"] or str(x["parent"]).endswith("/" + y["full_name"])):
            return {"decision": "fork", "method": "forge fork parent"}
        if x.get("source") and x.get("source") == y.get("full_name"):
            return {"decision": "fork", "method": "forge fork source"}
    return None


SCHEMA = {"type": "object", "additionalProperties": False, "required": ["pairs"],
          "properties": {"pairs": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                         "required": ["id", "decision", "reason"],
                         "properties": {"id": {"type": "string"},
                                        "decision": {"type": "string", "enum": ["same_software", "different_software", "unclear"]},
                                        "reason": {"type": "string", "description": "max 25 words, citing the facts used"}}}}}}
PROMPT = """You decide whether two software records from European public-sector catalogues are the SAME software (same product: the same codebase re-uploaded, a copy without git history, a packaging or deployment of that product by another body) or DIFFERENT software that happen to share a name.
Use only the facts given (names, owners, descriptions, homepages, licences, README heads, dates). The two repositories share NO commits in their latest 100 (or commits could not be read). Generic names (workflows, templates, website, portal) owned by unrelated bodies are usually different software. Same upstream product names (e.g. a well-known open-source product) with matching descriptions are the same software.
If the facts are not enough, answer unclear. Answer for every pair id."""


def ask(batch):
    cmd = ["claude", "-p", "--output-format", "json", "--json-schema", json.dumps(SCHEMA), "--model", MODEL, "--tools", ""]
    txt = PROMPT + "\n\n" + "\n\n".join(json.dumps(p, ensure_ascii=False) for p in batch)
    for attempt in range(3):
        try:
            r = subprocess.run(cmd, input=txt, capture_output=True, text=True, timeout=900, cwd=CWD)
            d = json.loads(r.stdout)
            if not d.get("is_error") and d.get("structured_output"):
                return d["structured_output"]["pairs"]
            err = str(d.get("result"))
        except Exception as ex:
            err = str(ex)
        time.sleep(600 if re.search(r"limit|quota|overloaded", err, re.I) else 30)
    return []


def brief(s, info):
    return {"name": s.get("canonical_name"), "repo": s.get("upstream_repo"), "homepage": s.get("homepage"),
            "licence": s.get("licence_families"), "maintainers": [m.get("name") for m in s.get("maintainers") or []][:3],
            "countries": s.get("countries"), "catalogues": s.get("catalogues")[:4],
            "description": (info.get("description") or "")[:300], "created": info.get("created"), "readme_head": (info.get("readme") or "")[:800]}


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--limit", type=int, default=0); ap.add_argument("--no-llm", action="store_true")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    sw = {}
    for l in open(os.path.join(HERE, "software.jsonl"), encoding="utf-8"):
        s = json.loads(l); sw[s["sw_id"]] = s
    cands = [json.loads(l) for l in open(os.path.join(HERE, "relations.jsonl"), encoding="utf-8")]
    cands = [r for r in cands if r.get("status") == "candidate" and r["from"] in sw and r["to"] in sw]
    done = set()
    if os.path.exists(OUT):
        for l in open(OUT, encoding="utf-8"):
            r = json.loads(l); done.add((r["from"], r["to"]))
    todo = [r for r in cands if (r["from"], r["to"]) not in done]
    if a.limit: todo = todo[:a.limit]
    print(f"{len(todo)} candidate pairs to adjudicate", flush=True)

    def facts(r):
        out = [r]
        for side in ("from", "to"):
            try: out.append(repo_info(sw[r[side]].get("upstream_repo")))
            except Exception as ex: out.append({"forge": None, "error": f"{type(ex).__name__}: {str(ex)[:80]}"})   # one bad host must not stop the run
        return tuple(out)
    pending = []
    def write(row):
        with open(OUT, "a", encoding="utf-8") as f: f.write(json.dumps(row, ensure_ascii=False) + "\n")
    def flush():
        if a.no_llm or not pending: pending.clear(); return
        batch = [{"id": str(i), "A": brief(sw[r["from"]], ia), "B": brief(sw[r["to"]], ib),
                  "commits_read": bool(ia.get("commits")) and bool(ib.get("commits"))} for i, (r, ia, ib) in enumerate(pending)]
        ans = {x["id"]: x for x in ask(batch)}
        for i, (r, ia, ib) in enumerate(pending):
            x = ans.get(str(i))
            if not x: continue
            write({"from": r["from"], "to": r["to"], "candidate_type": r["type"], "candidate_method": r["method"],
                   "decision": x["decision"], "method": "LLM judgement (no shared commits" + ("" if batch[i]["commits_read"] else ", commits not readable") + ")",
                   "reason": x["reason"], "model": MODEL, "date": TODAY})
        print(f"{time.strftime('%H:%M:%S')} LLM batch {len(pending)}: " + ", ".join(f"{k}={sum(1 for v in ans.values() if v['decision'] == k)}" for k in ("same_software", "different_software", "unclear")), flush=True)
        pending.clear()
    n = 0
    with ThreadPoolExecutor(a.workers) as ex:
        for r, ia, ib in ex.map(facts, todo):
            n += 1
            d = rules(sw[r["from"]], sw[r["to"]], ia, ib)
            if d:
                write({"from": r["from"], "to": r["to"], "candidate_type": r["type"], "candidate_method": r["method"], **d,
                       "evidence": [sw[r["from"]].get("upstream_repo"), sw[r["to"]].get("upstream_repo")], "date": TODAY})
            else:
                pending.append((r, ia, ib))
                if len(pending) >= 15: flush()
            if n % 200 == 0: print(f"{time.strftime('%H:%M:%S')} {n}/{len(todo)}", flush=True)
    flush()


if __name__ == "__main__":
    main()
