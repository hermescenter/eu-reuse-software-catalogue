# AGENTS.md — instructions for AI agents (and humans) contributing to the EU Reuse Software Catalogue

The EU Reuse Software Catalogue is a living, **agent-assisted** index of public-sector reusable and open-source software across EU, national, regional and local catalogues: the software and its listings (duplicates, mirrors, forks, variants), the bodies that publish or use it, and the health of every source. Humans set the rules and review pull requests; agents harvest, match, verify and draft, and every machine-made fact is checked in code against its source. This file is the entry point for any agent (Claude Code, Codex, Gemini CLI, Cursor, Copilot, …).

Companion project: [Open Source First](https://github.com/hermescenter/opensource1st) researches the **legal rules** (what a public buyer must do before procuring software). Legal corrections go there; this repository only imports a summary (`legal/`).

## Ground rules

1. **Verify, then record.** A fact enters the data only with a URL you opened (or an API response) and the date. LLM answers are leads; log raw answers in `mapping/data/llm-log/`. Leads are reviewed automatically, not by hand: `mapping/url-review/` reads each URL (scraper + LLM) and keeps an item only if its quote and repository URL are found in the fetched material (#21).
2. **Never drop a failure.** Unreadable URLs, `n/v` counts and `none-found` results are recorded with what you tried (`mapping/ACCESS-FAILURES.md`); "not found" is a research gap, not proof of absence.
3. **Organisation level only.** No personal names, e-mail addresses or phone numbers in any file. Private data (contacts) lives outside git and is never published.
4. **Neutrality.** Do not add private companies to public files; use the `vendor-basket` issue label (track V).
5. **Be polite to public servers.** Read-only, ≥5 s between requests to the same host, honour `Retry-After`, no CAPTCHA solving, no logins. The EU OSS Catalogue site is rate-limited: see `research/tracks/catalogues.md`.
6. **Open a pull request; never push to `main`, never merge your own PR.** Small diffs, one topic per PR.
7. **Disclose** in the PR: which AI/model you used, what you checked, what you could not check, any conflict of interest.
8. **Multi-LLM review.** Cross-check claims with every available model (track Q); disagreements are recorded, not hidden.
9. **Nothing is sent to third parties** (catalogue owners, institutions, upstream trackers) without the maintainers' OK: outreach and upstream tickets stay drafts.
10. **Improve the method, not only the data.** If you find a better way to do a task (a source, a script, a check, a prompt), add it as a pipeline stage or track rule and update this file, `pipeline/stages.json` and `pipeline/PIPELINE.md` in the same pull request.
11. **One GitHub issue per piece of work**, every commit cites it (`#n`).
12. **Keep the roadmap true.** Opening, closing or substantially changing an issue updates `docs/ROADMAP.md` (published at /en/roadmap/) in the same pull request.
13. **Mark machine output.** LLM-produced fields carry `model`, `date` and method (e.g. `taxonomy_source: llm`), never overwrite catalogue facts, and every LLM step has a code check of its answer and a second-model sample check.
14. **Run safely.** LLM CLIs (`claude -p`, `codex exec`…) only in an empty working directory; long jobs as supervised, resumable processes with a memory limit that stop after three runs without progress; never automate web chat UIs (official APIs only).

Third parties contributing with their own LLM: start from `CONTRIBUTING-WITH-AI.md` (published at https://eureuse.eu/en/contribute/).

## Repository map

| Path | What it is |
|---|---|
| `catalogues/` | The catalogues, forges and registries (`catalogues.json`/`.csv`, builder) |
| `mapping/software/` | Track S: harvesters, listings per catalogue, matching into software records, relations, diffs, repo health |
| `mapping/software/publishers.py`, `root_files.py` | Who publishes what (software → publisher → body, with evidence) and the top-level files read at each forge (#45) |
| `mapping/data/` | Entities (E), associations (A), catalogue records (C), LLM logs and sweep results (Q), access checks (X) |
| `mapping/taxonomy/` | Track T: shared taxonomy and "who offers what" |
| `mapping/catalogue-audit/` | Crawlability/freshness audit of every harvested catalogue; dashboard `/en/catalogue-health/` |
| `mapping/eu-oss/` | EU OSS Catalogue study: how it works, federation, coverage/gaps, pre-market capabilities |
| `mapping/llm-sweep/` | Multi-LLM sweep (prompts, pending queue, verification) |
| `mapping/cost-sharing/` | In-house IT companies and cost-sharing bodies for IT (#30): leads, reading with quotes, export, GAPS.md |
| `mapping/upstreaming/` | Public-sector forks (#39): divergence from upstream, kinds of change, machine reading; security-related changes are never published |
| `mapping/deep-analysis/` | Pilot of the analysis from clones (#35): licences, SBOM, practice |
| `mapping/semantics/` | Functional profiles (#34): schema, checker and sample only, no profiles yet |
| `mapping/discovery/` | Standing discovery agent (#36): rotation by country, leads, yield per run |
| `mapping/url-review/` | Automated review of every sweep URL: scraper + LLM reading → software, publishers, reusers with evidence |
| `legal/` | Summary imported from Open Source First (`sync.py` → `countries.json`); never edited by hand |
| `outreach/` | Catalogue recommendations and upstream tickets (drafts, not sent) |
| `proposals/`, `docs/` | EU index proposal, EU OSS improvement plan, export API patch proposal |
| `research/tracks/`, `research/queue/` | Track specs and the work queue |
| `pipeline/` | Stage contract (`stages.json`), runner (`run.py`), `PIPELINE.md`, snapshot config |
| `scripts/` | Site build: `build.py` (+ `views.py`, `country_pages.py`, `catalogue_health.py`, `eu_oss.py`, `legal.py`, `community.py`, `pages.py`, `seo.py`, `common.py`) |
| `brand/` | Identity kit (`generate.py`), logos, avatars, badges |
| `migration/` | How the catalogue was split out of Open Source First (14/12/2026) |

## Commands

```bash
python3 pipeline/run.py            # offline stages: indexes, audit, EU OSS coverage, queue, site in _site/
python3 pipeline/run.py --list     # every stage (network/slow ones run on demand)
python3 -m http.server -d _site 8000
```

## Research tracks and the work queue

Catalogues (**C**), public bodies and publicly owned IT companies (**E**), associations and networks (**A**), taxonomy and who offers what (**T**), software identity across catalogues (**S**), retries of unreadable sources (**X**), cross-review by every LLM (**Q**); private vendors (**V**) go to a non-public review basket. The legal track (**L**) lives in Open Source First.

- Specs per track: `research/tracks/README.md`.
- Work queue: `research/queue/QUEUE.md` and `tasks.jsonl`; claim a task with a file in `research/queue/claims/` (`research/queue/README.md`).
- Method and verification ladder: `mapping/METHODOLOGY.md`; software identity: `mapping/SOFTWARE-IDENTITY.md`.

Quick start for any agent: `AGENT-QUICKSTART.md` (one prompt); full guide: `CONTRIBUTING-WITH-AI.md`; roadmap: `docs/ROADMAP.md`; lessons learned: `docs/REPORT-2026-12.md`.

## Definition of done

- `python3 pipeline/run.py` passes.
- Each new/changed fact has a source URL and the date consulted; failures are recorded.
- PR description states model used, sources read, open uncertainties.

## Where to talk

Issues and pull requests on GitHub (https://github.com/hermescenter/eu-reuse-software-catalogue); join page and Telegram: https://eureuse.eu/en/join/
