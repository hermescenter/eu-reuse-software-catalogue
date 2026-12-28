# Forge ADULLACT (gitlab.adullact.net): recommendation

**DRAFT – not sent – 27/12/2026** · Source `fr-adullact-forge` · To: ADULLACT (organisation) · Issues #27, #12

## What the forge does well

- A keyless, paged API with totals and documented limits: on 27/12/2026 `https://gitlab.adullact.net/api/v4/projects` answered `HTTP 200` with `x-total: 749`, `x-total-pages: 8` and `ratelimit-*` headers.
- Incremental reading works: the API accepts `last_activity_after`, so a catalogue can ask only for what changed.
- Stable project ids and URLs; 99 % of the 390 repositories we checked are publicly reachable.

Federation readiness: audit score 67/100, level "close". Open "must" items: F3 (partial) and F6; F5 and F7 not yet measured.

## Suggested improvements, in order

1. **Say that polite API reading is welcome (F3).** On 27/12/2026 `/explore` returned the Anubis page ("Making sure you're not a bot!") to a browser user-agent, while the API answered a plain identified bot. A reasonable set-up; one line on the forge home or in `robots.txt` naming the API as the way in, with the limit, would remove the doubt. *Benefit:* less load on the web interface. *Effort:* low.
2. **Licences visible in bulk (F6).** The project list has no licence field; it appears only one project at a time with `?license=true`. In a sample of 10 projects read that way today, 6 returned a licence (AGPL-3.0, CeCILL, GPL-3.0+) and 4 returned none. A nightly `projects.json` with the SPDX id, or a reminder to project owners without a `LICENSE` file, would close this. *Benefit:* users can filter by licence. *Effort:* low to medium.
3. **publiccode.yml on the products offered for reuse (F5).** We could not measure presence: file search is not open to anonymous readers. *Benefit:* automatic listing in national and EU catalogues; none of the entries is in a federated catalogue today. *Effort:* medium.
4. **Publisher identifier and categories (F10/F11).** The publisher is the top-level group name; 8 % of projects carry a topic. A SIREN number in the group description and publiccode.yml `categories` would make both machine-readable. *Effort:* low per group.

## What we measured

| | |
|---|---|
| Projects in our listing (13/12/2026) | 390 (the API reports 749 public projects on 27/12/2026) |
| Origin (27/12/2026) | 390 observations, basis `forge` |
| Reachable | 99 % (5 require a login) |
| Licence | 11 of 390 in our audit, an undercount on our side (see item 2) |
| Carrying a topic / mapped to shared categories | 8 % / 4 % |
| Also in a federated catalogue | 0 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-fr-adullact-forge> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

Our licence figure for this forge is too low because our check did not ask for `license=true`; we will correct it before anything is sent. We can share our harvester (AGPL-3.0) and test an export before you publish it. If the API is not meant for this use, or we misread anything, tell us and we will correct it publicly.
