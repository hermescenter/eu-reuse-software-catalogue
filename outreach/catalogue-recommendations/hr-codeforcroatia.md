# codeforcroatia on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `hr-codeforcroatia` · To: Code for Croatia (civic tech association, organisation) · Issues #27, #12

## What the organisation does well

- A verified organisation account with a public website and a public contact address, so reusers know who stands behind the code.
- All 87 public repositories are reachable; almost all have a description (84 of 87).
- Where a licence is declared it is a standard one that GitHub recognises (MIT, GPL-3.0, Unlicense, CC0-1.0), with no mismatch in the 34 we compared.

Federation readiness: level "close", audit score 36/100 on the 7 criteria the organisation controls. Two "must" items are open (F5, F6).

## Suggested improvements, in order

1. **Show which projects are your own (F14).** On 27/12/2026 the GitHub API marked 56 of the 87 repositories as forks and 31 as original. A profile README (`.github/profile/README.md`) listing the original projects and the localised forks you run in production, plus pinned repositories, would make this visible. *Benefit:* visitors find the Croatian work first; catalogues stop presenting upstream projects as yours. *Effort:* low. This is also a correction for us: our origin record lists all 87 with basis `publisher`, and we will separate the forks.
2. **A licence on the original repositories (F6).** Of the 31 original repositories, 12 have no licence and 4 have a licence file GitHub does not recognise. Add a standard `LICENSE` file. *Benefit:* municipalities and other groups can reuse the code safely. *Effort:* low.
3. **publiccode.yml on the projects offered for reuse (F5).** Code search for `publiccode.yml` returned `total_count: 0` today. Start with the three or four tools that a public body could deploy; include `description` in Croatian and English (F12) and `developmentStatus`. *Benefit:* automatic listing in public-sector catalogues. *Effort:* low per repository.
4. **Topics from a shared vocabulary (F11).** 13 repositories carry topics; none maps to publiccode.yml categories. Adding two or three shared terms per original repository is enough. *Effort:* low.
5. **Archive what is no longer maintained.** One repository is archived, while many were last updated before 2020. *Benefit:* clearer expectations. *Effort:* low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 87 (87 on 27/12/2026; 56 forks, 31 original) |
| Origin (27/12/2026) | 87 assertions, basis `publisher` (to be refined for forks) |
| Licence recognised by the forge | 39 % (34 of 87); 9 with an unrecognised file |
| publiccode.yml | 0 repositories |
| Listed in a catalogue federated with the EU OSS Catalogue | 0 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-hr-codeforcroatia> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can draft the profile README list and a publiccode.yml template for you to review, and share our harvester (AGPL-3.0). You know which forks are live services and which were experiments; if we have misjudged any of this, tell us and we will correct our pages publicly.
