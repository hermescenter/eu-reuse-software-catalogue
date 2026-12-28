# GRNET GitLab (gitlab.grnet.gr): recommendation

**DRAFT – not sent – 27/12/2026** · Source `gr-grnet-gitlab` · To: GRNET, National Infrastructures for Research and Technology (organisation) · Issues #27, #12

## What the forge does well

- A keyless, paged API with a total count. On 27/12/2026 `https://gitlab.grnet.gr/api/v4/projects?per_page=1` answered `HTTP 200`, `X-Total: 156`.
- Incremental reading works: the API accepts `last_activity_after`, so a reader fetches only what changed.
- All 139 projects we read on 13/12/2026 link a repository and all were publicly reachable.

Federation readiness: 71/100, level "to verify": no "must" item is missing, but F5, F6 and F7 are not yet measured by us, so some points below are questions.

## Suggested improvements, in order

1. **A licence file the forge recognises (F6).** The project we opened today with `?license=true` returned `"license": null`. One project is not a measurement. A reminder to owners of projects without a standard LICENSE file would let the API show `license.key` (SPDX). *Benefit:* a reuser knows at once whether the code may be reused. *Effort:* low per project.
2. **publiccode.yml in reusable projects, then registration with the EU OSS Catalogue (F5).** The forge is not a source of that catalogue, so none of its projects is listed there. We could not count existing files (anonymous file search is not available). A project template and a CI job validating `publiccode.yml` would do it. *Effort:* low for the forge, per project for publishers.
3. **Topics and an English line (F11/F12).** 5 % of projects carry any topic and 3 % map to shared categories; the project we opened had `"topics": []`. Suggest publiccode.yml category names as GitLab topics. *Benefit:* visitors can browse by function. *Effort:* low per project.
4. **Publishing body with an identifier (F10).** The publisher is the top-level group name. A small public file mapping groups to the responsible body (with a registry or Wikidata identifier) would separate GRNET services from hosted project consortia. *Effort:* low.
5. **Documented limits, a sitemap and a metadata licence (F3/F13/F7).** Today's response carried no `RateLimit` headers and `/sitemap.xml` answered 302 (404 on 13/12/2026). Enabling the unauthenticated API limit announces it in headers; one line on the help page can state the limit and that names, descriptions and topics may be reused (CC0 1.0 or CC BY 4.0). *Effort:* low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 139 public projects (`X-Total` 156 on 27/12/2026) |
| Origin (27/12/2026) | 139 assertions, basis `publisher` |
| Licence, publiccode.yml | not measured yet |
| In the EU OSS Catalogue | 0 (not a source) |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-gr-grnet-gitlab> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), help draft a publiccode.yml template with Greek and English fields, and test an export before it is published. If we misread anything, or the API is not meant to be read by others, tell us and we will correct it or stop.
