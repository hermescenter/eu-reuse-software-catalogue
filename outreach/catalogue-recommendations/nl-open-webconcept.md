# OpenWebconcept on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `nl-open-webconcept` · To: Open Webconcept (municipal community, organisation) · Issues #27, #12

## What the organisation does well

- A verified organisation account where municipalities build together, and it is active: 46 of the 60 repositories we read had been updated in 2026, and the count has grown to 65 since.
- Good licence coverage: 78 % recognised, mostly EUPL-1.2 (31) and GPL-3.0 (15), with no mismatch in the 47 we compared.
- Consistent naming (`plugin-…`, `theme-…`, `package-…`) that tells a reader what each repository is.
- 93 % of the entries are also listed in a catalogue federated with the EU OSS Catalogue, so the work already reaches a wider audience.

Federation readiness: level "close", audit score 50/100 ("fair") on the 7 criteria the organisation controls. Two "must" items are open (F5, F6 partial).

## Suggested improvements, in order

1. **publiccode.yml in each plugin and theme (F5).** Code search for `publiccode.yml` in the organisation returned `total_count: 0` on 27/12/2026. Because the repositories share a structure, one template (`legal.license`, `maintenance`, `dependsOn` WordPress, `usedBy` municipalities) can be rolled out by script. *Benefit:* catalogue entries are generated from your own file instead of being retyped elsewhere, and `usedBy` shows which municipalities run each component. *Effort:* medium once, low afterwards.
2. **Licence on the remaining repositories (F6).** Today the GitHub API reports no licence for 11 repositories, including several updated in 2026, and `NOASSERTION` for 2. Add the same `LICENSE` file used elsewhere in the organisation. *Benefit:* a municipality can adopt any component without a legal question. *Effort:* low.
3. **Descriptions, with one English line (F12).** 20 of 65 repositories have no description and the organisation description is empty. One sentence each; English next to Dutch in publiccode.yml. *Benefit:* components are found through search, also outside the Netherlands. *Effort:* low.
4. **Topics from a shared vocabulary (F11).** 7 repositories carry topics; none maps to publiccode.yml categories. Add two or three (for example `website-builder`, `content-management`). *Effort:* low.
5. **A contact route on the profile (F8).** A profile README with the community website and where to ask questions. *Effort:* very low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 60 (65 on 27/12/2026) |
| Origin (27/12/2026) | 60 assertions, basis `publisher` |
| Licence recognised by the forge | 78 % (47 of 60); 2 with an unrecognised file |
| publiccode.yml | 0 repositories |
| Also listed in a federated catalogue | 93 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-nl-open-webconcept> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can draft the publiccode.yml template and test it against the validator before you roll it out, and share our harvester (AGPL-3.0). If the missing licences are deliberate or we misread the organisation, tell us and we will correct our pages publicly.
