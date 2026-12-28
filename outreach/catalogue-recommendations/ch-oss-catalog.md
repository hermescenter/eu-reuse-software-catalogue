# OSS-Katalog (opensource.admin.ch): recommendation

**DRAFT – not sent – 27/12/2026** · Source `ch-oss-catalog` · To: Swiss Federal Chancellery (organisation) · Issues #27, #12

## What the catalogue does well

- A keyless REST API on open-source software that others already know (developers-italia-api). On 27/12/2026 `/v1/software?page[size]=5` answered `HTTP 200`, JSON, with keyset paging in `links.next`.
- Each record returns the raw `publiccodeYml` of the project, with `createdAt` and `updatedAt` (the record we read was refreshed today, `2026-12-27T00:20:21Z`).
- The record's `url` (the repository that was read) sits next to the `url` declared inside the publiccode.yml: the first half of profile item F14 is already there.
- Licences: declared for 100 % of 187 entries, 99 % valid SPDX. 81 % of entries use the shared publiccode.yml categories.

Federation readiness: 67/100, level "close", with two "must" items open (F7, F14).

## Suggested improvements, in order

1. **A licence on the catalogue data (F7).** We found none on the site or in the API. One line in the site footer and in the API documentation (CC0 1.0 or CC BY 4.0, or the federal open-data terms). *Benefit:* cantons, communes and other catalogues may reuse the list with certainty. *Effort:* low.
2. **State the admission basis (F14, second half).** Say per publisher why its software is listed (`publisher`: the body's own repositories; `curated` where the catalogue added a third-party project), for example as a field on `/v1/publishers`. In our reading 183 listings are the project's own assertion and 4 are observations of someone else's repository. *Benefit:* users can tell first-party publication from a reference. *Effort:* low.
3. **robots.txt and a sitemap (F13).** On 27/12/2026 `https://www.opensource.admin.ch/robots.txt` answered `HTTP 404`, and the site redirects by browser language with JavaScript. A static `robots.txt` and a `sitemap.xml` with `lastmod` per entry page. *Benefit:* entries become findable in search engines. *Effort:* low.
4. **An updated-since filter and a documented API host (F9).** `updatedAt` exists; a `?updatedAfter=` filter (or documenting the sort order) lets a copy stay current with one request. A stable API host name under `admin.ch` with documented limits would reassure reusers. *Effort:* low to medium.
5. **More than one language (F12).** 6 % of entries have descriptions in two or more languages; most are English only. Encouraging a `de`/`fr`/`it` short description in publiccode.yml serves the catalogue's own audience first. *Effort:* medium, on the publishers' side.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026; re-read in full 25/12/2026) | 187 |
| Origin (27/12/2026) | 183 assertions, 4 observations; basis `publisher` |
| Repository linked | 100 %; 14 checked so far, all reachable |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-ch-oss-catalog> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

If a data licence or a sitemap exists and we missed it, tell us and we will correct the audit publicly. We can share our harvester (AGPL-3.0).
