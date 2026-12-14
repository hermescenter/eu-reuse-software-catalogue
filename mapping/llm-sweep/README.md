# LLM sweep scripts (track Q)

`sweep.py` sends the same per-country prompt to LLM web UIs in a logged-in Chrome driven over CDP (`cdp.py`, `llm.py`) and saves raw answers to `mapping/data/llm-log/sweep-<llm>-<CC>.json`. `sweep_verify.py` extracts the proposals to `mapping/data/llm-sweep-candidates.jsonl`, checks every URL (datacenter, then residential route; name match on title/text) and writes `mapping/data/llm-sweep-summary.json`. `known_by_cc.json` is the "already known" list used to flag new items.
Paths assume a scratch working dir (`<WORKDIR>`) and a local CDP endpoint; adapt them. Use your own browser session; never commit cookies or credentials. Missing runs per model: `mapping/LLM-REVIEW-TODO.md`.

`run_pending.py <model> [CC,CC]` runs the rows of `pending.jsonl` for one model, one jurisdiction at a time (calls `sweep.py`), and rewrites `pending.jsonl` after every run (`status` done/failed, `reason`, `date`, `chars`); it stops a model after a rate-limit message or 3 consecutive failures. Run it from `<WORKDIR>` under `flock -s /var/lock/chrome-condiviso.lock` so the shared Chrome is not restarted mid-run.
