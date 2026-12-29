# Roadmap

*Updated 25 December 2026. Dates are 2026, day/month. Every line points to a GitHub issue, and the issue is the source of truth. This page is published at <https://eureuse.eu/en/roadmap/>.*

**Goal.** One open, multilingual, machine-readable index of the software that European public administrations publish and reuse. It covers every catalogue and public forge, the same software matched across them, who publishes and who reuses it, and how ready each source is to federate. The data is replicable and well documented, so that it can show how the European portal (the EU OSS Catalogue of Interoperable Europe) should integrate every source. We also aim to be faster and more complete than the portal ourselves.

**Rule for this page.** Whoever opens, closes or substantially changes an issue updates this page in the same pull request (AGENTS.md rule 12).

## Where we are (numbers from [numbers.json](https://eureuse.eu/api/numbers.json))

| | |
|---|---|
| Software records | **50,360** |
| Catalogues and forges harvested | **69**, plus 212 public-sector GitHub organisations found by the automated URL review and the in-house forge search |
| EU Member States covered | **27 of 27** |
| Public bodies, in-house companies and associations | **1,900** |
| In-house IT companies and cost-sharing bodies for IT (consortia, shared companies, joint procurement) | **318** in 26 Member States and EU level |
| Jurisdictions with rules before procurement | **28** |
| Reuse links with evidence (who reuses what) | **417** |
| Catalogues audited for machine reuse | **58** (median score 53/100) |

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
- **21/12 — Adjudication of candidate matches (#24).** All 4,351 pairs decided without human review.
  - 1,520 by shared commits and 115 by the forge's fork parent; 2,716 by an LLM judgement with a reason.
  - Result: 1,325 same software, 903 fork, 732 mirror, 928 different software, 463 unclear (kept as candidates).
- **21/12 — In-house IT companies and cost-sharing bodies (#30).** 318 bodies from 597 leads.
  - 164 cost-sharing bodies (consortia, shared in-house companies, joint procurement, inter-municipal associations, co-development communities), 60 single-owner in-house IT companies, 94 public IT agencies.
  - Italy from the MEF census of public shareholdings; other countries from leads, so small Member States are thin (`mapping/cost-sharing/GAPS.md`).
  - Every fact has a quote found on the body's own site; a second model agrees on 92.5% of acceptances.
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

- **21/12 — Simpler navigation (#33).** The 14 menu entries became 5 sections (Software, Who, Sources, Rules, Project) with tabs inside each section, and every URL was kept.
  - Heavy pages were split without losing content: reuse evidence now has one page per country (was 1.7 MB), and catalogue health one page per catalogue (was 860 KB).
  - No page is over 300 KB.

- **24/12 — Minimum federation profile (#27), first draft.** 8 *must* and 5 *should* items for any source, each mapped to the audit criteria, plus 4 things the aggregator must do in return. Published at [/en/federation/](https://eureuse.eu/en/federation/), with a readiness record per source (`api/federation-readiness.json`).
  - Of 56 audited sources, none is fully ready yet; 5 self-hosted forges show no gap but have items still to measure; 41 are close (1–2 gaps); 10 catalogues and registries are far (3 or more), the EU OSS Catalogue among them.
  - The gaps that matter most are in the repositories: `publiccode.yml` (42 sources) and SPDX licences (40).

### Method

- **Ground rules for agents (AGENTS.md).** One issue per piece of work; polite crawling (5 seconds per host); organisation-level data only; neutrality; nothing sent to third parties without OK.
- **A pipeline of 39 stages** with a stage contract (`pipeline/stages.json`) and a work queue generated from the data (`research/queue/`, 701 tasks).
- **21/12 — Lessons learned:** see the [report of December 2026](https://eureuse.eu/en/report/).

- **28/12 — Second check of the match decisions (#24).** A second model decided 360 pairs again: 77% agreement overall, 94% on the 281 pairs where both reach a decision. Disagreements are published, not hidden.
- **28/12 — Change feed (#42).** What entered, left or changed in the index between two dated versions, as data and as an Atom feed: [/en/changes/](https://eureuse.eu/en/changes/).

## In progress

| Work | Issue | Status |
|---|---|---|
| In-house IT companies and cost-sharing bodies: first run done (318 bodies). Open: national registers outside Italy, 79 unreadable sites, a few judgements to recheck (VNG Realisatie, Inera, ANCI Digitale) | #30 | first run done 21/12; issue open for review |
| Standing discovery agent: one supervised run a week, one country per run (fewest records first), leads verified by the automated URL review, budget cap per run. Since 28/12 also a faster pass: one agent searches a country, a second one reopens every page and tries to refute it | #36 | Slovenia 24/12, Malta 28/12; second pass done on the other 25 Member States and the EU institutions: 398 leads verified, 64 rejected. The forges among them are being harvested |
| **Origin of every listing** (profile item F14, from a comment on #27): who wrote each record (the `url` the project declares against where it was read: assertion or observation) and why the source lists it (publisher, forge, dependency, request, curated). Nothing merged or removed: copies get a `copy-of` relation and stay as evidence of reuse; totals unchanged. Stage `software-origin`, [origin-summary.json](https://eureuse.eu/api/origin-summary.json) | #37 | 28/12: of 57,686 listings 46,399 are assertions, 2,843 observations, 3,708 records written by the catalogue itself, 4,688 still unknown. Open: 22 repositories on gitlab.opencode.de that answered 429 |
| **Swiss sources** (non-EU): the opencode.swiss discovery mirror (Swiss public-sector code from opensource.admin.ch, ossbenchmark.com and swiss/index, with sector and gap topics) and the federal OSS catalogue opensource.admin.ch | #38 | harvested 25/12 |
| **Complementarity with opencode.swiss and publiccode-metadata:** where the two projects complement each other, where they overlap, and 13 ideas, with different priorities seen as a value. Reflections only, no decisions; waiting for both sides | #40 | opened 25/12 |
| **Forges of in-house IT companies with none recorded.** Step 1, no LLM: forge subdomains and organisations accepted only on the body's own domain. Step 2: web research by an LLM, every claim reopened by a second one (268 confirmed, 52 rejected) | #41 | 28/12: bodies with a known forge from 12 to 123 of 318; 97 new GitHub organisations and 14 GitLab hosts or groups harvested (about 4,200 repositories; 12 more GitLab hosts are public but show no public project). 182 bodies still have no forge, portal or software (France 48, Germany 43, Italy 30) |
| **Fork divergence, phases 0, 2 and 3:** how far each declared GitHub fork has drifted from upstream, what kind of files changed, and a machine reading of the most divergent ones. Published at [/en/upstreaming/](https://eureuse.eu/en/upstreaming/) | #39 | 28/12: 1,875 forks read, 943 (50%) hold commits their upstream lacks, 636 of them in code; 236 read by a model, 406 candidate changes. Nothing proposed to anyone |
| OpenTechHub (opentechhub.io): assessed 22/12. It publishes no data licence, terms or API, so we keep only links, aggregate coverage numbers and a crosswalk of its 57 categories to our taxonomy; no service providers. Open: a licence/export request (draft, not sent) and Fabio's decision on links and on an "instead of X" view | #31 | analysis done 22/12; issue open for Fabio |

## Planned (issue open, plan written; dates set when the analysis runs above finish)

| Work | Issue |
|---|---|
| **Replicable dataset:** data dictionary done 24/12 (16 JSON Schemas, checked in CI and in the pipeline; [/en/data/](https://eureuse.eu/en/data/)) and [REPRODUCE.md](REPRODUCE.md) (three levels: offline, re-harvest, LLM stages with costs and agreement). Next: provenance on every record, dated releases with a DOI, a benchmark page against the EU OSS Catalogue | #28 |
| **Federation readiness of every source:** profile and readiness of the 56 audited sources done 24/12 ([FEDERATION-PROFILE.md](FEDERATION-PROFILE.md)); next: the audit extended to the forge organisations of #26 and the new catalogues, the drafts regenerated from the gap list, a recommendation paper for the European portal | #27 |
| **Deep analysis of every published software from a local mirror:** licences in the files, SBOM and shared dependencies, known vulnerabilities (aggregate), stack, tests and CI, who commits (organisations), standards implemented, a reuse-readiness score. Sizing done 24/12: GitHub alone is 843 GB as full clones, so the mirror goes on the secondary server with full clones up to 100 MB and blobless clones above (~150–200 GB). Pilot done 27/12 on 60 repositories (`mapping/deep-analysis/`): clone, analyse and delete works, and only about 10 GB of history needs to be kept. Next: size every active repository, then 1,000 repositories | #35 |
| **Reuse re-merging bot.** Public bodies fix and extend open-source software in their forks and copies, and most of that work never reaches the original project. The bot finds these changes, measures and explains them, publishes them, and proposes them back upstream, tracking each task on our side, on the fork and on the original. Phases: (0) divergence of declared forks; (1) undeclared forks and copies from shared history (mirror of #35, `copy-of` of #37); (2) what changed, classified from the files touched, in code first; (3) a public page /en/upstreaming/ and open data; (4) one task per candidate change, with draft issues for the fork owner and for the upstream project; (5) the bot opens issues and pull requests itself, only with consent rules agreed with maintainers (opt-out, one issue per project) and with OK; (6) shared effort with the opencode.swiss and publiccode-metadata work, openCode badges and the publiccode.yml standard | #39 |
| **Mailing to in-house IT companies:** ask each of the 318 bodies of #30 where it publishes software for reuse, and show it what the others publish. Functional addresses only, one message and at most one reminder, sent only with OK | #43 |
| **Message to researchers** on public procurement, open source and reuse: what is missing for your country? Built on "public money, public code"; public addresses only, small batches, sent only with OK | #44 |
| **Pages per country, per publisher and for in-house IT companies:** what is published, what works, what is missing and what to do next, with a comparison between countries. Licences and description files are read at each repository first, so that a gap in our data is not reported as a gap of the body. Published 29/12: 62,758 software records, 55,833 repositories read at the source (2,387 could not be read); 22,647 repositories that seemed to have no licence were checked again and 3,648 did have one; an account is linked to a body only when the body claims the whole account, not one repository | #45 |
| **Outreach to every source**, sent only after the analysis is complete and with the maintainers' OK: drafts exist for every audited source, 44 of them rewritten one by one on 27/12 | #27, #12 |
| **What each software does, in 24 languages:** a functional and semantic profile per software (description, features, users, standards, categories, EuroVoc), with every field checked against its source. It is translated from the source text with a controlled glossary and reviewed by native speakers. It is published here and offered back to each project (publiccode.yml `description.<lang>`, national catalogues, Wikidata) only with OK, starting with a pilot of 10 projects. Plan: [MULTILINGUAL-PLAN.md](MULTILINGUAL-PLAN.md) | #34 |
| Finish the multi-LLM sweep: Grok needs a new login, DeepSeek needs an API key | #19 |
| More harvesters for catalogues found by the review (work queue, track C): 8 written on 27/12 (Austria, Bulgaria, EU, France, Luxembourg, Slovenia, Sweden; the Portuguese one gave no software) | queue |
| EU OSS Catalogue epic: federation, sync and gaps, towards one EU-wide index | #6, #10, #16 |

## To be planned (no issue yet)

- **Consensus classification.** Keep only the categories that two models agree on.
- **A union pass of the URL review** with a second model, which finds about 30% more items on long list pages.
- **Per-country and per-software pages and cards,** e.g. "1,234 reusable software records from Spain".
- **Translated detailed views.** Today only the homes exist in 24 languages; they follow the profiles of #34.
- **Change feed on Telegram.** A weekly summary of the feed of #42.
- **Reuse evidence beyond the web**, e.g. tender documents (with Valutazione Comparativa and Preferiamo Software Libero).
- **Procurement monitoring.** Link each software record to the legal duties before buying ([Open Source First](https://opensource1st.eu/)) and, in Italy, to the comparative assessments ([valutazionecomparativa.it](https://valutazionecomparativa.it/)) and the requests for free or reused alternatives in tenders ([preferiamosoftwarelibero.it](https://preferiamosoftwarelibero.it/)), so that an auditor can check whether reusable software existed when a body bought something else.
- **FOSDEM 2027** (Brussels, 30–31/01) and the EU Open Source Policy Summit (29/01): meet the people working on catalogues, mirrors and `publiccode.yml`.
- **Contacts for outreach.** Organisation-level only, kept outside git.
- **Proposal to the Digital Commons EDIC** on how this index can serve its members.

## Companion project

The legal research on the rules a public buyer must follow before procuring software (Open Source First) has its own roadmap at <https://opensource1st.eu/en/roadmap/>. Its results are imported here as a summary (`legal/`, #3).
