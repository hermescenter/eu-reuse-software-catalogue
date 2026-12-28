# Portál otevřeného kódu (code.gov.cz): recommendation

**DRAFT – not sent – 27/12/2026** · Source `cz-code-gov-cz` · To: Digital and Information Agency, DIA (organisation) · Issues #27, #12

## What the forge does well

- A keyless, paged API with an "updated since" filter. On 27/12/2026 `https://code.gov.cz/api/v4/projects?per_page=1` answered `HTTP 200`, `x-total: 32`.
- Limits are announced in headers: `ratelimit-name: throttle_unauthenticated_api`, `ratelimit-remaining: 99`.
- One national place for public code: all 29 entries we read link a repository, and 100 % are publicly reachable.
- No "must" item of the federation profile is missing.

Federation readiness: 75/100, level "to verify": F5, F6 and F7 are not yet measured by us, so the points below are partly questions.

## Suggested improvements, in order

1. **publiccode.yml in the repositories, then registration with the EU OSS Catalogue (F5).** The portal is not among the catalogue's sources today, and none of its projects is listed there. We could not measure how many repositories already hold the file (anonymous file search is not available). A project template and a CI job that validates `publiccode.yml`, then a request to be added as a source. *Benefit:* Czech public software becomes findable across the EU. *Effort:* low for the forge, per project for publishers.
2. **A licence file the forge recognises (F6).** The most recently active project, opened with `?license=true` on 27/12/2026, returned `"license": null`. One project is not a measurement; a reminder to owners without a recognised `LICENSE` file, and a nightly `projects.json` with `license.key` (SPDX), would make the picture clear. *Benefit:* a reuser knows at once whether the code may be reused. *Effort:* low to medium.
3. **A licence on the project metadata (F7).** One line in the terms of use stating that names, descriptions and topics may be reused (CC0 1.0 or CC BY 4.0). *Effort:* low.
4. **Shared categories and an English line (F11/F12).** 7 % of entries carry any topic; on 27/12/2026, 3 of 32 projects had topics and 17 had a description. Suggest publiccode.yml categories as GitLab topics and a one-line English description. *Benefit:* findable by function, also for non-Czech readers. *Effort:* low per project.
5. **Publishing body with an identifier (F10).** The publisher is the top-level group name. A public file mapping each group to the body's IČO (or Wikidata id) would let catalogues join by organisation. *Effort:* low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 29 public projects (`x-total` 32 on 27/12/2026) |
| Origin (27/12/2026) | 29 assertions, basis `publisher` |
| Repositories publicly reachable | 100 % |
| In the EU OSS Catalogue | 0 (not a source) |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-cz-code-gov-cz> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), help draft a publiccode.yml template with Czech and English fields, and test an export before it is published. If we misread anything, or the API is not meant to be read by others, tell us and we will correct it or stop.
