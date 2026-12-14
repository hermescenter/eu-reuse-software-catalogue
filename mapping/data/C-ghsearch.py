"""Second, independent tool: GitHub org search by entity name. Adds low-confidence candidate evidence to entities-C.jsonl (ownership NOT verified)."""
import json, re, subprocess, time, unicodedata, datetime
def norm(s): return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", s.lower()).encode("ascii", "ignore").decode())
R = [json.loads(l) for l in open("entities-C.jsonl")]; today = datetime.date.today().isoformat(); n = 0
for r in R:
    base = re.sub(r"\(.*", "", r["name"]).strip()
    if r["level"] == "national": base = base.split(" ")[0] + " government digital"
    q = base.replace(" ", "+")
    p = subprocess.run(["gh", "api", f"search/users?q={q}+type:org&per_page=5"], capture_output=True, text=True)
    time.sleep(2.2)
    if p.returncode: continue
    toks = [norm(t) for t in re.split(r"[ ,()/;-]+", re.sub(r"\(.*", "", r["name"])) if len(t) > 3]
    for it in json.loads(p.stdout).get("items", []):
        if norm(it["login"]) and any(t in norm(it["login"]) for t in toks) and it["html_url"] not in r["forge_urls"]:
            d = json.loads(subprocess.run(["gh", "api", f"users/{it['login']}"], capture_output=True, text=True).stdout or "{}")
            if d.get("public_repos", 0) > 0:
                r["evidence"].append({"url": it["html_url"], "type": "github-org-search-candidate", "date": today, "confidence": "low", "found_by": "github-search", "public_repos": d["public_repos"], "blog": d.get("blog")})
                if r["oss_status"] == "unknown": r["oss_status"] = "candidate"
                n += 1
    r["llm_runs"].append({"model": "github-org-search(tool)", "date": today})
open("entities-C.jsonl", "w").write("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in R)); print("candidates", n)
