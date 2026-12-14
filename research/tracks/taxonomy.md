# Track T — Taxonomy and "who offers what"

Unified 2-level taxonomy (domain → category) derived from publiccode.yml, ADMS-AP/EU OSS Catalogue, EIRA, GovStack, SILL, Developers Italia, openCoDE/Deutschland-Stack, GEMMA, OS2, offentligkod and others; see `mapping/taxonomy/TAXONOMY.md` and `taxonomy.json`.

For every category: definition, typical open-source products (with catalogue source), proprietary products it substitutes (source: e.g. SILL "similar software"), crosswalk to each source vocabulary.

`offers[]` on entities and associations: `{category, role: maintains|develops|deploys-hosts|operates-as-service|distributes|promotes|procures-framework, product, evidence_url}`. Fill it only from verifiable sources (catalogue publisher/maintainer fields, official service pages, framework-agreement notices).
