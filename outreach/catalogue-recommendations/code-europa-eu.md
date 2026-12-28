# code.europa.eu: recommendation

**DRAFT – not sent – 27/12/2026** · Source `code-europa-eu` · To: European Commission, DG DIGIT (organisation) · Issues #27, #12

## What the forge does well

- A keyless, paged API with an "updated since" filter and announced limits. On 27/12/2026 `https://code.europa.eu/api/v4/projects?per_page=1` answered `HTTP 200`, `x-total: 2392`, `ratelimit-limit: 120`.
- Strong discovery: a sitemap with 15,461 URLs, each with `lastmod`.
- Licences detected by the forge are readable per project: `?license=true` returned `"key": "lgpl-2.1"` for the project we opened.
- All 2,305 entries we read link a repository, and 99 % are publicly reachable.
- It is already a source of the EU OSS Catalogue ("EU - Code Europa EU").

Federation readiness: 80/100, level "close". One "must" item is open (F5); F6 and F7 are not yet measured by us.

## Suggested improvements, in order

1. **publiccode.yml in more repositories (F5).** Of the 2,305 projects we read, 29 (1 %) reach the EU OSS Catalogue through a valid file. A project template with a pre-filled `publiccode.yml` and a CI job that validates it would raise this. *Benefit:* software built by the institutions becomes findable in the Commission's own catalogue. *Effort:* low for the forge, per project for publishers.
2. **Licence visible in the project list (F6).** The list response has no licence field; a reader needs one extra call per project. A nightly `projects.json` with `license.key` (SPDX), and a reminder for projects with no recognised licence file. *Benefit:* reusers filter by EUPL or other licences. *Effort:* low to medium.
3. **A licence on the project metadata (F7).** A line stating that names, descriptions and topics follow the Commission's reuse policy (CC BY 4.0), so aggregators need not ask. *Effort:* low.
4. **Publishing body with an identifier (F10).** Today the publisher is the top-level group name (for example a directorate-general or a joint undertaking). A public file mapping top-level groups to an identifier from the EU corporate-body authority table. *Benefit:* one can list what each institution publishes. *Effort:* low, one-off per group.
5. **Shared categories (F11).** 2 % of entries map to the shared taxonomy and 4 % carry any topic; the project we opened had `"topics": []` and an empty description. Suggest publiccode.yml categories as GitLab topics. *Effort:* low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 2,305 public projects (`x-total` 2,392 on 27/12/2026) |
| Origin (27/12/2026) | 2,305 assertions, basis `forge` |
| Repositories publicly reachable | 99 % (13 ask for a login, 7 not readable as git) |
| In the EU OSS Catalogue | 29 (1 %) |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-code-europa-eu> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), the list of projects without a publiccode.yml as we see it, and test a template or an export before it is published. If we misread anything, tell us and we will correct it publicly.
