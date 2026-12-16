# Roadmap

The goal: one EU-wide, multilingual, machine-readable index of public-sector reusable software. It must be structured and replicable, so that we can tell the European portal (EU OSS Catalogue, Interoperable Europe) how to federate every source, and we must be faster and more complete than the portal ourselves. Each step has an issue; the issue is the source of truth.

## 1. Analysis, integration, import (in progress)

| Work | Issue |
|---|---|
| Multi-LLM sweep of every jurisdiction (track Q) | #19 |
| Automated URL review: scraper + LLM reading, reuse evidence (no human review) | #21 |
| Harvest the forge organisations and catalogues found by the review | #26 |
| Automated adjudication of candidate matches (same / mirror / fork / homonym) | #24 |
| Functional categories for every record (shared taxonomy) | #25 |
| Crosswalk with Valutazione Comparativa categories | #20 |

## 2. Structured, replicable, well-presented dataset

| Work | Issue |
|---|---|
| Data dictionary, provenance, reproducibility, versioned releases with DOI, download page, benchmark vs the EU OSS Catalogue | #28 |
| Site, SEO, multilingual home and social cards | #23 |

## 3. Line for the European portal

| Work | Issue |
|---|---|
| EU OSS Catalogue: federation, sync, gaps (epic) | #6 |
| One EU-wide multilingual index (design) | #10 |
| API/export prototype for the EU OSS Catalogue | #16 |
| Minimum federation profile and recommendation for the portal | #27 |

## 4. Outreach to every source (after steps 1-3)

For every catalogue, forge organisation and repository group, we write one message to the organisation that runs it. The message lists the minimum changes needed for federated integration: an export via API, standard formats (publiccode.yml, DCAT-AP/ADMS-AP, SPDX), stable IDs and incremental sync. Drafts live in `outreach/` and are **not sent** until the analysis is complete and the maintainers give their OK (AGENTS.md rule 9). The epic is #27; the earlier outreach issue is #12.
