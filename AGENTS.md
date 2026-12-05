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
| `scripts/` | `build.py` (+ `common.py`, `seo.py`, `pages.py`), `check_i18n.py`, `check_countries.py`, `check_links.py`, `indexnow.py`, `og/render.sh` |

## Commands (run before every PR)

```bash
python3 scripts/check_i18n.py && python3 scripts/check_countries.py && python3 scripts/build.py
python3 -m http.server -d _site 8000     # then open http://localhost:8000/en/ (links are relative)
```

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
