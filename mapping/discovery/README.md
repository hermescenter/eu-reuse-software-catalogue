# Standing discovery agent (#36)

A supervised agent that runs once a week and looks for what the index does not have yet: catalogues, public-sector forge organisations, public bodies and in-house IT companies, reuse evidence and unlisted public software. It produces **leads only**. Leads are verified by the automated URL review (`mapping/url-review/`, #21) and only verified items enter the data.

## Each run

1. Takes the next entry of `rotation.json` (the country, or EU level, with the oldest `last_run`; countries start from the fewest software records: Slovenia had 2 on 24/12/2026, France 19,971).
2. Reads what we already have for it (catalogues, listings, bodies, `GAPS.md`, `ACCESS-FAILURES.md`) so as not to propose it again.
3. Searches the web in the country's languages for the five themes in `rotation.json`, and opens every page it proposes.
4. Writes `leads-<date>-<country>.jsonl` (schema below) and runs the URL review on it: `python3 mapping/url-review/review.py --leads <file>` (HTML, PDF, DOCX and ODT).
5. Records the yield in `runs.jsonl` (leads, new URLs, verified items, cost), updates `last_run`, comments on #36, commits and pushes.

It stops for good (and says so on #36) after three runs in a row with no new verified item (AGENTS.md rule 14).

## Lead schema

| Field | Meaning |
|---|---|
| `url` | the page, opened by the agent |
| `theme` | catalogues / forges / bodies / reuse / software |
| `country` | ISO code or `EU` |
| `claim` | what the page shows, one sentence in English |
| `quote` | a short verbatim quote from the page that supports the claim |
| `how_found` | the search query or the page it came from |
| `already_known` | false, after the dedup check |
| `model`, `date` | who found it and when |

## Rules

AGENTS.md applies: polite crawling (≥ 5 s per host, no login, no CAPTCHA), organisation-level data only (no personal names, e-mails or phones), private companies only counted (vendor basket), nothing sent to anyone. The runner has a budget cap per run (`--max-budget-usd`) and a memory limit, and runs `claude -p` in an empty working directory.

Runner and brief live outside git: `~/.local/share/eu-reuse-scheduled/run-discovery.sh` and `prompt-discovery.md`.
