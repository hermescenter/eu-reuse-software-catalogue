"""Run pending sweeps for one model, one jurisdiction at a time; update pending.jsonl after each run."""
import json, os, subprocess, sys, time, fcntl
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repository root
PEND = os.path.join(ROOT, "mapping", "llm-sweep", "pending.jsonl")
REPO = os.path.join(ROOT, "mapping", "data", "llm-log")
PY = sys.executable
PAUSE = {"deepseek": 180, "grok": 300, "qwen": 300}  # seconds between jurisdictions
def update(model, cc, **kw):
    with open("pending.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        rows = [json.loads(l) for l in open(PEND) if l.strip()]
        for r in rows:
            if r["model"] == model and r["country"] == cc:
                r.update(kw); r.pop("blocked_by", None) if kw.get("status") == "done" else None
        with open(PEND + ".tmp", "w") as f:
            for r in rows: f.write(json.dumps(r, ensure_ascii=False) + "\n")
        os.replace(PEND + ".tmp", PEND)
model = sys.argv[1]; only = sys.argv[2].split(",") if len(sys.argv) > 2 else None
todo = [json.loads(l)["country"] for l in open(PEND) if l.strip() and json.loads(l)["model"] == model and json.loads(l)["status"] not in ("done", "blocked")]  # blocked = never retry automatically (e.g. account suspended)
if only: todo = [c for c in todo if c in only]
fails = 0
for cc in todo:
    out = f"{REPO}/sweep-{model}-{cc}.json"
    p = subprocess.run([PY, "sweep.py", model, cc], capture_output=True, text=True, timeout=3600)
    log = (p.stdout + p.stderr).strip().splitlines()
    msg = log[-1] if log else f"exit {p.returncode}"
    print(time.strftime("%H:%M:%S"), msg, flush=True)
    if os.path.exists(out) and len(json.load(open(out))["raw"]) < 100:
        msg = f"{model} {cc} ERR answer too short ({len(json.load(open(out))['raw'])} chars), discarded"; print(msg, flush=True); os.remove(out)
    if os.path.exists(out):
        raw = json.load(open(out))["raw"]
        update(model, cc, status="done", date=time.strftime("%Y-%m-%d"), chars=len(raw)); fails = 0
    else:
        reason = msg.split(" ", 2)[-1] if msg.startswith(model) else msg
        update(model, cc, status="failed", reason=reason[:200], date=time.strftime("%Y-%m-%d")); fails += 1
        if "SUSPENDED" in reason or "LOGGED OUT" in reason or "rate-limited" in reason or "limit reached" in reason.lower() or fails >= 3:
            print(model, "STOP after", fails, "failures:", reason, flush=True); break
        time.sleep(90)
    time.sleep(PAUSE.get(model, 20))  # human pace; DeepSeek's risk control reacts to bursts
