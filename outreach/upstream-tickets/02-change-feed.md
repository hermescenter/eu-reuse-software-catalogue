# Add a change feed and an `updated_since` filter

> **Status: draft — not filed.** Target: EU OSS Catalogue team (tracker: https://code.europa.eu/eu-oss-catalogue/conf/-/issues; fallback: https://interoperable-europe.ec.europa.eu/contact). Prepared 2026-12-14 by Open Source First (agent-drafted, human review pending). See [INDEX.md](INDEX.md).

## Context

The catalogue re-reads every provider once a day and saves a new revision of a solution when its data changes. When a provider stops returning a solution, the solution loses that provider and is archived once it has none left (`MOD/src/EuOssCatalogue.php`, cleanup after each fetch, consulted 2026-12-14). None of this is visible from outside. No entry shows a last-update date, and there is no feed. Anyone keeping a copy in sync must re-read every page.

## Evidence

- 0 % of EU OSS entries carry a last-update date. Audit criterion *incremental updates* = 0: https://hermescenter.github.io/eu-reuse-software-catalogue/en/catalogue-health/#c-eu-oss-catalogue
- Stale entries we can see only by comparing with other catalogues: 7 repositories archived on the forge but still listed, 22 entries inactive in Developers Italia but still listed, and 87 versions older than another catalogue's: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#stale

## Proposal

1. `updated_since=<ISO 8601>` on the solutions endpoint of [01](01-api-bulk-export.md), sorted by `changed`.
2. `GET /api/eu-oss/v1/changes?since=` lists `created`, `updated`, `archived`, `unarchived` and `deleted` events with the solution id, URL and time. Deletions are kept as tombstones for at least 90 days.
3. An Atom feed of the same events for people and simple tools.
4. Optionally, the field-level diff of each update, taken from the existing revision log ("Update, because data has been changed in …").

## Acceptance criteria

- [ ] A client can fetch only the solutions changed since a given time.
- [ ] Archiving and deletion are visible as events, not only as disappearance.
- [ ] Each solution shows and exports its last-update time.
- [ ] On our next audit, criterion *incremental updates* scores 2 (tracked at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#targets).

## Links

- Improvement plan, change 1.2: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/plan/
- Patch design (change feed and tombstones): https://github.com/hermescenter/eu-reuse-software-catalogue/tree/main/proposals/eu-oss-api
