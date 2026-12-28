# vrk-kpa on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `fi-dvv` · To: Digital and Population Data Services Agency, DVV (organisation) · Issues #27, #12

## What the organisation does well

- Everything is public and reachable: on 27/12/2026 `api.github.com/orgs/vrk-kpa` answered `"public_repos": 117`, the same 117 we read on 13/12/2026, with no dead or private link.
- Clear licences where one is detected: 57 MIT, 20 AGPL-3.0, 2 EUPL; 89 of 117 repositories (76 %) in all.
- Work continues in the open: 26 repositories received a push in 2026, and only 9 are archived.

Federation readiness: 43/100, level "close". Two "must" items are open (F5, F6); F7 does not apply to a GitHub organisation.

## Suggested improvements, in order

1. **publiccode.yml in the repositories meant for reuse (F5).** The search `org:vrk-kpa filename:publiccode.yml` returned `"total_count": 0` today, as on 13/12/2026. A short file at the root (name, `url`, `legal.license`, `categories`, Finnish and English description) for the main products is enough. *Benefit:* other administrations find the software through any catalogue that reads the standard. *Effort:* about an hour per repository.
2. **A licence file GitHub recognises (F6).** 21 repositories show `"license": null` and 7 show `NOASSERTION`. Among the 56 that are neither forks nor archived, only 4 have none, so this is nearly done: a standard `LICENSE` text at the root closes it. *Benefit:* a reuser knows at once whether the code may be taken. *Effort:* low.
3. **Show which repositories are your own products (F14).** 53 of the 117 are forks of other projects. An organisation profile README (`.github/profile/README.md`) listing the products DVV maintains, and archiving forks that are no longer used, would separate the two. *Benefit:* visitors and catalogues stop presenting someone else's software as yours. *Effort:* low.
4. **Topics and an English line (F11/F12).** 6 repositories carry a topic and 91 a description. Suggest publiccode.yml category names as topics. *Benefit:* findable by function, also by non-Finnish readers. *Effort:* minutes per repository.
5. **Reach the EU OSS Catalogue.** The organisation is not among its sources (facet of 12/12/2026) and none of the entries appears in a federated catalogue. Once item 1 is in place, a request to be added as a source is a small step. *Effort:* low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026; same count on 27/12/2026) | 117 public repositories |
| Origin (27/12/2026) | 117 assertions, basis `publisher` |
| Repositories publicly reachable | 100 %; 9 archived; 53 forks |
| Licence detected by the forge | 76 % (89 of 117) |
| In the EU OSS Catalogue | 0 (not a source) |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-fi-dvv> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can send the list of repositories without a recognised licence and draft a publiccode.yml for one product. We recorded every repository as published by DVV, forks included: if that misreads how the organisation is used, tell us and we will correct it publicly.
