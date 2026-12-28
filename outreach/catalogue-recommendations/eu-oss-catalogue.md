# EU Open Source Solutions Catalogue: recommendations for federation readiness

**DRAFT – not sent – 27/12/2026** · source `eu-oss-catalogue` · addressee: European Commission, DG DIGIT (Interoperable Europe / OSOR), organisation level · #27, #12

The Hermes Center, a non-profit association, runs the EU Reuse Software Catalogue (https://eureuse.eu). We measured how easily machines can copy your catalogue and keep it in sync, against a draft federation profile (F1–F14, https://eureuse.eu/en/federation/).

## What works well

- The only EU-level hub, federating 12 sources.
- Every one of the 1,286 entries we read has a stable identifier, its own page and a repository link; 99% of those repositories are publicly reachable.
- Licences are almost all SPDX (97% of declared values); 88% of entries use the shared publiccode.yml categories.

## Suggested improvements, in order

1. **F3 – let identified crawlers in, document the limit.** Today (27/12/2026) a plain request to `/eu-oss-catalogue/feed.xml` returned `HTTP 429` with a page titled "Sorry" and `retry-after: 0.000`; only a headless browser passes. Allow clients that send a contact User-Agent and publish the rate limit. *Benefit:* national catalogues and researchers can check their own entries without browser automation. *Effort:* low (WAF rule plus one documentation line).
2. **F1 – one keyless export.** Publish the full list as a JSON file (or enable a read-only JSON API) at a stable URL; today a copy needs 67 HTML pages. *Benefit:* fewer requests on your servers; reuse by procurement tools. *Effort:* medium.
3. **F14 – show where each record comes from.** Per entry, expose `fetched_from` (where the publiccode.yml was read), the `url` it declares, the national `source` and the admission `basis`. *Benefit:* users can tell an original project from a copy or mirror. *Effort:* medium (the data is already in the harvest).
4. **F7 – state a licence for the catalogue data** (CC0 or CC BY 4.0) in the footer and in the export. *Benefit:* legal certainty for reusers. *Effort:* low.
5. **F9/F10 – last-update date and publishing organisation as structured fields** (`modified`, `organisation.uri`), plus an updated-since filter. *Benefit:* buyers see who stands behind a solution and how fresh it is. *Effort:* medium.

## What we measured

- Audit score 41/100 (access 21, freshness 50, quality 60, openness 50): https://eureuse.eu/en/catalogue-health/#c-eu-oss-catalogue
- Must items F1, F3, F7, F14 missing; F5, F6 partial: https://eureuse.eu/en/eu-oss/
- Origin (reading publiccode.yml from each repository): 961 entries declare the repository they are listed with, 221 declare a different one (copies, mirrors or forks), 71 could not be read, 33 unresolved; admission basis not exposed for any of the 1,286.
- Licences: 72 of 544 comparable entries differ from the licence detected in the repository.
- Entries read on 13/12/2026; only item 1 was re-checked today.

## Offer

We can share the list of 221 entries with a differing declared url and the licence differences, and test an export before release. If we misread anything, please tell us and we will correct the public record.

Hermes Center – EU Reuse Software Catalogue
