# Software identity across catalogues (data model)

The same open-source software can appear in several catalogues (e.g. a municipal tool listed in Developers Italia, the EU OSS Catalogue, code.europa.eu and a regional catalogue), with different names, descriptions, versions, licences, maintainers or categories. It can also exist as forks, variants, distributions or local deployments. The database therefore separates **what the software is** from **how each catalogue lists it**, and types the relation and the differences.

## Entities

1. **`software`** — one canonical work (the "upstream" project).
   `sw_id, canonical_name, upstream_repo, homepage, licence_spdx[], primary_listing_id, taxonomy_categories[] (track T), substitutes[] (proprietary products, with source), maintainers[] (organisation ids), status (active|maintained-by-community|unmaintained|archived), first_seen, last_checked`.
2. **`listing`** — one entry in one catalogue, stored as the catalogue publishes it (never overwritten by the canonical view).
   `listing_id, catalogue_id, catalogue_entry_id/url, name_as_listed, description_as_listed{lang:text}, repo_url, version_as_listed, licence_as_listed, publisher/maintainer_as_listed (organisation), categories_as_listed[] (catalogue vocabulary), metadata_format (publiccode.yml|ADMS-AP|DOAP|own), metadata_file_url, retrieved, raw_hash`.
3. **`sw_relation`** — typed link between two software records or a listing and a software record.
   `from, to, type, evidence_url, method (repo-url|publiccode isBasedOn|catalogue cross-link|name+licence match|manual), confidence`.

## Relation types (`sw_relation.type`)

| Type | Meaning |
|---|---|
| `same` | listing describes exactly this software (same upstream repo) |
| `mirror` | a copy of the same repo on another forge (e.g. GitHub → openCoDE / code.europa.eu), no own development |
| `fork` | independent development branched from the upstream |
| `variant` | adaptation for a country, region or domain (localisation, legal adaptations), still tracking upstream |
| `distribution` | packaged bundle that includes the software (e.g. openDesk includes Nextcloud, Collabora, Element…) |
| `component-of` / `depends-on` | technical composition (publiccode.yml `dependsOn`) |
| `deployment` | an instance operated as a service by a body (e.g. La Suite instance, govdigital SaaS); points to an entity record |
| `successor-of` | renamed or superseded project |
| `same-name-different-software` | homonyms: explicit negative link to stop false merges |

One listing per catalogue is flagged `primary` when the software declares where it lives (publiccode.yml `url`, upstream forge) or, failing that, the catalogue of the maintaining body.

## Typed differences between listings of the same software (`listing_diff`)

For every pair of listings linked by `same`/`mirror`/`variant`, compute and store differences per field:
`name, description, version (ahead/behind/equal), licence (equal|different|missing), maintainer (equal|different|missing), maintenance_type, categories (after crosswalk to the unified taxonomy: equal|subset|different), status (active vs archived), repo_url, languages/localisations, platforms, last_update (staleness in days), metadata_format`.
Each difference is typed: `stale` (one listing is outdated), `conflict` (contradictory facts, e.g. two licences), `enrichment` (one listing has data the other lacks), `scope` (variant-specific), `error` (verifiably wrong, with evidence). Conflicts and errors become review tasks and can be reported to the catalogue owners.

## Matching rules (in order)

1. Normalised repo URL (host + path, lower-case, without `.git`; follow redirects and declared mirrors).
2. publiccode.yml `url`, `isBasedOn`, `dependsOn`; catalogue cross-links (e.g. SILL ↔ Comptoir du Libre ids, EU OSS Catalogue federation ids).
3. Package identifiers (Wikidata QID, SPDX/purl, Debian/Docker names).
4. Name + licence + maintainer similarity → **candidate only**, confirmed by a reviewer; homonyms recorded as `same-name-different-software`.
Never merge on name alone.

## Files

`mapping/software/software.jsonl`, `listings.jsonl` (one file per catalogue harvest: `listings-<catalogue>-<date>.jsonl`), `relations.jsonl`, `diffs.jsonl`. Raw catalogue exports stay in `mapping/taxonomy/sources/` or `mapping/data/<catalogue>/`.
