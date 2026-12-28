# gchq on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `uk-gchq` · To: GCHQ (organisation) · Issues #27, #12

## What the organisation does well

- A verified organisation account with a clear statement of who publishes: 72 public repositories, all reachable, almost all original work (2 forks).
- Lifecycle is honest: 22 repositories are marked archived instead of being left silent.
- Licensing is mostly clean. Apache-2.0 is recognised on 43 repositories, and we found no mismatch between declared and detected licences in the 48 we compared.
- The collection is alive: 29 repositories were updated in 2026.

Federation readiness: level "close", audit score 43/100 on the 7 criteria the organisation controls. Two "must" items are open (F5, F6 partial). As a UK body the EU OSS Catalogue federation criterion is of limited relevance; the items below matter for any reuser.

## Suggested improvements, in order

1. **Close the licence gaps (F6).** On 27/12/2026 the GitHub API reported no licence for 16 repositories (11 of them not archived) and `NOASSERTION` for 8. The file we opened (`event-logging/LICENCE.txt`) holds the short Apache-2.0 notice with a Crown Copyright line, not the full licence text, which is why detection fails. Replace it with the full text and keep the notice in `NOTICE`. *Benefit:* reusers and scanners see the licence without reading files. *Effort:* low.
2. **publiccode.yml on the flagship projects (F5).** Code search for `publiccode.yml` returned `total_count: 0` today. Three or four widely used tools would be enough to start, with `developmentStatus`, `maintenance.type` and `legal.license` as SPDX. *Benefit:* public-sector catalogues in several countries can list the tools with accurate maintenance status. *Effort:* low per repository.
3. **Topics from a shared vocabulary (F11).** 19 repositories carry topics; one maps to the shared taxonomy. Adding one or two publiccode.yml categories (for example `it-security`, `data-analytics`) as topics helps administrations searching by function. *Effort:* low.
4. **Descriptions everywhere.** 15 repositories have no description. One sentence each. *Effort:* very low.
5. **A feedback route for metadata (F8).** The organisation profile links the corporate website; a line in a profile README pointing to the preferred channel for questions (for instance each repository's issue tracker) would remove the guesswork. *Effort:* very low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 72 (72 on 27/12/2026) |
| Origin (27/12/2026) | 72 assertions, basis `publisher` |
| Licence recognised by the forge | 67 % (48 of 72); 8 with an unrecognised file |
| Archived | 22 |
| publiccode.yml | 0 repositories |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-uk-gchq> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share the list of repositories behind each number and our harvester (AGPL-3.0), and review a publiccode.yml draft. If a repository is intentionally unlicensed or we misread anything, tell us and we will correct our pages publicly.
