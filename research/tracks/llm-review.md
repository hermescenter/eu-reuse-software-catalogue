# Track Q — LLM cross-review

Every dataset is queried with **every available LLM**, using the identical prompt (`mapping/prompt-entity.md` or the sweep prompt in `mapping/data/llm-log/`). LLM output is a lead, never evidence.

1. Save the raw answer: `mapping/data/llm-log/<track>-<model>-<CC>-<date>.json` with model name/version, date, prompt hash.
2. Extract proposals to `mapping/data/llm-sweep-candidates.jsonl` (`country, kind, name, url, proposed_by[]`).
3. Verify each URL in code (track X ladder) and by name match; only verified items enter datasets, with `llm_runs[]` noting which models proposed them.
4. Publish per-model statistics (proposed, verified, dead/hallucinated, new). Status of missing models: `mapping/LLM-REVIEW-TODO.md`.
