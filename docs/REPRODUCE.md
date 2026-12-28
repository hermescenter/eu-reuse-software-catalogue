# How to reproduce the data and the numbers

*Issue #28. Every number on eureuse.eu comes from files in this repository, through one pipeline ([`pipeline/stages.json`](../pipeline/stages.json), [`pipeline/PIPELINE.md`](../pipeline/PIPELINE.md)). This page says how to rebuild them, at three levels of effort.*

## Requirements

- Python 3.12 and `git`. `jsonschema` for the schema check, `pillow` for the social cards.
- Network stages only: a GitHub token for the forge API (`gh auth login`), Chrome for the few pages built by JavaScript.
- LLM stages only: the `claude` CLI (or another model with the same prompt and JSON schema).

```bash
git clone https://github.com/hermescenter/eu-reuse-software-catalogue && cd eu-reuse-software-catalogue
pip install jsonschema pillow
```

## Level 1: the published numbers from the committed data (minutes, offline)

```bash
python3 pipeline/run.py            # offline stages: matching, audit, federation readiness, EU OSS coverage, queue, site
python3 scripts/check_schemas.py   # every data file matches its schema (docs/DATA-DICTIONARY.md)
cat numbers/current.json           # the headline numbers
```

The result must match [`/api/numbers.json`](https://eureuse.eu/api/numbers.json) for the same commit. On 24/12/2026 it was: 42,990 software records, 54 catalogues, 1,900 bodies, 28 jurisdictions, 27 countries. Each number is defined in `numbers/current.json` (`definitions`).

## Level 2: re-harvest the sources (hours, network, no LLM)

```bash
python3 pipeline/run.py --list                 # stages; "net" needs the network
python3 pipeline/run.py --only software-harvest software-match repo-health eu-oss-sources eu-oss-coverage catalogue-audit-probe catalogue-audit federation-readiness site
```

- Crawling is polite: at least 5 seconds between requests to the same host, `Retry-After` honoured, no login, no CAPTCHA (AGENTS.md rule 5). This, not compute, sets the time: the EU OSS Catalogue alone allows about one page per minute.
- Raw responses are cached outside git (`mapping/software/raw/`, `mapping/url-review/raw/`), so a second run is much faster.
- Sources change every day. A re-harvest gives the numbers of **today**, not of the commit: compare with the dated releases rather than expecting the same totals.

## Level 3: the machine-made fields (LLM stages)

These stages read web pages or pairs of records with a model. Each answer is checked in code against the material it came from, and each stage keeps the model, date and method next to the result (AGENTS.md rule 13). With the same inputs, a different model can give slightly different answers: the second-model agreement is published to show how much.

| Stage | What it decides | Volume (Dec 2026) | Cost seen | Second-model agreement |
|---|---|---|---|---|
| `url-review` (#21) | What each proposed URL shows: software, publishers, reusers, with quotes | 1,786 URLs | $180 (about $0.10 per URL) | 79% of exported items |
| `classify` (#25) | Functional categories on the shared taxonomy | 17,447+ records | subscription | 72% of categories |
| `match-adjudicate` (#24) | Same, fork, mirror or different, for candidate pairs | 4,351 pairs (1,635 decided in code, 2,716 by the model) | subscription | 77% of 360 pairs; 94% where both models decide (281 pairs). Most differences are pairs the first model left `unclear` |
| `cost-sharing-review` (#30) | Whether a body is an in-house IT company or a cost-sharing body | 597 leads, 318 accepted | $43 | 92.5% of acceptances |
| discovery agent (#36) | New leads, then verified by `url-review` | 20 leads per run | about $4 per run | through `url-review` |

Prompts and JSON schemas are in the repository next to each stage (`mapping/url-review/review.py`, `mapping/taxonomy/`, `mapping/software/adjudicate.py`, `mapping/cost-sharing/`). LLM CLIs run in an empty working directory (rule 14).

## What you cannot reproduce exactly

- **Pages that changed or disappeared.** The quotes and URLs stay in the data, with the date they were read. Raw caches are not published, because they may contain third-party pages in full.
- **Model answers.** The checks in code make the accepted results stable, but a rerun can accept or reject a few borderline items.
- **The multi-LLM sweep (#19)** used web chat products. The raw answers are logged in `mapping/data/llm-log/`, and every proposed URL was opened and verified, so the sweep is a source of leads, not of facts.

## Checking a single fact

Every record carries its source. To check one, open the URL in its `evidence` (bodies, cost-sharing, reuse), `catalogue_entry_url` (listings) or `evidence_url` (relations) and look for the quote. Errors: open an issue, or follow <https://eureuse.eu/en/contribute/>.
