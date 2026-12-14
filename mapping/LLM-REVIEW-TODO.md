# TODO: run every mapping dataset through ALL LLMs (open)

Status 2026-12-11. Rule (METHODOLOGY §4): each entity must be queried with at least two independent LLMs using the identical prompt (`prompt-entity.md`), every URL verified, differences published.

| Group | Countries | Done | Missing |
|---|---|---|---|
| A | DE AT NL BE LU FR | ChatGPT, DeepSeek | Gemini, Mistral (unreachable) |
| B | IT ES PT MT CY GR | ChatGPT | Gemini (unreachable), DeepSeek, Mistral, others |
| C | SE DK FI EE LV LT IE PL CZ SK HU SI HR RO BG | ChatGPT + GitHub org search | Gemini (unreachable), DeepSeek, Mistral, others |

Blocker: `gemini.google.com` fails in the shared Chrome with `ERR_PROXY_CONNECTION_FAILED`; Mistral also unreachable at last attempt. The owner must fix proxy/login access.

When an LLM becomes available: run it on groups A–C with the same prompt, log raw answers in `mapping/data/llm-log/`, verify each URL, record `llm_runs` and conflicts, update hallucination rates.
Also pending: human spot-check ≥10% per country; replace group-C city lists (author estimates) with official statistics.

## LLM sweep 2026-12-12 (country-level, shared Chrome)

One identical prompt per jurisdiction (27 states + EU) listing what we already know and asking for missing catalogues, initiatives, in-house companies, top-10 city forges and associations. Raw answers: `data/llm-log/sweep-<llm>-<CC>.json`; candidates and code verification: `data/llm-sweep-candidates.jsonl`; totals: `data/llm-sweep-summary.json`.

| LLM | Jurisdictions answered | Proposed URLs | Verified (reachable + name match) | New verified | Dead (404/no DNS) | Dead rate |
|---|---|---|---|---|---|---|
| chatgpt | 7/28 | 134 | 116 | 54 | 8 | 0.06 |
| gemini | 28/28 | 544 | 434 | 162 | 25 | 0.046 |
| grok | 15/28 | 242 | 202 | 53 | 9 | 0.037 |
| qwen | 10/28 | 295 | 230 | 182 | 40 | 0.136 |

**Not usable in this run (owner action needed):**

- chatgpt: logged out mid-run (redirect to auth/login after 7 jurisdictions); needs Fabio to log in again
- grok: free-tier limit reached after 15 jurisdictions; resume when the quota resets
- zai (GLM): agent mode answered IT with research notes, no JSON; then 'concurrent conversation limit' and 'daily usage quota exhausted'
- qwen: works but slow (5-25 min per answer with thinking); stopped after 10 jurisdictions to close the run
- deepseek: logged out in the shared Chrome (sign-in page); needs Fabio to log in
- mistral: Le Chat redirects to 'Vibe Work' agent mode; no answer captured in 45 s
- kimi: prompt not sent (editor does not accept Enter/insertText)
- perplexity: login wall
- copilot: login wall (Microsoft account)

**Jurisdictions still to run per LLM:** chatgpt: PT PL SE DK FI EE LV LT IE CZ SK HU SI HR RO BG GR CY MT LU EU; gemini: none; grok: IE CZ SK HU SI HR RO BG GR CY MT LU EU; qwen: DK FI EE LV LT IE CZ SK HU SI HR RO BG GR CY MT LU EU

Verification is automatic (HTTP from datacenter, then residential; GitHub API for forge orgs; name match against page title/text). `verified` candidates still need human review before entering `deep-*.jsonl`.

## Pending re-runs after re-login (2026-12-14)
`mapping/llm-sweep/pending.jsonl` lists every model × jurisdiction still to run (ChatGPT: 21, DeepSeek: 28), blocked until the owner logs in again in the shared Chrome. After the runs: `python3 mapping/llm-sweep/sweep_verify.py` then `python3 pipeline/run.py` to reprocess the pipeline.
