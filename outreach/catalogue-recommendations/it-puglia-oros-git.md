# Regione Puglia GitLab (oros-git.regione.puglia.it): recommendation

**DRAFT – not sent – 27/12/2026** · Source `it-puglia-oros-git` · To: Regione Puglia / InnovaPuglia (organisations) · Issues #27, #12

## What the forge does well

- A keyless, paged API with an "updated since" filter. On 27/12/2026 `https://oros-git.regione.puglia.it/api/v4/projects?per_page=1` answered `HTTP 200`, `X-Total: 27`.
- All 23 entries we read link a repository, and 100 % are publicly reachable.
- About half of the entries (52 %) are already listed in a federated catalogue; no "must" item of the federation profile is missing.

Federation readiness: 71/100, level "to verify": F5, F6 and F7 are not yet measured by us, so the points below are partly questions.

## Suggested improvements, in order

1. **publiccode.yml in every repository (F5).** We could not measure which repositories hold the file (anonymous file search is not available). A project template and a CI job that validates `publiccode.yml` would help. *Benefit:* every project released for reuse becomes findable nationally and across the EU. *Effort:* low for the forge, per project for publishers.
2. **A licence file the forge recognises (F6).** The most recently active project, opened with `?license=true` on 27/12/2026, returned `"license": null`. One project is not a measurement; a reminder to owners without a recognised `LICENSE` file, and a nightly `projects.json` with `license.key` (SPDX), would make the picture clear. *Benefit:* a reuser knows at once whether the code may be reused. *Effort:* low to medium.
3. **Descriptions, topics and an English line (F11/F12).** On 27/12/2026, 9 of 27 projects had a description and none had topics. Suggest publiccode.yml categories as GitLab topics and a short description in Italian and English. *Benefit:* findable by function, also outside Italy. *Effort:* low per project.
4. **Publishing body with an identifier (F10), and a licence on the metadata (F7).** The publisher is the top-level group name. A public file mapping each group to its IPA code, and one line stating that names and descriptions may be reused (CC0 1.0 or CC BY 4.0). *Effort:* low.
5. **Documented limits and a contact (F3/F8).** The API sent no rate-limit headers on 27/12/2026, and we found no contact page for the forge (checked 13/12/2026). An "about this forge" page with the limit and a functional address would close both. *Effort:* low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 23 public projects (`X-Total` 27 on 27/12/2026) |
| Origin (27/12/2026) | 23 assertions, basis `publisher` |
| Repositories publicly reachable | 100 % |
| Also in a federated catalogue | 52 % of entries |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-it-puglia-oros-git> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), help draft a publiccode.yml template, and test an export before it is published. If we misread anything, or the API is not meant to be read by others, tell us and we will correct it or stop.
