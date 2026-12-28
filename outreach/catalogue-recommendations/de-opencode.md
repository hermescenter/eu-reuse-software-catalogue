# openCode (gitlab.opencode.de): recommendation

**DRAFT – not sent – 27/12/2026** · Source `de-opencode` · To: ZenDiS, Zentrum für Digitale Souveränität (organisation) · Issues #27, #12

## What the forge does well

- A keyless, paged API with an "updated since" filter. On 27/12/2026 `https://gitlab.opencode.de/api/v4/projects?per_page=1` answered `HTTP 200`, `x-total: 4279`.
- Rate limits are announced in headers: we saw `ratelimit-limit: 60`, `ratelimit-name: throttle_unauthenticated_api`. Our audit still says limits are undocumented; we will update it.
- Licences detected by the forge are readable per project: `?license=true` returned `"key": "apache-2.0"` for the project we opened.
- It is already a source of the EU OSS Catalogue ("DE - Open Code", 572 solutions).

Federation readiness: 73/100, level "close". One "must" item is open (F5); F6 and F7 are not yet measured by us.

## Suggested improvements, in order

1. **publiccode.yml in more repositories (F5).** 572 of the 3,542 projects we read (16 %) reach the EU OSS Catalogue through a valid file. A project template and a ready-made CI job that validates `publiccode.yml` would raise this. *Benefit:* projects become findable by function across the EU. *Effort:* low for the forge, per project for publishers.
2. **Licence visible in the project list (F6).** The list response has no licence field; a reader needs one extra call per project. A nightly `projects.json` with `license.key` (SPDX) per project, and a reminder for projects with no recognised licence file, would close this. *Benefit:* users can filter by licence. *Effort:* low to medium.
3. **A licence on the project metadata (F7).** One line in the terms of use stating that names, descriptions and topics may be reused (CC0 1.0 or CC BY 4.0). *Effort:* low.
4. **Publishing body with an identifier (F10).** Today the publisher is the top-level group name. A small public file mapping top-level groups to the body's official identifier (or Wikidata id). *Benefit:* "what does this authority publish" becomes answerable. *Effort:* low, one-off per group.
5. **Shared categories (F11).** 4 % of entries map to the shared taxonomy; the project we opened had `"topics": []`. Suggest publiccode.yml categories as GitLab topics. The sitemap also answered with 0 URLs on 13/12/2026. *Effort:* low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 3,542 public projects (`x-total` 4,279 on 27/12/2026; we have not yet explained the difference) |
| Origin (27/12/2026) | 3,542 assertions, basis `forge` |
| Repositories publicly reachable | 99 % (22 not readable as git, 4 ask for a login) |
| In the EU OSS Catalogue | 572 (16 %) |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-de-opencode> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), the list of projects without a publiccode.yml as we see it, and test a `projects.json` before it is published. The software directory (Softwareverzeichnis) is covered in a separate note. If we misread anything, tell us and we will correct it publicly.
