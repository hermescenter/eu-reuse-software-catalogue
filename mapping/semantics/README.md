# Functional profiles: what each software does (#34, phase 1 pilot)

*Pilot of 27 December 2026. Plan: [docs/MULTILINGUAL-PLAN.md](../../docs/MULTILINGUAL-PLAN.md). Status: schema, checker and sample are ready; the profiles are written by agents and enter the data only through `check_profiles.py`.*

A buyer searches for what a software *does*. A profile says it in the language of the project and in English, and every statement carries the passage it was read from. Nothing here is sent to any project: contributing back (phase 4) needs the maintainers' OK.

## Files

| File | What it is |
|---|---|
| `profile.schema.json` | The profile: one record per `sw_id` |
| `select_pilot.py` | Chooses the pilot sample (no network, no LLM) |
| `pilot-sample.jsonl` | The 480 records of the pilot, with batch, source and country |
| `check_profiles.py` | The code check: schema, quotes, personal data, taxonomy ids |
| `raw/*.json` | What the profiling agents wrote (lists of profiles), unchecked |
| `raw/sources/<sw_id>.txt` | The text each agent read. Not in git (third-party text, may hold personal names); only its sha256 is published |
| `profiles-pilot.jsonl` | Accepted profiles, with only the statements that passed |
| `profiles-pilot-summary.json` | Counts: statements kept and dropped by reason and field, rejected profiles |

## The profile

Each statement is `{text, text_en, quote, url}`: the statement in the source language, the same in English, a verbatim passage of the source, and the URL that passage was read from.

| Field | Content |
|---|---|
| `one_line` | What it does, one sentence, at most 150 characters |
| `description` | Optional, at most 120 words |
| `functions` | 3 to 8 main functions (fewer than 3 kept: `thin: true`) |
| `intended_users` | Kinds of public bodies, offices or roles; never a named person |
| `public_service_domain` | The public service or policy area, with an optional `taxonomy_category` (#25) |
| `deployment` | `type` (web-self-hosted, saas, desktop, mobile, library, cli, container, embedded, other) plus the statement |
| `integrations_standards` | Standards, interfaces and systems it supports |
| `sources` | The documents read: `kind` (readme, publiccode, catalogue, homepage, docs), `url`, `retrieved` |
| `model`, `date`, `method` | Who wrote it and how (rule 13) |
| `source_hash` | sha256 of the saved source text, computed by the checker; phase 5 re-reads a profile only when it changes |
| `check` | Written by the checker: statements kept, statements dropped and why |

The semantic layer (EuroVoc, Wikidata, substitutes) and the 24 languages are later phases and are not in this schema.

## Method

1. **Sample** (`python3 mapping/semantics/select_pilot.py --worklists DIR`). Tier 1 is: status `active` or `maintained-by-community`, a repository URL, and either a `publiccode.yml` listing or a listing in a curated catalogue (SILL, Comptoir du Libre, OpenCatalogi, Developers Italia and its `italia-software` copies, EU OSS Catalogue, offentligkod.se, OS2, DPGA, the Swiss OSS catalogue). On the data of 13 to 24 December 2026 that is 2,654 records. The pilot takes 480 of them: at most 40 per source (the catalogue of the primary listing), round-robin over sources and, inside a source, over countries; inside each cell the order is `sha256(sw_id)`. The same data always gives the same sample. Result: 23 sources and 16 countries, 256 records with a `publiccode.yml`, 432 with a catalogue description. The 40 work lists hold 12 records each: `sw_id`, name, repository URL, homepage, descriptions with language and catalogue, licence, catalogues and listing ids.
2. **Reading** (agent, read-only, at least 5 s between requests to the same host). For each record the agent reads the README, the `publiccode.yml` when there is one, and the catalogue entry or homepage, and saves the text as `raw/sources/<sw_id>.txt`. Each document starts with a line `=== SOURCE <url> ===`. A record that cannot be read is reported as a failure, not skipped (rule 2).
3. **Writing** (agent). The model writes the profile from that text only, with one quote per statement, into `raw/<batch>.json`.
4. **Check in code** (`python3 mapping/semantics/check_profiles.py`). A statement is kept only if:
   - it has `text`, `quote` (12 to 400 characters) and a `url` listed in `sources`;
   - the quote occurs in the saved text of that URL. Comparison is whitespace-normalised: Unicode NFKC, typographic quotes and dashes unified, runs of whitespace collapsed. Case and wording must match;
   - it holds no e-mail address or phone number (rule 3);
   - the length limits hold.

   An unknown `taxonomy_category` is removed and counted; the statement stays. A profile is accepted when its `one_line` and at least one function survive and its `sw_id` exists in `mapping/software/software.jsonl`. Everything dropped is counted in the summary with its reason (`quote-not-found`, `quote-in-other-source`, `url-not-in-sources`, `personal-data`, …) and listed per profile under `check.dropped`.
5. **Second model** (rule 13, still to do): a fixed sample of accepted profiles is read by another model and the agreement is published.

## Limits

- The check proves that a quote is in the source, not that the statement follows from it. That is what the second-model sample measures.
- `text_en` is written by the model. When the source language is English and `text_en` is missing, the checker copies `text`; otherwise the gap is counted (`missing_text_en`).
- The personal-data filter finds e-mail addresses and phone numbers, not names. Agents are told to keep to organisations; a review of the accepted file before publication is still needed.
- Forge sources list repositories, so some Tier 1 records are libraries or examples; their profiles are expected to be thin.
- The profiles are not in the pipeline or in the data dictionary (#28) yet: that follows once the pilot figures are read.
