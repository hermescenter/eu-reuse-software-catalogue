# ellak-monades-aristeias on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `gr-ellak-ma` · To: GFOSS – Open Source Excellence Units (organisation) · Issues #27, #12

## What the organisation does well

- One organisation account holds the output of the whole programme: 87 public repositories, every one reachable today, only one archived and only one fork.
- The intent to license openly is explicit. The licence file we opened today (`ElGreco/license.md`) says, in Greek, that the project is released under EUPL v1.1 and CC-BY-SA 4.0.
- Almost every repository has a description (79 of 87).

Federation readiness: level "close", audit score 36/100 on the 7 criteria the organisation controls. Two "must" items are open (F5, F6).

## Suggested improvements, in order

1. **Make the licences machine-readable (F6).** On 27/12/2026 the GitHub API reported a recognised licence for 18 repositories, `NOASSERTION` for 54 and none for 15. The one we opened is a short `license.md` naming the licences without their text. Add a standard `LICENSE` file with the full EUPL text (and, where it applies, a separate file for the CC licence on content). *Benefit:* the licence badge appears on each repository and other administrations can reuse the code without asking. *Effort:* low; one file, the same for most repositories, can be scripted.
2. **Add publiccode.yml to the projects still worth reusing (F5).** Code search for `publiccode.yml` in the organisation returned `total_count: 0` today. Most repositories were last updated in 2015–2018, so start with the handful still maintained and set `developmentStatus` honestly (`stable`, `obsolete`) on the others. *Benefit:* national and EU catalogues can list the projects automatically and show which are alive. *Effort:* low per repository.
3. **Archive what is finished (F2, freshness).** Marking completed programme deliverables as archived on GitHub sets expectations for reusers and keeps the active projects visible. *Effort:* low.
4. **Topics from a shared vocabulary (F11).** No repository carries a topic today. Three or four publiccode.yml categories as GitHub topics (for example `educational-content`, `geographic-information-systems`) would make the collection browsable. *Effort:* low.
5. **A metadata statement (F7).** One line in an organisation profile README saying that names and descriptions may be reused (CC0 or CC BY 4.0). *Effort:* very low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 87 (87 on 27/12/2026) |
| Origin (27/12/2026) | 87 assertions, basis `publisher` |
| Licence recognised by the forge | 21 % (18 of 87); 54 with an unrecognised licence file |
| publiccode.yml | 0 repositories |
| Listed in a catalogue federated with the EU OSS Catalogue | 0 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-gr-ellak-ma> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can prepare the `LICENSE` files and a publiccode.yml template as a patch for you to review, and share our harvester (AGPL-3.0). If we misread the licence situation or the status of the programme, tell us and we will correct our pages publicly.
