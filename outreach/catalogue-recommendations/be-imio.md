# IMIO on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `be-imio` · To: iMio, intercommunale for Walloon local authorities (organisation) · Issues #27, #12

## What the organisation does well

- A public body that develops in the open at scale: the GitHub API listed 397 public repositories on 27/12/2026, all owned by the organisation account, and all 394 we checked earlier are publicly reachable.
- Consistent tagging: 356 of 397 repositories carry GitHub topics.
- Clear lifecycle: 143 repositories are marked archived, so reusers are not misled by retired code.
- A first publiccode.yml is already there (code search on 27/12/2026: 1 file).

Federation readiness: audit score 50/100, level "close", two "must" items open (F6 missing, F5 partial).

## Suggested improvements, in order

1. **A recognised licence file in each repository (F6).** Today the API returns `"license": null` for 221 repositories (123 of the 254 not archived) and `NOASSERTION` for 33. Where the licence is known (GPL-2.0 is the most common here), add a `LICENSE` file with the unmodified text at the repository root; a licence stated only in package metadata or a README is not read by the forge. *Benefit:* a municipality or supplier outside the intercommunale can see at once that reuse is allowed. *Effort:* low, scriptable.
2. **publiccode.yml on the products offered to municipalities (F5).** Not on all 397 repositories: only the applications an administration would adopt. *Benefit:* the products become readable by catalogues that feed the EU OSS Catalogue; none of the entries is listed in one today. *Effort:* medium.
3. **Shared categories (F11).** The topics are rich but only 1 % map to the publiccode.yml category list. Add `categories` in publiccode.yml, or a few of those terms as topics on the main products. *Benefit:* the software appears when users browse by function. *Effort:* low.
4. **A description on every active repository, with one English line (F12).** 229 of 397 repositories have a description. *Benefit:* easier to find from outside Wallonia. *Effort:* low.

## What we measured

| | |
|---|---|
| Repositories read (13/12/2026) | 394 (397 on 27/12/2026) |
| Origin (27/12/2026) | 394 observations, basis `publisher` |
| Reachable / archived | 100 % / 143 |
| Licence detected by the forge | 36 % (140 of 394); 33 unrecognised |
| publiccode.yml | 1 repository (code search, lower bound) |
| Also in a federated catalogue | 0 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-be-imio> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can send the list of repositories without a detected licence and draft a publiccode.yml template for you to review. Our harvester is open (AGPL-3.0). We score only what the organisation controls, not the GitHub platform. If a licence is declared somewhere we did not look, or we misread anything else, tell us and we will correct it publicly.
