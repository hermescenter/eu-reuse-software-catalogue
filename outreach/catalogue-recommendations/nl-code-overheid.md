# code.overheid.nl: recommendation

**DRAFT – not sent – 27/12/2026** · Source `nl-code-overheid` · To: the team running code.overheid.nl, Ministry of the Interior and Kingdom Relations (organisation) · Issues #27, #12

## What the forge does well

- A government-wide forge on open-source software, readable without an account: on 27/12/2026 `https://code.overheid.nl/explore/repos` answered `HTTP 200` and its footer read "Powered by Forgejo Version: 15.0.15".
- A keyless, paged API with total counts; we read all 248 public repositories on 13/12/2026 and all 248 answer.
- Mirrors are named as mirrors (for example the `mirror-…` repositories on today's first page), so origin is visible (F14 met).

Federation readiness: level "to verify", audit score 68/100. No "must" item is known to be missing; three could not be measured from outside (F5, F6, F7).

## Suggested improvements, in order

1. **Say that the API may be read, and at what rate (F3).** Today's `robots.txt` is "The default Forgejo robots.txt" and contains `Disallow: /api/`, while the API is the only way to list the forge. We saw no rate-limit headers. A short page stating that read-only API use is welcome, with a limit, removes the doubt. *Benefit:* other government catalogues can mirror the index without asking. *Effort:* low.
2. **Licence and `publiccode.yml` per repository (F5, F6).** The listing we read carries no licence, and we could not search files anonymously, so both are unmeasured. A guideline for participating organisations: a `LICENSE` file and a `publiccode.yml` at the root. *Benefit:* users can filter by licence. *Effort:* low for the guideline, medium to adopt.
3. **A visible contact (F8).** We found no contact or "about" link in today's footer (only "Licenses" and "API"). A link to a contact page or functional address. *Effort:* low.
4. **Dates for incremental copies (F9, F13).** Today's `sitemap.xml` is an index of 14 files without `lastmod`, and the API sorts by update but has no updated-since filter. Adding `lastmod` is enough. *Effort:* low to medium.
5. **Organisation identifiers and categories (F10, F11).** The publisher is the group name; 23 % of repositories carry a topic and 2 % map to shared categories. An official organisation identifier in the group description, and `categories` in `publiccode.yml`. *Effort:* low per organisation.

## What we measured

| | |
|---|---|
| Repositories read (13/12/2026) | 248, all reachable |
| Origin (27/12/2026) | 136 assertions, 111 observations, 1 unknown; basis `forge` |
| Licence, `publiccode.yml` | not measured |
| Also in a federated catalogue | 63 % |
| Topics / shared categories | 23 % / 2 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-nl-code-overheid> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can share our harvester (AGPL-3.0), send the list behind each number, or test a feed or export before you publish it. Out of respect for `robots.txt` we did not call the API again today, so API details date from 13/12/2026; if they changed, or if we misread anything, tell us and we will correct our pages publicly.
