# nl-design-system on GitHub: recommendation

**DRAFT – not sent – 27/12/2026** · Source `nl-design-system` · To: NL Design System (organisation) · Issues #27, #12

## What the organisation does well

- A consistent licence policy: on 27/12/2026 the GitHub API reported `EUPL-1.2` for 32 of 50 public repositories and `CC0-1.0` for 2.
- Good housekeeping: 19 finished repositories are marked archived, so reusers can tell live work from history; 28 repositories were pushed in 2026.
- 35 of 50 repositories carry GitHub topics.
- 60 % of the entries are also listed in a catalogue federated with the EU OSS Catalogue.
- `mijn-services/publiccode.yml` is a careful file, with categories and explanatory comments.

Federation readiness: 64/100, level "close". Open "must" items: F5, F6 (both partial).

## Suggested improvements, in order

1. **publiccode.yml in each active, reusable repository (F5).** Code search on 27/12/2026 found exactly one file in the organisation (`mijn-services/publiccode.yml`). Copy it as a template to the active repositories; archived ones can be left as they are. *Benefit:* the components are harvested with the description, status and licence the community itself wrote, instead of what a catalogue infers. *Effort:* low per repository.
2. **A recognised licence file where it is missing (F6).** The API reports `NOASSERTION` for 4 repositories (`denhaag`, `open-forms-sdk`, and the forks `uswds` and `digitalgov.gov`) and no licence for 12 (several are organisational, such as `.github`, `beheer`, `onboarding`). `denhaag` has a `LICENSE.md` the forge cannot classify: the unchanged EUPL-1.2 text in `LICENSE` fixes it. For non-software repositories, one line in the README saying so is enough. *Benefit:* municipalities can check reuse conditions at a glance. *Effort:* very low.
3. **Categories from the publiccode.yml list (F11).** 70 % of entries have topics, but only 2 % map to the shared taxonomy. Use `categories` as in mijn-services. *Benefit:* the design system appears under the same headings as comparable software in other countries. *Effort:* very low once item 1 is done.
4. **One English line per repository (F12).** 8 repositories have no description; an English `shortDescription` next to the Dutch one in publiccode.yml. *Benefit:* reusers outside the Netherlands understand what each package is. *Effort:* low.

## What we measured

| | |
|---|---|
| Entries read (13/12/2026) | 50 repositories |
| Origin (27/12/2026) | 50 records, basis `publisher` |
| Repository reachable | 100 %; 19 archived |
| Licence detected by the forge | 68 % (34 of 50); 4 files not recognised |
| publiccode.yml | at least 1 repository (lower bound) |
| Also in a federated catalogue | 60 % |

Evidence: <https://eureuse.eu/en/catalogue-health/#c-nl-design-system> · profile and levels: <https://eureuse.eu/en/federation/> · data: <https://eureuse.eu/api/catalogue-audit.json>, <https://eureuse.eu/api/origin-summary.json>

## Offer

We can pre-fill publiccode.yml drafts from the data we already hold, for you to correct, or send the list of repositories per licence status. If we misread a repository, or counted as software something that is not, tell us and we will correct it publicly.
