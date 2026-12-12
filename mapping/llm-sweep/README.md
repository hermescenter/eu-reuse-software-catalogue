# LLM sweep scripts (track Q)

`sweep.py` sends the same per-country prompt to LLM web UIs in a logged-in Chrome driven over CDP (`cdp.py`, `llm.py`) and saves raw answers to `mapping/data/llm-log/sweep-<llm>-<CC>.json`. `sweep_verify.py` extracts the proposals to `mapping/data/llm-sweep-candidates.jsonl`, checks every URL (datacenter, then residential route; name match on title/text) and writes `mapping/data/llm-sweep-summary.json`. `known_by_cc.json` is the "already known" list used to flag new items.
Paths assume a scratch working dir (`<WORKDIR>`) and a local CDP endpoint; adapt them. Use your own browser session; never commit cookies or credentials. Missing runs per model: `mapping/LLM-REVIEW-TODO.md`.
