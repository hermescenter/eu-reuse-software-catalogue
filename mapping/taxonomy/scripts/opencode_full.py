"""Full, rate-limit-safe inventory of openCoDE (gitlab.opencode.de): every public group and every public project.
Usage: python3 opencode_full.py <outdir>. Resumable (checkpoints per page). Writes groups.json, projects.json, summary.json."""
import json, sys, time, urllib.request, urllib.error
from pathlib import Path
OUT = Path(sys.argv[1]); OUT.mkdir(parents=True, exist_ok=True)
API = "https://gitlab.opencode.de/api/v4"
UA = {"User-Agent": "eu-reuse-software-catalogue (public-sector software mapping; +https://github.com/hermescenter/eu-reuse-software-catalogue)"}

def get(url, tries=12):
    for a in range(tries):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90)
            rem = int(r.headers.get("RateLimit-Remaining", "100") or 100)
            data, nxt = json.loads(r.read()), r.headers.get("X-Next-Page", "")
            time.sleep(2 if rem > 50 else 15)
            return data, nxt
        except urllib.error.HTTPError as e:
            wait = int(e.headers.get("Retry-After", "0") or 0) or min(60 * (a + 1), 600)
            print(f"HTTP {e.code} on {url}; waiting {wait}s", flush=True); time.sleep(wait)
        except Exception as e:
            print(f"{type(e).__name__} on {url}; retry", flush=True); time.sleep(min(30 * (a + 1), 300))
    raise SystemExit(f"giving up on {url}")

def crawl(name, path, keep):
    ck = OUT / f"{name}.partial.json"
    st = json.loads(ck.read_text()) if ck.exists() else {"page": "1", "items": []}
    while st["page"]:
        data, nxt = get(f"{API}/{path}&per_page=100&page={st['page']}")
        st["items"] += [{k: d.get(k) for k in keep} for d in data]
        st["page"] = nxt
        ck.write_text(json.dumps(st)); print(name, len(st["items"]), "next", nxt or "-", flush=True)
    (OUT / f"{name}.json").write_text(json.dumps(st["items"], ensure_ascii=False, indent=0)); ck.unlink()
    return st["items"]

groups = crawl("groups", "groups?all_available=true&order_by=id", ["id", "full_path", "name", "parent_id", "description", "web_url", "created_at"])
projects = crawl("projects", "projects?visibility=public&simple=true&order_by=id&sort=asc",
                 ["id", "path_with_namespace", "name", "description", "web_url", "created_at", "last_activity_at", "topics", "star_count", "forks_count"])
top = {}
for p in projects:
    t = p["path_with_namespace"].split("/")[0]
    top[t] = top.get(t, 0) + 1
(OUT / "summary.json").write_text(json.dumps({"groups": len(groups), "projects": len(projects), "top_level_namespaces": len(top),
    "projects_per_top_namespace": dict(sorted(top.items(), key=lambda x: -x[1]))}, ensure_ascii=False, indent=1))
print("done", len(groups), len(projects))
