# Keep `isBasedOn`, `dependsOn`, `organisation.uri` and `supports` from publiccode.yml

> **Status: draft — not filed.** Target: EU OSS Catalogue team (tracker: https://code.europa.eu/eu-oss-catalogue/conf/-/issues; fallback: https://interoperable-europe.ec.europa.eu/contact). Prepared 2026-12-14 by Open Source First (agent-drafted, human review pending). See [INDEX.md](INDEX.md).

## Context

The catalogue reads the whole publiccode.yml of each repository and maps some keys to Drupal fields. It maps them through the `third_party_settings.eu_oss_catalogue.publiccode_yml.resolvers` of each field. Several keys that public buyers and other catalogues need are read but not mapped, so they are lost:

- `organisation.uri` (publiccode.yml 0.4+): the identifier of the publishing administration, for example the Italian IPA code;
- `isBasedOn`: the upstream a solution is a variant or fork of;
- `dependsOn` (open / proprietary / hardware): mandatory dependencies, a key input for a pre-market evaluation and for exit costs;
- `supports` (0.8): standards, regulations and national platforms the software supports.

The raw file is stored in `oss_publiccode_yml_content` but is neither shown nor exported.

## Evidence

Measured on the 610 Developers Italia records that are also in the EU catalogue (stage `eu-oss-coverage`, 2026-12-14): https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#fields

| Key | Records whose source has it | Missing in EU OSS |
|---|---:|---:|
| organisation identifier (`organisation.uri` / IPA code) | 615 | 615 (100 %) |
| `dependsOn` | 267 | 267 (100 %) |
| `isBasedOn` | 38 | 38 (100 %) |

Of 23 capabilities needed for a pre-market comparative evaluation, the EU OSS fields fully show 7: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#premarket

## Proposal

1. Add fields `oss_organisation_uri`, `oss_is_based_on` (link, multi), `oss_depends_on` (structured: name, type open/proprietary/hardware, version range, optional), and `oss_supports` (multi), each with a resolver on the matching publiccode.yml path, following the pattern of the existing fields.
2. Show them on the solution page. Link `isBasedOn` to the upstream solution when it is in the catalogue.
3. Include them in the export ([01](01-api-bulk-export.md)). Expose the raw publiccode.yml in the export without the personal contact data.

## Acceptance criteria

- [ ] The four keys are stored and shown when present in the source file.
- [ ] On our next measurement, the loss for these keys is 0 % (tracked at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#targets, metrics "Loss of the organisation identifier" and "Loss of isBasedOn and dependsOn").

## Links

- Improvement plan, change 1.4: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/plan/
- Field configuration and resolver proposal: https://github.com/hermescenter/eu-reuse-software-catalogue/tree/main/proposals/eu-oss-api
- Pre-market capability schema: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/eu-oss/PREMARKET-CAPABILITIES.md
