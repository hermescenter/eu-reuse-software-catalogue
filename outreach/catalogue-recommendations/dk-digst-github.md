# digst on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `dk-digst-github` · To: Danish Agency for Digital Government (organisation) · Issues #27, #12

## What the organisation does well

- National building blocks are published in the open under one organisation account: the OIOSAML and OIOIDWS reference implementations, NemLog-in clients, DCAT-AP-DK and the modelling rules.
- All 46 repositories we checked are publicly reachable and none is archived or gone.
- It is maintained: on 27/12/2026 the GitHub API showed 12 repositories pushed in 2026, the latest on 25/12/2026.
- Where a licence is stated it is a standard one (Apache-2.0, MPL-2.0, MIT).

Federation readiness: 36/100, level "close". Open "must" items: F5, F6.

## Suggested improvements, in order

1. **A licence file in every repository (F6).** On 27/12/2026 the API reported an SPDX licence for 5 of 46 repositories, `NOASSERTION` for 3 and none for 38. Two cases: (a) repositories with no licence file, e.g. `DCAT-AP-DK`, whose root holds only `.github`, `README.md` and `releases`: add `LICENSE` (code) or a CC licence (specifications); (b) `OIOSAML.Java`, `OIOSAML.Net` and `EIDSAML.java`, whose `LICENSE.txt` is "MOZILLA PUBLIC LICENSE Version 1.1", a text the forge does not classify: add `SPDX-License-Identifier: MPL-1.1` to the README, or consider MPL-2.0 as in the newer repositories. *Benefit:* without a licence, other administrations and suppliers cannot legally reuse the code. *Effort:* low; the decision is the main work.
2. **publiccode.yml in the reusable repositories (F5).** Code search on 27/12/2026 found none. Start with the OIOSAML and OIOIDWS libraries: name, `url`, `legal.license`, `developmentStatus`, maintenance type. *Benefit:* the components can be listed by the EU OSS Catalogue and by other catalogues; none is today. *Effort:* low per repository.
3. **A description on every repository, one line in English (F12).** 24 of 46 repositories have an empty description. *Benefit:* integrators find the right SDK from the organisation page or a search. *Effort:* very low.
4. **Categories (F11).** One repository has topics; 0 % map to the shared taxonomy. Add `categories` in publiccode.yml. *Effort:* very low once item 2 is done.
5. **A contact pointer in the organisation profile (F8).** Our request to the agency homepage got no answer, so we could not confirm a contact page; a link in the GitHub profile would settle it. *Effort:* very low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 46 repositories |
| Origin (27/12/2026) | 46 records, basis `publisher` |
| Repository reachable | 100 % |
| Licence detected by the forge | 11 % (5 of 46); 3 files not recognised |
| publiccode.yml | 0 found |
| In a catalogue federated with the EU OSS Catalogue | 0 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-dk-digst-github> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can send the per-repository list, or draft publiccode.yml files for you to correct. If licences are stated somewhere we did not look (a README, the agency website), tell us and we will correct our record publicly.
