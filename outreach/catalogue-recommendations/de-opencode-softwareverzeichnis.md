# openCoDE Softwareverzeichnis: recommendation

**DRAFT – not sent – 27/12/2026** · Source `de-opencode-softwareverzeichnis` · To: ZenDiS (organisation) · Issues #27, #12

## What the directory does well

- It is curated on top of real repositories: 424 of the 442 entries we read have a `publiccode.yml` in their GitLab project (96 %).
- Repository links are healthy: of 416 distinct repositories checked, all but one are publicly readable.
- Stable entry pages (`/de/open-project-8047`), server-rendered, and a sitemap with 456 URLs, each with `lastmod`.
- It is already a source of the EU OSS Catalogue ("DE - Open Code").

Federation readiness: 61/100, level "far", with four "must" items open (F1, F6, F7, F14).

## Suggested improvements, in order

1. **One machine-readable list of the directory (F1).** On 27/12/2026 `https://software.opencode.de/de/verzeichnis` answered `HTTP 200` as HTML only; we found no JSON link, feed or export in the page, and had to read about 50 result pages. A nightly `verzeichnis.json` (entry id, GitLab project id, repository URL, `lastmod`) at a stable URL would do. *Benefit:* authorities and other catalogues reuse the curated selection without scraping. *Effort:* low to medium.
2. **A licence on the directory data (F7).** We found none for the directory itself (licences are stated per project). One line in the footer or imprint: CC0 1.0 or CC BY 4.0 for names, descriptions and categories. *Benefit:* legal certainty for anyone republishing the list. *Effort:* low.
3. **Current SPDX identifiers (F6).** 84 % of entries declare a licence, 77 % of the values are valid SPDX, and 86 use deprecated ids (typically `GPL-3.0` instead of `GPL-3.0-only`/`-or-later`). A lint hint in the publishing guide fixes it at the source. *Benefit:* reliable licence filters. *Effort:* low.
4. **Say why each entry is listed (F14).** Expose, per entry, the repository the record was read from next to the `url` declared in its `publiccode.yml`, and the admission basis (`publisher`, `curated`…). 17 entries point to GitLab projects that the public API answers with 404. *Benefit:* users can tell first-party publication from a curated reference. *Effort:* medium.
5. **Shared categories and a second language (F11/F12).** 11 % of entries carry any category and none map to the publiccode.yml vocabulary; no entry has descriptions in two languages. *Effort:* medium.

## What we measured

| | |
|---|---|
| Entries read (harvest still in progress, 27/12/2026) | 442 |
| With publiccode.yml | 424 (96 %) |
| Repositories reachable | 415 of 416 checked |
| Origin per listing | not yet in our origin table: a gap on our side |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-de-opencode-softwareverzeichnis> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>

## Offer

We may have missed an existing export or API: if so, please point us to it and we will correct the audit publicly. We can share our harvester (AGPL-3.0), the deprecated SPDX values and the 17 unresolved project ids.
