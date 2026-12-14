# publiccode.yml: optional keys for pre-market evaluation (`procurement` section) and wider use of `supports`

> **Status: draft — not filed.** Target: publiccode.yml standard (https://github.com/publiccodeyml/publiccode.yml/issues), for discussion by the publiccode.yml Steering Committee. Prepared 2026-12-14 by Open Source First (agent-drafted, human review pending). See [INDEX.md](INDEX.md).

## Context

Before buying or building software, public bodies in several Member States must compare the existing solutions. Examples are Italy (CAD art. 68 and the AgID guidelines on acquisition and reuse, *valutazione comparativa*), Spain (RD 203/2021, art. 64) and Hungary (Decree 314/2018). Our country analyses list more: https://hermescenter.github.io/opensource1st/en/#matrix

We listed 23 capabilities such a comparison needs and checked whether publiccode.yml 0.8.0, ADMS-AP 2.01 and the EU OSS Catalogue can carry each one: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#premarket

## Evidence

- publiccode.yml fully carries 9 of the 23 capabilities. **Exit/portability**, **TCO elements** and **technology stack/skills** are missing in publiccode.yml, ADMS-AP and the EU catalogue alike.
- `supports` exists since 0.8.0, but only **0.9 %** of the 647 Developers Italia files use it. Only **22.7 %** declare interoperability (mostly in the Italian `it:` section) and **21.0 %** accessibility: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/eu-oss/premarket-coverage.json
- Country sections such as `it:` carry information that other countries also need, for example accessibility conformance and integration with national platforms. Aggregators that read only the core keys drop them, as the EU OSS Catalogue does (see the EU OSS ticket [04](04-keep-publiccode-keys.md)).

## Proposal (for discussion; all keys optional)

1. Promote the use of `supports` for standards, regulations and national platforms. Give guidance on identifiers (URIs, ELI for legislation, EIRA/SEMIC vocabularies).
2. Add an optional `procurement` section (draft in [premarket-schema.json](https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/eu-oss/premarket-schema.json), key `publiccode_extension_proposal`), where every claim carries a verifiable `sourceURL`:
   - `procurement.serviceProviders[]`: name, url, services (installation, customisation, training, hosting, support), countries, since;
   - `procurement.saasOffers[]`: provider, url, hosting country, certifications;
   - `procurement.referenceDeployments[]`: organisation (with `uri`), since, scale, organisational contact page;
   - `procurement.dataPortability`: export/import formats, exit and data-model documentation;
   - `procurement.interfaces[]`: API type, specification URL (OpenAPI, WSDL…), standards;
   - `procurement.security`: disclosure policy, organisational contact, SBOM, advisory feed, last audit;
   - `procurement.accessibility`: standard (EN 301 549), statement URL, level;
   - `procurement.tcoHints`: licence cost, typical hosting profile, training material, migration guides;
   - `procurement.technology`: languages, runtime, container image;
   - plus `metadataReviewed` (date a human last reviewed the file) and a recommendation that public-sector publishers always set `organisation.uri`.
3. Move cross-country declarations now in country sections (accessibility, interoperability) to core or shared optional keys.

Nothing in these keys replaces the administration's own assessment. They only make the evidence findable.

## Acceptance criteria

- [ ] The Steering Committee discusses the proposal and records a decision (accept, change, reject).
- [ ] If accepted, the schema, the parser (`italia/publiccode-parser-go`) and the editor support the new keys.
- [ ] Tracked at https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/#targets: `supports` used by ≥ 5 / 20 / 40 % of Developers Italia files; interoperability declared by ≥ 25 / 40 / 60 %.

## Links

- Improvement plan, change 3.2: https://hermescenter.github.io/eu-reuse-software-catalogue/en/eu-oss/plan/
- Pre-market capabilities: https://github.com/hermescenter/eu-reuse-software-catalogue/blob/main/mapping/eu-oss/PREMARKET-CAPABILITIES.md
