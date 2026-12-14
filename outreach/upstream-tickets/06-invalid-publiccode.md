# Handle invalid publiccode.yml visibly, and tell publishers

> **Status: draft — not filed.** Primary target: EU OSS Catalogue team (tracker: https://code.europa.eu/eu-oss-catalogue/conf/-/issues; fallback: https://interoperable-europe.ec.europa.eu/contact). Secondary: validator maintainers (https://github.com/italia/publiccode-validator-api/issues) for machine-readable error codes. Prepared 2026-12-14 by Open Source First (agent-drafted, human review pending). See [INDEX.md](INDEX.md).

## Context

The catalogue validates each publiccode.yml with a hosted instance of `italia/publiccode-validator-api`. Per the module's README ("For existing solutions (updates)"), an invalid file:

- blocks the creation of a new solution, so the software never appears;
- freezes an existing solution: only timestamps and the hash are updated, while version, status and description stay as they were.

Publishers are not told. The validation issues are stored (`oss_validation_issues`), but there is no public report and no notification. A file broken by a schema change or a typo therefore stays broken without anyone knowing.

## Evidence

- **272 EU OSS entries (21.2 %)** do not show "publiccode.yml is valid", so their data are frozen. By provider: Open Code 218, Developers Italia 32, Offentligkod.se 10, Awesome CodeGouvFr 6, others 6. List: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#flag=frozen
- **143** records in a provider's reach have a publiccode.yml but are not in the catalogue (invalid file or sync failure). 40 of them are active software in curated catalogues, for example *Gateway Federa SPID*, *Istanze Digitali*, *INGV HYP2000-WS*, *IRIS* (Comune di Venezia) and *MijnZaakNotificaties*: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#reason=invalid&status=missing
- Note: for Developer Overheid (NL) we could not read the provider list (API key required), so for 117 Dutch register records "invalid" may also mean "not passed by the provider".

## Proposal

1. Show the validation status and the validator messages on each solution page. Keep showing frozen entries, but flag them as "data frozen since <date>".
2. Publish a validation report per provider (a JSON/CSV list of rejected and frozen repositories with the messages), so national catalogues can follow up with their publishers.
3. Notify publishers. The simplest way is through the providers. Where the publiccode.yml has a functional `maintenance` contact, a dated issue can be opened on the repository (with an opt-out), without publishing personal data.
4. When the validator rejects a file only because of a newer schema version or a deprecated key, accept it with warnings instead of freezing it.

## Acceptance criteria

- [ ] Each frozen or rejected repository is listed publicly with the validator messages.
- [ ] Providers receive or can download the report.
- [ ] On our next measurement, frozen entries are ≤ 15 % (phase 1) and the records in reach with a publiccode.yml that are still missing are ≤ 100 (tracked at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#targets).

## Links

- Improvement plan, changes 1.5 and 1.8: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/plan/
- Gaps report: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/eu-oss/GAPS.md
