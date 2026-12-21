# Roadmap

*Updated 21 December 2026. Dates are 2026, day/month. Every line points to a GitHub issue, and the issue is the source of truth. This page is published at <https://eureuse.eu/en/roadmap/>.*

**Goal.** One open, multilingual, machine-readable index of the software that European public administrations publish and reuse. It covers every catalogue and public forge, the same software matched across them, who publishes and who reuses it, and how ready each source is to federate. The data is replicable and well documented, so that it can show how the European portal (the EU OSS Catalogue of Interoperable Europe) should integrate every source. We also aim to be faster and more complete than the portal ourselves.

**Rule for this page.** Whoever opens, closes or substantially changes an issue updates this page in the same pull request (AGENTS.md rule 12).

## Where we are (numbers from [numbers.json](https://eureuse.eu/api/numbers.json))

| | |
|---|---|
| Software records | **42,958** (from 49,163 listings) |
| Catalogues and forges harvested | **54**, plus 115 public-sector forge organisations found by the automated URL review |
| EU Member States covered | **27 of 27** |
| Public bodies, in-house companies and associations | **1,870** |
| Jurisdictions with rules before procurement | **28** |
| Reuse links with evidence (who reuses what) | **417** |
| Catalogues audited for machine reuse | **56** (median score 50/100) |

## Done and achieved

### Data (first complete runs)

- **13/12 — Software identity across catalogues (#22).**
  - Harvesters for 54 catalogues and forges.
  - Matching into software records, with relations: same, mirror, fork, variant, depends-on and others.
  - Diffs between catalogues (enrichment, stale, conflict).
  - Repository health.
- **12–15/12 — Multi-LLM sweep of every jurisdiction (#19), partly complete.**
  - Completed: ChatGPT 28/28, Gemini 28/28, Qwen 28/28, DeepSeek 20/28, Grok 15/28.
  - Totals: 2,171 URLs proposed, 1,604 verified, 837 new.
- **16/12 — Automated URL review, with no human review (#21).**
  - A scraper and an LLM read 1,786 URLs.
  - 2,395 software items passed the code checks; 1,483 of them were new.
  - 417 reuse links, 202 catalogue candidates; cost $180.
  - A second model confirms 79% of the exported items.
- **16/12 — Harvest of the forge organisations found by the review (#26).**
  - 115 GitHub organisations run by public bodies (9,160 repositories) and 2 gitlab.com groups.
  - An automated operator check: 36 organisations stay out because they were not shown to be public.
- **15–16/12 — Functional categories (#25).**
  - Every record has a *kind*; 17,447+ records have categories, assigned by an LLM on the shared taxonomy and checked in code.
  - A second model agrees on 72% of the categories.
- **15/12 — Crosswalk with the Valutazione Comparativa categories (#20).** Valutazione Comparativa uses it today, and Preferiamo Software Libero will use it.

### Analysis

- **12–14/12 — How the EU OSS Catalogue works (#7, #8, #13, #9).** Federation and synchronisation, and the coverage gap.
  - Only 3.0% of our records are in it.
  - 1,713 active records from curated catalogues are missing from it.
  - 8 of the 54 sources we read are federated into it.
- **13–14/12 — Catalogue health audit (#14).** 18 criteria for machine reuse, applied to 56 sources.
  - The most frequent gaps: functional categories (45 sources), no federation (40) and no standard metadata (26).
- **14/12 — Proposals, as drafts (#10, #16).** A design for one EU-wide index and an API/export patch for the EU OSS Catalogue.

### Site and community

- **15/12 — eureuse.eu (#17, #23).**
  - Home in the 24 EU languages; one social card per language, with live numbers.
  - Sitemap with hreflang alternates, JSON-LD and an SEO check in CI.
- **Pages.** Explore, Reuse evidence, Stakeholders, Catalogues, Catalogue health, EU OSS, Legal rules (#3), Activity log, Join (#5).
- **14–16/12 — Telegram.** A group with an activity bot (daily and weekly summaries).
  - The pinned post is updated automatically from `numbers/current.json` (#29).
  - A project explainer post.
- **13–14/12 — Licences and governance.** Code under AGPL-3.0 (#18), data under CC BY 4.0, CITATION.cff. The project became standalone after its split from Open Source First (#1).

### Method

- **Ground rules for agents (AGENTS.md).** One issue per piece of work; polite crawling (5 seconds per host); organisation-level data only; neutrality; nothing sent to third parties without OK.
- **A pipeline of 26 stages** with a stage contract (`pipeline/stages.json`) and a work queue generated from the data (`research/queue/`, 693 tasks).
- **21/12 — Lessons learned:** see the [report of December 2026](https://eureuse.eu/en/report/).

## In progress

| Work | Issue | Status |
|---|---|---|
| Automated adjudication of candidate matches (shared commits → mirror or fork; otherwise an LLM judgement with a reason) | #24 | 1,763 of about 4,350 pairs decided. Restarted on 21/12 after a crash that went unnoticed; finishes within days |
| Map every European in-house IT company and every cost-sharing body for IT (consortia, inter-municipal associations, co-development communities), Italy first | #30 | **started Mon 21/12/2026 09:00** (scheduled agent run) |
| OpenTechHub (opentechhub.io): reuse or integrate the open-source alternatives, if the licence allows | #31 | **scheduled: Tue 22/12/2026 09:00** (one-shot agent run) |

## Planned (issue open, plan written; dates set when the analysis runs above finish)

| Work | Issue |
|---|---|
| **Replicable dataset:** data dictionary (JSON Schema for every file, checked in CI), provenance on every record, `REPRODUCE.md`, dated releases with a DOI, a download page, a benchmark page against the EU OSS Catalogue | #28 |
| **Federation readiness of every source:** a minimum federation profile (API export, publiccode.yml, DCAT-AP/ADMS-AP, SPDX, stable IDs, incremental sync); the audit extended to all sources; a gap list per source; a recommendation paper for the European portal | #27 |
| **Outreach to every source**, sent only after the analysis is complete and with the maintainers' OK: drafts exist for 57 catalogues (109 drafts) and will be regenerated for all sources | #27, #12 |
| Finish the multi-LLM sweep: Grok needs a new login, DeepSeek needs an API key | #19 |
| Harvesters for 9 catalogues found by the review (work queue, track C); dev.egov.bg needs a headless reader | queue |
| EU OSS Catalogue epic: federation, sync and gaps, towards one EU-wide index | #6, #10, #16 |

## To be planned (no issue yet)

- **Consensus classification.** Keep only the categories that two models agree on.
- **A union pass of the URL review** with a second model, which finds about 30% more items on long list pages.
- **Per-country and per-software pages and cards,** e.g. "1,234 reusable software records from Spain".
- **Translated detailed views.** Today only the homes exist in 24 languages.
- **Change feed.** A weekly diff of new, updated and disappeared software per catalogue, posted to Telegram and published as RSS.
- **Reuse evidence beyond the web**, e.g. tender documents (with Valutazione Comparativa and Preferiamo Software Libero).
- **Contacts for outreach.** Organisation-level only, kept outside git.
- **Proposal to the Digital Commons EDIC** on how this index can serve its members.

## Companion project

The legal research on the rules a public buyer must follow before procuring software (Open Source First) has its own roadmap at <https://opensource1st.eu/en/roadmap/>. Its results are imported here as a summary (`legal/`, #3).
