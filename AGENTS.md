# AGENTS.md — instructions for AI agents (and humans) contributing to Open Source First

Open Source First is a living, **agent-assisted** comparative research project on pre-market software evaluation in EU public procurement. Humans review every change; agents do monitoring, verification and drafting. This file is the entry point for any agent (Claude Code, Codex, Gemini CLI, Cursor, Copilot, …).

## Ground rules

1. **Never invent law.** Every claim cites an instrument with an official URL you opened. If you cannot verify it, say so in `open_questions` and lower `confidence`.
2. **English first.** Edit `i18n/en.json` / `countries/*.json`; translations follow (`research/PROTOCOL.md`).
3. **Open a pull request; never push to `main`, never merge your own PR.** One PR per jurisdiction or per topic. Keep the diff small.
4. **Disclose** in the PR: which AI/model you used, what you checked, what you could not check, any conflict of interest.
5. “No equivalent identified” is a research gap, not proof of absence. Categories A–E describe the *character* of a rule, not a ranking.
6. No vendor endorsement; no legal advice.

## Repository map

| Path | What it is |
|---|---|
| `data.json` | Language-neutral facts: countries, categories, source IDs → URLs, version/snapshot |
| `i18n/en.json` | English reference text (matrix rows, models, methodology…) |
| `i18n/<lang>.json` | 23 translations, same keys as English (`check_i18n.py` enforces it) |
| `countries/XX.json` | Per-jurisdiction legal analysis (schema: `research/COUNTRY-SCHEMA.md`) |
| `research/PROTOCOL.md` | Iteration cycle and editorial rules |
| `research/BACKLOG.md` | What to work on next, by priority |
| `research/CHANGELOG.md` | Human-readable change log (rendered on the site and as an Atom feed) |
| `research/prompts/` | Ready-to-use agent prompts (country research, translation review, link repair) |
| `research/tracks/`, `research/queue/` | Research track specs and the work queue |
| `mapping/` | Mapping data (entities, associations, catalogues, taxonomy, LLM logs, access failures) and methodology |
| `mapping/catalogue-audit/` | Crawlability/freshness audit of every harvested catalogue (`audit.py`, `profiles.py`, `audit.json`, README); dashboard `/en/catalogue-health/` |
| `outreach/catalogue-recommendations/` | Per-catalogue outreach drafts (English + native language, machine-drafted, not sent) |
| `mapping/eu-oss/` | EU OSS Catalogue: how it works, federation, coverage/gaps, pre-market capabilities (do not crawl its site: rate-limited; see `research/tracks/catalogues.md`) |
| `scripts/` | `build.py` (+ `common.py`, `seo.py`, `pages.py`), `check_i18n.py`, `check_countries.py`, `check_links.py`, `indexnow.py`, `og/render.sh` |

## Commands (run before every PR)

```bash
python3 scripts/check_i18n.py && python3 scripts/check_countries.py && python3 scripts/build.py
python3 -m http.server -d _site 8000     # then open http://localhost:8000/en/ (links are relative)
```

## Research tracks and the work queue

The project maps, for every EU state, region and large city: the legal rules (track **L**), software catalogues (**C**), public bodies and publicly owned IT companies (**E**), associations and networks serving public administrations (**A**), a shared software taxonomy and who offers what (**T**), plus retries of unreadable sources (**X**) and cross-review by every LLM (**Q**). Private vendors (**V**) go to a non-public review basket.

- Specs per track: `research/tracks/` (start with `research/tracks/README.md`).
- Work queue: `research/queue/QUEUE.md` and `tasks.jsonl`; claim a task with a file in `research/queue/claims/` (see `research/queue/README.md`).
- Method and verification ladder: `mapping/METHODOLOGY.md`. Unreadable sources: `mapping/ACCESS-FAILURES.md`.

Quick start for any agent: `AGENT-QUICKSTART.md` (one prompt). Technical pipeline and stage contract: `pipeline/PIPELINE.md`, `pipeline/stages.json`, runner `pipeline/run.py`.

Extra rules for research agents:
7. **Verify, then record.** LLM answers are leads; a fact enters the data only with a URL you opened (or an API response) and the date. Log raw LLM answers in `mapping/data/llm-log/`.
8. **Never drop a failure.** Unreadable URLs, `n/v` counts and `none-found` results are recorded with what you tried.
9. **Organisation level only.** No personal names, e-mail addresses or phone numbers in any file.
10. **Be polite to public servers.** Read-only, ≥5 s between requests to the same host, no CAPTCHA solving, no logins.
12. **Improve the method, not only the data.** If you find a better way to do a task (a new source, a script, a check, a prompt), add it as a pipeline stage or track rule and update this file in the same pull request. This file is meant to grow with every contributor's agent.
11. **Neutrality.** Do not add private companies to public files; use the `vendor-basket` issue label (track V).

## Tasks you can pick up

- **Research a jurisdiction** → `research/prompts/country-agent.md` (replace `{{CODES}}`), output `countries/XX.json`.
- **Review a translation** → `research/prompts/translation-review.md`; native speakers and legal translators especially welcome. Record findings in `research/TRANSLATION-REVIEW.md`.
- **Repair or replace a broken source link** → `research/prompts/link-repair.md`.
- **Anything in `research/BACKLOG.md`.**

## Definition of done

- `check_i18n.py`, `check_countries.py` and `build.py` pass.
- Each new/changed claim has an official source URL and the date consulted.
- `research/CHANGELOG.md` has a line under “Unreleased”.
- PR description states model used, sources read, open uncertainties.

## Where to talk

Issues and pull requests on GitHub (https://github.com/hermescenter/opensource1st). A Telegram community channel is linked from the site.
