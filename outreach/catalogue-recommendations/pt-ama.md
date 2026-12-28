# amagovpt on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `pt-ama` · To: ARTE, Agência para a Reforma Tecnológica do Estado (organisation) · Issues #27, #12

## What the organisation does well

- It is already a source of the EU OSS Catalogue ("PT - ARTE", 1 solution on 12/12/2026).
- publiccode.yml has started: on 27/12/2026 the search `org:amagovpt filename:publiccode.yml` returned `"total_count": 2` (`AccessMonitor`, `udata-pt`); the AccessMonitor file declares `publiccodeYmlVersion: 0.4.0` and `license: MIT`.
- Active and fully reachable: all 94 repositories answer, none is archived, and 55 received a push in 2026.
- Where a licence is detected it is a standard one: 20 MIT, 10 EUPL-1.2.

Federation readiness: 57/100, level "close". Two "must" items are open (F5, F6); F7 does not apply to a GitHub organisation.

## Suggested improvements, in order

1. **A licence file in every repository (F6).** Today 58 of 94 repositories show `"license": null`, among them the most starred ones, which by their names hold documentation (`doc-AUTENTICACAO`, `docs.autenticacao.gov`, `doc-CMD-assinatura`). A standard `LICENSE` at the root: EUPL-1.2 or MIT for code, CC BY 4.0 for documentation. *Benefit:* integrators of the authentication and signature services know whether they may copy the examples. *Effort:* minutes per repository, after one decision on the default licences.
2. **publiccode.yml beyond the first two (F5).** Extend the AccessMonitor file to the other products meant for reuse. The EU OSS Catalogue shows one solution from this source while we read 94 repositories: each new file can become a listing. *Benefit:* Portuguese public software becomes visible across the EU with your own description. *Effort:* about an hour per repository; the model exists.
3. **A description on every repository (F12).** 45 of 94 have one. One line in Portuguese and English, on GitHub and in `description.pt` / `description.en` of publiccode.yml. *Benefit:* a visitor understands what each repository is without opening it. *Effort:* minutes.
4. **Topics from the publiccode.yml categories (F11).** 12 repositories carry a topic; 11 % of entries map to the shared vocabulary. *Benefit:* findable by function. *Effort:* minutes.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026; same count on 27/12/2026) | 94 public repositories |
| Origin (27/12/2026) | 94 assertions, basis `publisher` |
| Repositories publicly reachable | 100 %; 0 archived; 6 forks |
| Licence detected by the forge | 37 % (35 of 94) |
| publiccode.yml | 2 repositories (2 %, lower bound) |
| In the EU OSS Catalogue | 1 solution (source "PT - ARTE") |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-pt-ama> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can send the list of repositories without a detected licence, draft publiccode.yml files for two or three products for your review, and share our harvester (AGPL-3.0). We use the organisation's current name with the historical account name `amagovpt`; if the name, the licences or the scope of the account are different from what we read, tell us and we will correct it publicly.
