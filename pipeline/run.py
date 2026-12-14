"""Run the EU Reuse Software Catalogue pipeline (all stages or a subset) in a reproducible order.
    python3 pipeline/run.py --list                 # show stages
    python3 pipeline/run.py                        # offline stages (validate, indexes, queue, site)
    python3 pipeline/run.py --all                  # everything except manual stages (network, slow)
    python3 pipeline/run.py --only access-index queue site
    python3 pipeline/run.py --from software-match
Each run appends a line to pipeline/runs.jsonl (stage, start, seconds, exit code, git commit) so the operations
log on /en/health/ can show it."""
import argparse, datetime, json, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
S = json.loads((ROOT / "pipeline" / "stages.json").read_text("utf-8"))
ids = [s["id"] for s in S["stages"]]
ap = argparse.ArgumentParser()
ap.add_argument("--list", action="store_true"); ap.add_argument("--all", action="store_true")
ap.add_argument("--only", nargs="*"); ap.add_argument("--from", dest="start"); ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()
if a.list:
    for s in S["stages"]:
        print(f"{s['id']:20} {s['track']:4} {s['kind']:9} {'net' if s['network'] else '   '} {'manual' if s.get('manual') else ''} {s.get('status','')}")
    sys.exit()
sel = a.only or (ids[ids.index(a.start):] if a.start else [s["id"] for s in S["stages"] if not s.get("manual") and not s.get("optional")] if a.all else S["default_offline"])
commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
fail = 0
for s in S["stages"]:
    if s["id"] not in sel:
        continue
    print(f"== {s['id']}: {' '.join(s['cmd'])}", flush=True)
    if a.dry_run:
        continue
    t0 = time.time(); rc = subprocess.run(s["cmd"], cwd=ROOT).returncode
    with open(ROOT / "pipeline" / "runs.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps({"stage": s["id"], "start": datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z", "seconds": round(time.time() - t0, 1), "exit": rc, "commit": commit}) + "\n")
    if rc:
        fail += 1; print(f"!! {s['id']} failed ({rc})", flush=True)
        if s["kind"] in ("check", "publish") and s["id"] in ("legal-validate", "i18n-validate"):
            sys.exit(rc)
sys.exit(1 if fail else 0)
