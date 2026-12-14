# Keep the identifier of each source catalogue entry

> **Status: draft — not filed.** Target: EU OSS Catalogue team (tracker: https://code.europa.eu/eu-oss-catalogue/conf/-/issues; fallback: https://interoperable-europe.ec.europa.eu/contact). Prepared 2026-12-14 by Open Source First (agent-drafted, human review pending). See [INDEX.md](INDEX.md).

## Context

A solution is keyed on its git URL (`oss_git_url`), and `oss_source` stores only the provider label. The record the catalogue read is not kept: no Developers Italia id, no openCoDE project id, no offentligkod.se entry. As a result:

- a user cannot go from an EU OSS solution back to the national catalogue entry, which often holds more data (Italian accessibility and interoperability declarations, French SILL referents' usage, Swedish descriptions);
- national catalogues cannot tell which of their entries the EU catalogue shows, so they cannot check synchronisation;
- deduplication across catalogues relies only on an exact URL match, which fails for mirrors, monorepos and moved repositories.

## Evidence

- Field configuration of the module (`MOD/config/install/field.field.node.oss_solution.*.yml`, consulted 2026-12-14): no field for a source entry id or URL. Only `oss_platform_reference` exists, and it is the forge-side reference.
- Our matching of 34,820 software records found that 1,134 of the 1,286 EU OSS entries are also listed in another catalogue we read. All of these links had to be rebuilt from repository URLs: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/
- Sync loss per provider, which source IDs would make checkable by the providers themselves: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#sync

## Proposal

1. Add a multi-valued field `oss_source_ref` with `{provider, source_id, source_url, first_seen, last_seen}`. Fill it in the provider plugins, which already hold the source record when they yield a repository URL.
2. Show it on the solution page ("Listed in: Developers Italia → link") and include it in the export ([01](01-api-bulk-export.md)).
3. Publish per provider the list of source entries read, with the outcome (created, updated, rejected as invalid, unsupported forge).

## Acceptance criteria

- [ ] Every solution from a catalogue provider links back to the source entry.
- [ ] The export contains the source ids, so a provider can compute its own sync loss.
- [ ] Our metric "sync loss per provider" can be computed from the export, without scraping.

## Links

- Improvement plan, change 1.3: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/plan/
- Patch design (field and provider change): https://github.com/hermescenter/eu-reuse-software-catalogue/tree/main/proposals/eu-oss-api
- Our identity model: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/SOFTWARE-IDENTITY.md
