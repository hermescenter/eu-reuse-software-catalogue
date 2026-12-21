# Plan: what each software does, in every EU language, here and upstream

*Plan of 21 December 2026, issue #34. Status: planned, not started. It is not a website translation: the goal is a functional and semantic description of every mapped software, in the 24 EU languages. The description is kept in this project and offered back to each software's own project, so that people can find it and maintainers can keep it up to date.*

## 1. Why

A public buyer searches in their own language for what the software *does*, for example "protocollo informatico", "Bürgerbeteiligung" or "gestion des marchés publics", not for its name. Today:

- 25,218 of our 42,958 software records have a description, in whatever language the catalogue used. The other 17,740 have none.
- Of the 17,768 active records, 11,418 have a description and **973** have a `publiccode.yml`. That file is the only common format whose descriptions can carry several languages.
- Categories exist (#25: 109 categories in 25 domains), but only in English.

A translated *site* does not solve this. Each software needs a short, reliable, multilingual **functional profile**. The profile should also live in the project itself, so that every catalogue and search engine picks it up.

## 2. What we produce for each software

The profile is one record per `sw_id`, in `mapping/semantics/`. It has three layers.

| Layer | Content | Source rule |
|---|---|---|
| **Functional profile** (written in the source language, with an English version) | Name; a one-line description (≤ 150 characters); a description of 60–120 words; main features (3–8); who uses it (kind of body, sector); the standards and interfaces it supports; how it is deployed | Every field has a quote found in the README, `publiccode.yml`, the catalogue entry or the homepage (checked in code, as in #21) |
| **Semantic layer** (does not depend on language) | Taxonomy categories (#25); EuroVoc concepts; Wikidata item when one exists; the proprietary products it can replace (already in `substitutes`); the sectors where it is used | Only identifiers from controlled vocabularies, validated in code |
| **Language layer** (24 languages) | Name when it is translated, the one-line and longer descriptions, the features, and search keywords with synonyms used by public administrations in that language | Each value is marked `machine_translated`, with the model, the date, the hash of the source text and its review status |

Translation always starts from the source text, never from another translation. A text written by the maintainers in a language is never overwritten: it is the reference for that language.

## 3. Phases

### Phase 0: prerequisites (no LLM)

- A schema for `profiles.jsonl` and `i18n/<lang>.jsonl`, in the #28 data dictionary.
- **The taxonomy in 24 languages first:** 134 labels, with machine translation followed by review by people who speak the language. These become the controlled vocabulary for every translation.
- A glossary of public-administration terms in each language, starting from EuroVoc and IATE, the EU terminology databases.
- Decisions for Fabio:
  - who signs the contributions to other projects;
  - the licence of the descriptions we write (proposed: CC0 for the profiles, so that they can go into any project);
  - how many contributions to send per week.

### Phase 1: functional profiles (LLM, checked in code)

| Tier | Which software | How many | Why |
|---|---|---|---|
| 1 | Active, with a `publiccode.yml` or listed in a curated catalogue | ~1,700 | They are already in catalogues and are the first to benefit |
| 2 | Active, with a description or a README | ~11,400 | Most of the useful software |
| 3 | Other active records | ~6,300 | Profile from the code and README only, marked "thin" |
| 4 | Archived or unmaintained | ~25,000 | One-line description and categories only; never offered upstream |

- **Reading:** the scraper reads the README, the `publiccode.yml` and the homepage.
- **Writing the profile:** the model writes it with a quote for each field.
- **Checks:** the code keeps only fields whose quotes are found. A second model reads a fixed sample (rule 13), and the agreement is published.

### Phase 2: the 24 languages

- **How:** profiles are translated in batches per language, using the glossary and the taxonomy labels.
- **Checks:**
  - in code: placeholders, length limits and glossary terms;
  - back-translation of a sample into English, compared with the source;
  - review by people for 20 profiles in each language, by **language reviewers** recruited from the community (Telegram, the `ai-review` form with a language field).
- **Search keywords:** each language gets the terms an administration would actually use. These are lists of synonyms checked against EuroVoc and IATE, not free text.

### Phase 3: in EU Reuse

- **Data:** the API publishes `/api/profiles/<lang>.jsonl` and a search index split per language.
- **Site:** pages for each software (tiers 1–2) in English, plus the other languages for tier 1. In the other languages, search uses the translated keywords. At that point the site's own text is translated too, as the follow-up of #33.
- **Datasets:** the profiles go into the dated releases of #28.

### Phase 4: contributing back to each project (only with Fabio's OK)

| Target | What we offer | Format |
|---|---|---|
| Repositories with `publiccode.yml` (973 active) | The `description.<lang>` blocks that are missing (localisedName, shortDescription, longDescription, features) | A pull request that changes only `publiccode.yml`, validated with the official publiccode parser |
| Active repositories without `publiccode.yml` | A complete, valid `publiccode.yml` with the profile in its source language and in English, plus the other languages if the maintainers want them | A pull request opened as a draft, linked to the federation profile (#27) |
| National catalogues (Developers Italia, code.gouv.fr, OpenCode, the EU OSS Catalogue…) | The profiles of their software, in bulk | A file offered through their own contribution route, as part of the #27 outreach |
| Wikidata (556 items) | Labels and descriptions in the 24 languages | Only after approval under Wikidata's bot policy |

**Rules for contributions:**

1. Nothing is sent without Fabio's OK. A **pilot of 10 projects** in 3 countries comes first.
2. One pull request per project:
   - it follows the project's CONTRIBUTING file, contributor licence agreement and language;
   - it says that the text was machine-assisted and checked against the project's own documents;
   - it invites native speakers to review.
3. At most N new pull requests per week (to be set after the pilot), never more than one open in the same project, and no reminders.
4. A refusal or no answer after 60 days closes the attempt. The profile stays in EU Reuse, marked "not adopted upstream".
5. Status is tracked in `mapping/semantics/upstream.jsonl`: proposed, open, merged, declined, stale. The data is at organisation level, with no personal names.
6. Once merged, the project's file becomes the source. We read it back and stop keeping our own copy.

### Phase 5: maintenance

- **Re-reading:** each source text has a hash. When the README or `publiccode.yml` changes, only that profile is read again, and only its changed fields are re-translated.
- **Drift:** when a merged upstream text and our profile differ, the upstream text wins.
- **Weekly job:** profiles for new software, translations of changed text, and a report to Telegram. It is supervised, can resume, and stops after three runs without progress (rule 14).

## 4. How we measure quality

- The share of fields whose quote was found.
- Agreement between the two models on the profiles.
- Back-translation scores for each language.
- Native reviews, as the share of profiles accepted without changes, per language.
- Upstream: the share of pull requests merged, the time to merge and the reasons for refusal.

## 5. Size and cost (to be confirmed after a pilot of 100 profiles)

| Step | Volume | Order of magnitude |
|---|---|---|
| Taxonomy in 24 languages | 134 labels × 23 | minutes; review takes days, depending on volunteers |
| Tier 1 profiles | ~1,700 | about 1 day of runtime |
| Tier 2 profiles | ~11,400 | about 1 week of runtime at a polite crawl rate |
| Translations (tiers 1–2) | ~13,000 profiles × 23 languages, in batches | about 1–2 weeks of runtime |
| Upstream pilot | 10 projects | 1 week, then by agreement |

If paid per call, reading costs about $0.10 per software (see the December report), so ~$170 for tier 1 and ~$1,100 for tier 2. Translation in batches costs much less per profile. On the subscription, the limit is the run time, not the bill. No batch starts while the consumption pause is in force without Fabio's OK.

## 6. Dependencies

- Taxonomy: #25.
- Federation profile and outreach: #27. `publiccode.yml` is the bridge, and the upstream contributions belong to the same outreach.
- Dataset and schemas: #28.
- OpenTechHub: #31, which may give descriptions and substitutes.
- Site structure: #33.
