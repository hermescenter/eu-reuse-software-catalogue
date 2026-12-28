"""#39 phase 2, reading step: merge the per-batch readings of divergent forks into analysis.jsonl.

Input : a directory of NNN.json files, one list of fork readings per batch (LLM, commit messages and patches read
        through the GitHub API), and divergence.jsonl.
Output: analysis.jsonl (one row per fork) and analysis-summary.json.
Checks in code: vocabulary, GitHub commit URLs only, fork known in divergence.jsonl, no e-mail addresses.
Security-related candidate changes are NOT published one by one: a fix missing upstream points at a weakness of the
original project. Rows only say how many were withheld; the details go to --private (outside git), to be reported
through the private channel of each project once agreed.
Usage: python3 merge_analysis.py <dir> --private <file outside the repository>
"""
import collections, glob, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VOC = {"yes", "partly", "no", "unknown"}
SEC = re.compile(r"secur|vulnerab|inject|\bXSS\b|\bCSRF\b|\bXXE\b|\bCVE|exploit|harden|unauthori[sz]ed|bypass|\bSSRF\b", re.I)
MAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")

def sentences(t):
    return re.split(r"(?<=[.!?])\s+", t or "")

def main():
    src, private = sys.argv[1], sys.argv[sys.argv.index("--private") + 1]
    if os.path.abspath(private).startswith(os.path.dirname(os.path.dirname(HERE)) + os.sep):
        sys.exit("--private must be outside the repository")
    known = {json.loads(l)["fork"] for l in open(os.path.join(HERE, "divergence.jsonl"))}
    rows, held, dropped = {}, [], collections.Counter()
    for p in sorted(glob.glob(os.path.join(src, "*.json"))):
        for x in json.load(open(p)):
            if x.get("fork") not in known or x.get("upstreamable") not in VOC or MAIL.search(json.dumps(x)):
                dropped["invalid row"] += 1; continue
            keep, sec = [], []
            for c in x.pop("candidate_changes", None) or []:
                c["commit_urls"] = [u for u in c.get("commit_urls") or [] if re.match(r"https://github\.com/[^/]+/[^/]+/commit/[0-9a-f]{7,40}$", u)]
                if c.get("kind") == "security" or SEC.search((c.get("title") or "") + " " + (c.get("why") or "")): sec.append(c)
                elif not c["commit_urls"]: dropped["candidate without a commit URL"] += 1
                else: keep.append(c)
            if sec: held.append({"fork": x["fork"], "upstream": x.get("upstream"), "summary_en": x.get("summary_en"), "why": x.get("why"), "changes": sec})
            for k in ("summary_en", "why"):
                x[k] = " ".join(s for s in sentences(x.get(k)) if not SEC.search(s)) or None
            x["classes"] = [c for c in x.get("classes") or [] if c != "security"]
            x.pop("evidence", None)
            x["candidate_changes"] = keep
            if sec: x["security_changes_withheld"] = len(sec)
            rows[x["fork"]] = {k: v for k, v in x.items() if v is not None}
    with open(os.path.join(HERE, "analysis.jsonl"), "w") as f:
        for k in sorted(rows, key=str.lower): f.write(json.dumps(rows[k], ensure_ascii=False) + "\n")
    with open(private, "w") as f: json.dump(held, f, ensure_ascii=False, indent=1)
    os.chmod(private, 0o600)
    R = list(rows.values()); C = collections.Counter
    ups = C(x["upstream"] for x in R for _ in x["candidate_changes"])
    S = {"forks_read": len(R), "selection": "the 240 non-archived forks with 3 or more commits ahead and the most commits ahead (first reading, 25/12/2026)",
         "upstreamable": dict(C(x["upstreamable"] for x in R)), "classes": dict(C(c for x in R for c in x["classes"]).most_common()),
         "candidate_changes": sum(len(x["candidate_changes"]) for x in R),
         "candidates_by_kind": dict(C(c.get("kind") for x in R for c in x["candidate_changes"]).most_common()),
         "candidates_by_effort": dict(C(c.get("effort") for x in R for c in x["candidate_changes"]).most_common()),
         "already_proposed_upstream": sum(1 for x in R if x.get("already_proposed_upstream") is True),
         "security_changes_withheld": sum(x.get("security_changes_withheld", 0) for x in R),
         "upstreams_with_most_candidates": ups.most_common(20), "dropped": dict(dropped),
         "model": sorted({x["model"] for x in R}), "date": sorted({x["date"] for x in R}),
         "method": "commit messages and some patches read by an LLM through the GitHub API; not checked by a second model nor by the maintainers"}
    json.dump(S, open(os.path.join(HERE, "analysis-summary.json"), "w"), ensure_ascii=False, indent=1)
    print(json.dumps(S, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
