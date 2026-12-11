# TODO: run every mapping dataset through ALL LLMs (open)

Status 2026-12-11. Rule (METHODOLOGY §4): each entity must be queried with at least two independent LLMs using the identical prompt (`prompt-entity.md`), every URL verified, differences published.

| Group | Countries | Done | Missing |
|---|---|---|---|
| A | DE AT NL BE LU FR | ChatGPT, DeepSeek (partial: 8-9 of 12 files at last check) | Gemini, Mistral; group still being merged |
| B | IT ES PT MT CY GR | ChatGPT | Gemini (unreachable), DeepSeek, Mistral, others |
| C | SE DK FI EE LV LT IE PL CZ SK HU SI HR RO BG | ChatGPT + GitHub org search | Gemini (unreachable), DeepSeek, Mistral, others |

Blocker: `gemini.google.com` fails in the shared Chrome with `ERR_PROXY_CONNECTION_FAILED`; Mistral also unreachable at last attempt. The owner must fix proxy/login access.

When an LLM becomes available: run it on groups A–C with the same prompt, log raw answers in `mapping/data/llm-log/`, verify each URL, record `llm_runs` and conflicts, update hallucination rates.
Also pending: human spot-check ≥10% per country; replace group-C city lists (author estimates) with official statistics.
