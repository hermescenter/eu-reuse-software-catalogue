# Open Source Register (developer.overheid.nl): recommendation

**DRAFT – not sent – 27/12/2026** · Source `nl-oss-register` · To: Developer Overheid (organisation) · Issues #27, #12

## What the register does well

- Every one of the 3,238 entries links a repository, and all but one of those repositories are publicly reachable.
- Every publishing organisation carries a TOOI identifier, so "who published this" is machine-readable (F10 met).
- The register shows which repositories have a `publiccode.yml` (130 of 3,238) and a completeness score, which nudges publishers in the right direction.
- Listing pages are server-rendered and readable by any client; it is already a source of the EU OSS Catalogue.

Federation readiness: 56/100, level "far", with five "must" items open (F1, F5, F6, F7, F14).

## Suggested improvements, in order

1. **Keyless read access (F1).** On 27/12/2026 `https://api.developer.overheid.nl/oss-register/v1/repositories` answered `HTTP 401` with `Missing credentials (Authorization or x-api-key)`. Allow anonymous `GET`, or publish a nightly `repositories.json` at a stable URL. *Benefit:* municipalities and other catalogues reuse the register without registering or reading the HTML pages one by one. *Effort:* low.
2. **A licence on the register data (F7).** We found no statement. Add a footer line and a `license` field in the API (CC0 1.0 or CC BY 4.0). *Benefit:* reusers know they may copy it. *Effort:* low.
3. **Licence per entry as SPDX (F6).** No entry declares a licence, although the forges report one for 41 % of the repositories. Copy the forge value into a `license` field (SPDX id) and show "unknown" otherwise. *Benefit:* buyers can filter on EUPL-1.2 or any other licence. *Effort:* low to medium.
4. **Origin of each entry (F14).** Expose the `url` declared in `publiccode.yml` next to the repository the record was read from, and a `basis` field (`publisher`). Where a `publiccode.yml` exists we found 108 first-party entries and 11 where the file declares another repository (copies or forks). *Benefit:* users reach the maintained original. *Effort:* low once the file is parsed.
5. **`robots.txt` and a sitemap (F13).** `https://oss.developer.overheid.nl/robots.txt` answered `HTTP 404` on 27/12/2026. *Benefit:* search engines index the entries and polite crawlers know the rules. *Effort:* low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 3,238 |
| Repositories publicly reachable | 3,237 of 3,238 |
| With `publiccode.yml` | 130 |
| Origin (27/12/2026) | 108 assertions, 11 observations, 4 unresolved, 3,115 unknown (no `publiccode.yml`); basis `publisher` for all |
| Licence declared in the register | 0 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-nl-oss-register> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvesting code (AGPL-3.0), send the 11 entries whose declared `url` differs, or test an open endpoint before it is announced. We read the HTML pages, not the API, so if the API already offers some of this to key holders, or if we misread anything, tell us and we will correct our pages publicly.
