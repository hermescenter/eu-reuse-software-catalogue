# diggsweden on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `se-digg` · To: Digg, Agency for Digital Government (organisation) · Issues #27, #12

## What the organisation does well

- publiccode.yml is already in use: on 27/12/2026 the search `org:diggsweden filename:publiccode.yml` returned `"total_count": 12`, in 11 repositories.
- It offers its own `open-source-project-template`, whose publiccode.yml carries SPDX headers, `legal.license: CC0-1.0` and `availableLanguages: en, sv`: a model other agencies can copy.
- A verified organisation account (`"is_verified": true`) and honest housekeeping: 45 finished repositories are archived rather than left to look alive.

Federation readiness: 57/100, level "close". Two "must" items are partly met (F5, F6); F7 does not apply to a GitHub organisation.

## Suggested improvements, in order

1. **A licence GitHub can detect (F6).** Today 43 of 95 repositories show `"license": null`, and 25 of the 48 that are neither forks nor archived. `dcat-ap-se-processor`, which has a publiccode.yml, is one of them. If these follow the REUSE layout (texts in `LICENSES/`), the licence is there but the forge does not see it: a copy as `LICENSE` at the root fixes that. *Benefit:* the licence shows on the repository page and in every catalogue that reads the API. *Effort:* minutes per repository.
2. **publiccode.yml in the remaining active repositories (F5).** 11 have it; about 37 active, non-fork repositories do not. *Benefit:* the publisher's own description travels to every catalogue. *Effort:* low, the template exists.
3. **Reach the EU OSS Catalogue.** The organisation is not among its sources (facet of 12/12/2026) and 2 % of the entries appear in a federated catalogue. Listing the repositories that have a publiccode.yml in the national catalogue, or asking to be added as a source, would carry them over. *Effort:* low.
4. **Topics from the publiccode.yml categories (F11).** 16 repositories carry a topic and none maps to the shared vocabulary. The `categories` values can be reused as GitHub topics. *Benefit:* findable by function. *Effort:* minutes.
5. **A description on every repository.** 78 of 95 have one; in the template's publiccode.yml `shortDescription` holds the repository address, perhaps a placeholder. *Effort:* minutes.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026; same count on 27/12/2026) | 95 public repositories |
| Origin (27/12/2026) | 95 assertions, basis `publisher` |
| Repositories publicly reachable | 100 %; 44 archived on 13/12/2026, 45 today |
| Licence detected by the forge | 53 % (50 of 95) on 13/12/2026; 51 today |
| In the EU OSS Catalogue | not a source; 2 % of entries in a federated catalogue |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-se-digg> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can send the list of repositories where the forge reports no licence. We did not open each repository, so item 1 is a question as much as a finding: if the licences are declared in a way we did not read, tell us and we will change our method and correct the record publicly.
