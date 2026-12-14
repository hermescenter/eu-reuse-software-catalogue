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
| chatgpt | 28/28 | 552 | 442 | 169 | 33 | 0.060 |
| gemini | 28/28 | 544 | 434 | 163 | 25 | 0.046 |
| grok | 15/28 | 242 | 203 | 55 | 9 | 0.037 |
| qwen | 10/28 | 295 | 230 | 182 | 40 | 0.136 |
| deepseek | 20/28 | 203 | 125 | 57 | 33 | 0.163 |

Totals after the 2026-12-14 re-runs: 1,681 candidates (was 1,145), 1,293 verified (was 917), 590 verified and not already known (was 428); 134 URLs proposed by more than one LLM (was 60).

**Not usable in this run (owner action needed):**

- chatgpt: logged out mid-run on 2026-12-12 after 7 jurisdictions; after the owner's re-login the remaining 21 ran on 2026-12-14 (CZ and IE first stopped after '[' and were re-run successfully)
- grok: free-tier limit reached after 15 jurisdictions; resume when the quota resets
- zai (GLM): agent mode answered IT with research notes, no JSON; then 'concurrent conversation limit' and 'daily usage quota exhausted'
- qwen: works but slow (5-25 min per answer with thinking); stopped after 10 jurisdictions to close the run
- deepseek: after the owner's re-login 20/28 ran on 2026-12-14 (AT–MT); logged out again mid-run (sign-in page asking for account e-mail verification); NL PL PT RO SE SI SK EU still missing, owner action needed **Update 2026-12-14 (eu-reuse #19): the DeepSeek web account is SUSPENDED until 2026-12-21 09:53 for 'violation of user policies' (automated use of the web UI). Do not automate the DeepSeek web UI again; run the 8 missing jurisdictions through the official API (or an API provider) when a key is available.** Remaining logouts before that were also caused by split routing (chat via home, risk-control service fengkongcloud.com via datacenter), fixed in the shared Chrome PAC.
- mistral: Le Chat redirects to 'Vibe Work' agent mode; no answer captured in 45 s
- kimi: prompt not sent (editor does not accept Enter/insertText)
- perplexity: login wall
- copilot: login wall (Microsoft account)

**Jurisdictions still to run per LLM:** chatgpt: none; gemini: none; deepseek: NL PL PT RO SE SI SK EU; grok: IE CZ SK HU SI HR RO BG GR CY MT LU EU; qwen: DK FI EE LV LT IE CZ SK HU SI HR RO BG GR CY MT LU EU

Verification is automatic (HTTP from datacenter, then residential; GitHub API for forge orgs; name match against page title/text). `verified` candidates still need human review before entering `deep-*.jsonl`.

## Pending re-runs after re-login (2026-12-14)
`mapping/llm-sweep/pending.jsonl` lists every model × jurisdiction queued after the re-login, with `status` (done/failed) and `reason`; `mapping/llm-sweep/run_pending.py <model>` resumes the rows not done.

| Model | Done | Failed / still pending | Reason |
|---|---|---|---|
| chatgpt | 21/21 | none | |
| deepseek | 20/28 | NL PL PT RO SE SI SK EU | logged out mid-run (sign-in requires e-mail verification): owner must log in again |

Re-run: `python3 mapping/llm-sweep/sweep_verify.py` then `python3 pipeline/run.py` (done on 2026-12-14 for the runs above).
