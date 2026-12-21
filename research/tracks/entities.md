# Track E — Public bodies, cities, regions, in-house IT companies, aggregations

Scope per country: national level; every region / Land / autonomous community / county; the 10 largest cities (official statistics, cite source and year); **all** publicly owned IT providers ("in-house": società in house, kommunale IT-Dienstleister/AöR/Zweckverband, medio propio, syndicat mixte/GIP/SPL, gemeenschappelijke regeling, kommunalt bolag, spółka komunalna…); aggregations of public bodies (consortia, unions of municipalities, shared-service centres, central purchasing bodies).

Record (schema: `mapping/METHODOLOGY.md` §5 plus): `legal_form, owners[], term_local, repo_count{forge:n}, oss_status (publishes|policy-only|none-found|unknown), oss_policy_url, initiatives[], offers[]` (track T), `evidence[{url,type,date,confidence}]`, `llm_runs[]`.

Rules
- Ownership and legal form from the body's own site, company register, or official act. Mark `confidence`.
- A forge account counts only if the official site links to it, or the account links to the official domain; otherwise `confidence: low`.
- `none-found` lists the queries/tools tried (it is a research gap, not proof of absence).
- Privately owned providers are **not** entities: they belong to track V.
- Output: `mapping/data/entities-<CC>-<yyyymmdd>.jsonl`. Reuse existing `id`s when you update a record.

## Cost-sharing bodies and public in-house IT companies (#30)

Type `cost_sharing_body`: a body that several public administrations own, fund or govern to share the cost of IT development, maintenance or infrastructure. Subtypes: `consortium`, `inter-municipal-association`, `in-house-shared-service-company`, `co-development-community`, `joint-procurement-body`. Single-owner in-house IT companies (`in_house_it_company`) and public IT agencies (`public_it_agency`) are recorded alongside them.

Fields: legal form, members (count, plus names when they are bodies), scope (development, maintenance, hosting/infrastructure, network, procurement, …), country and region, website and forges, evidence quote, URL and date.

Pipeline and schema: `mapping/cost-sharing/README.md`. Output: `mapping/data/cost-sharing-bodies.jsonl`. Gaps: `mapping/cost-sharing/GAPS.md`. Italy is enumerated from the MEF census of public holdings. Other countries need an equivalent register (company registers filtered by public ownership and NACE 62/63) where one is open: record which one you used.
