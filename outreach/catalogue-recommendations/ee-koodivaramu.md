# Koodivaramu (koodivaramu.eesti.ee): recommendation

**DRAFT – not sent – 27/12/2026** · Source `ee-koodivaramu` · To: Information System Authority, RIA (organisation) · Issues #27, #12

## What the forge does well

- A keyless, paged API with an "updated since" filter. On 27/12/2026 `https://koodivaramu.eesti.ee/api/v4/projects?per_page=1` answered `HTTP 200`, `x-total: 567`.
- Limits are announced in headers: `ratelimit-limit: 360`, `ratelimit-name: throttle_unauthenticated_api`.
- One national place for state code: all 561 entries we read link a repository, and 99 % are publicly reachable.
- No "must" item of the federation profile is missing.

Federation readiness: 75/100, level "to verify": F5, F6 and F7 are not yet measured by us, so the points below are partly questions.

## Suggested improvements, in order

1. **publiccode.yml in the repositories, then registration with the EU OSS Catalogue (F5).** Koodivaramu is not among the catalogue's sources today, so none of its projects is listed there. We could not measure how many repositories already hold the file (anonymous file search is not available). A project template and a CI job that validates `publiccode.yml`, then a request to be added as a source. *Benefit:* Estonian state software becomes findable across the EU. *Effort:* low for the forge, per project for publishers.
2. **A licence file the forge recognises (F6).** The project we opened with `?license=true` returned `"license": null`. This is one project, not a measurement; a reminder to owners of projects without a recognised licence file, and a nightly `projects.json` with `license.key` (SPDX), would make the picture clear. *Benefit:* a reuser knows at once whether the code may be reused. *Effort:* low to medium.
3. **A licence on the project metadata (F7).** One line in the terms of use stating that names, descriptions and topics may be reused (CC0 1.0 or CC BY 4.0). *Effort:* low.
4. **Shared categories and an English line (F11/F12).** 1 % of entries carry any topic; the project we opened had `"topics": []` and an empty description. Suggest publiccode.yml categories as GitLab topics and a one-line English description. *Benefit:* findable by function, also for non-Estonian readers. *Effort:* low per project.
5. **Publishing body with an identifier (F10), and a sitemap (F13).** A public file mapping top-level groups to the body's registry code; `/sitemap.xml` answered 404 on 13/12/2026. *Effort:* low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 561 public projects (`x-total` 567 on 27/12/2026) |
| Origin (27/12/2026) | 561 assertions, basis `forge` |
| Repositories publicly reachable | 99 % (4 ask for a login) |
| In the EU OSS Catalogue | 0 (not a source) |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-ee-koodivaramu> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), help draft a publiccode.yml template with Estonian and English fields, and test an export before it is published. If we misread anything, or the API is not meant to be read by others, tell us and we will correct it or stop.
