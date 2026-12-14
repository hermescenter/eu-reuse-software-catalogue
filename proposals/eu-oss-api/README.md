# EU OSS Catalogue: export API, change feed and source identifiers (patch proposal)

> **PROPOSAL — not submitted, not tested against a running Joinup instance.**
> Issue [#16](https://github.com/hermescenter/eu-reuse-software-catalogue/issues/16). Drafted 2026-12-14 by an AI agent (Claude Opus 5.5, Claude Code); pending human review. Nothing here exists on the Interoperable Europe Portal. Upstream code was read at commit `592e197317c563a2afa0348878fecda3de6e94b9` (2026-12-11) of `ec-europa/digit-joinup-reference` on 2026-12-14. The code was not run; see [Checks done](#9-checks-done-and-limits).

## 1. Problem

The EU OSS Catalogue **consumes** public APIs from its providers but **offers none**: no export, API, change feed, SPARQL or DCAT/ADMS-AP for its solutions ([`mapping/eu-oss/HOW-IT-WORKS.md`](../../mapping/eu-oss/HOW-IT-WORKS.md) §5). Measured on our harvest of 2026-12-13/14 ([`GAPS.md`](../../mapping/eu-oss/GAPS.md)):

- **1,286** solutions, readable only as HTML, 20 per listing page, behind a WAF that throttled us to about 1 page per minute. A full harvest (65 listing pages + 1,286 solution pages) therefore takes roughly 22 hours (our arithmetic). With the API below, `per_page=500` needs 3 requests, and the daily update needs 1.
- Keys that the source has and the catalogue drops (GAPS.md, *Metadata loss*): **organisation identifier** (`organisation.uri` / IPA code) lost for 615 of 615 records, **dependsOn** for 267 of 267, **isBasedOn** for 38 of 38. `supports` is not mapped either.
- **No source entry identifier** is kept. Solutions are keyed only on `oss_git_url`, so no one can link an EU OSS solution back to its Developers Italia entry, for example, except by matching URLs.
- **272 solutions (21.2 %)** do not show "publiccode.yml is valid". These are frozen, and nothing tells a re-user when they changed last.
- Our catalogue audit scores the catalogue **41/100**, mainly because it offers no API (HOW-IT-WORKS §5).

The asks in [`docs/EU-INDEX-PROPOSAL.md`](../../docs/EU-INDEX-PROPOSAL.md) §9 ("Publish an export", "Keep identifiers") and §4–5 (change feeds, stable identifiers) become concrete code here.

## 2. Design

Two independent parts.

**A. New submodule `eu_oss_export`** (`eu_oss_export/`), installed at `web/modules/custom/eu_oss_catalogue/modules/eu_oss_export`, next to the existing `eu_oss_vitality_index` submodule. It changes nothing in the core module: it only reads `oss_solution` nodes and listens to node insert, update and delete.

| Endpoint | What |
|---|---|
| `GET /api/eu-oss/v1/solutions` | Paged list. `page` (0-based, Drupal convention) or `cursor` (keyset `changed:id`), `per_page` ≤ 500, `updated_since` (ISO 8601), `source` (provider plugin ID), `include_archived=0|1`, `format=json|csv|jsonld`. JSON has `meta` (total, page, per_page, next_cursor), `links` (self, first, prev, next, last, next_cursor) and `data`. CSV carries the same links in `Link` headers and the total in `X-Total-Count`. Sorted by `changed`, then `nid`, ascending. |
| `GET /api/eu-oss/v1/solutions/{nid}` | One record, adding long descriptions, features, contractors (without e-mail addresses) and validation issues. `include=publiccode` adds the stored publiccode.yml, sanitised. `format=json|jsonld`. Returns **410** with a stub for an archived solution the viewer may not see, **410** with a tombstone for a deleted one, and **404** otherwise. |
| `GET /api/eu-oss/v1/changes?since=` | Change feed: `created`, `updated`, `archived`, `unarchived`, `published`, `unpublished`, `deleted`. `cursor` is the event ID and `limit` ≤ 1000. `meta.complete=false` when `since` is earlier than the module's installation. |

Description: [`openapi.yaml`](openapi.yaml) (OpenAPI 3.1).

**Record fields** come from the real field names of `config/install` (§6). Mapping:

| Export key | Upstream field / source |
|---|---|
| `id`, `uuid`, `name`, `langcode`, `created`, `changed` | node `nid`, `uuid`, `title`, `langcode`, `created`, `changed` (ISO 8601 UTC) |
| `url` / `canonical` / `api_url` | pathauto alias `/eu-oss-catalogue/solutions/[node:title]`, unaliased `/node/{nid}` (stable when the title changes), API URL |
| `repository.url`, `.hosting_platform`, `.default_branch`, `.platform_reference` | `oss_git_url`, `oss_hosting_platform` (plugin ID), `oss_default_branch`, `oss_platform_reference` |
| `sources[]` | `oss_source` plugin IDs + provider definition (`label`, `type`, `country`, `weblinks`) + source page route `joinup_oss_catalogue.catalogue_source` + `entry_id`/`entry_url` from the proposed `oss_source_ref` (part B) |
| `descriptions{lang}` | `oss_short_description` (+ `oss_long_description`, `oss_features` on the single record) for each published translation. `origin` is `publiccode.yml` when the language exists in the file's `description`, `portal` otherwise |
| `categories`, `license`, `software_type`, `platforms`, `scope`, `used_by` | term names of `oss_categories`, `oss_license`, `oss_software_type`, `oss_platforms`, `oss_scope`, `oss_used_by` |
| `development_status`, `maintenance_type`, `main_copyright_owner`, `available_languages` | `oss_development_status`, `oss_maintenance_type`, `oss_owner`, `oss_available_languages` |
| `software_version`, `release_date`, `forge.*` | `oss_software_version`, `oss_release_date`, `oss_git_stars`, `oss_git_forks`, `oss_git_open_issues`, `oss_git_open_pull_requests` |
| `publiccode.version`, `.validation_status`, `.validation_issues` | `oss_publiccode_yml_version`, `oss_validation_status`, `oss_validation_issues` (field access respected) |
| `relations.organisation`, `.is_based_on`, `.depends_on`, `.supports` | parsed from the stored `oss_publiccode_yml_content`. Works **without** part B |
| `vitality.index`, `.range` | `oss_vitality_index`, `oss_vitality_index_range` (submodule `eu_oss_vitality_index`; site config) |
| `archived` | `oss_archived` |

Never exported: `oss_maintenance_contacts` (persons), contractor e-mail addresses, `oss_source_hash`, and the raw publiccode.yml text.

**Access.** The entity query uses `accessCheck(TRUE)`, `status=1` and `default_langcode=1`, plus `oss_archived=0` unless `include_archived=1`. Upstream `hook_node_access()` forbids archived solutions to anyone without `administer eu oss catalogue`, and entity queries do not apply that hook. Each record is therefore checked again with `$node->access('view')`. With `include_archived=1`, an archived solution the viewer cannot see becomes a stub (id, uuid, repository URL, archived, changed); the setting `archived_stubs` controls this. The `access eu oss export` permission is granted to anonymous and authenticated users in `hook_install()`. On Joinup it **must also be added to `config/sync/user.role.anonymous.yml` and `user.role.authenticated.yml`**, or the next config import revokes it.

**Change feed and tombstones.** Node revisions cannot tell a harvester about deletions, because deleting a node deletes its revisions. The submodule therefore keeps a small table, `eu_oss_export_change` (id, nid, uuid, event, repository, revision_id, reason, created), filled from `hook_node_insert/update/delete`. `reason` is the revision log message written by the import, e.g. "Archive, because removed … from "X" source/catalogue". One upstream quirk: when the "richest" description language changes, the parser **deletes and re-creates the node with the same nid and uuid** (`PublicCodeYml::getProcessedSolution()`, §6). The change log folds that delete + create pair, which happens in one request, into a single `updated` event. Limits: events before installation are not logged, so use `/solutions?updated_since=` for that period. `changed` also moves on technical saves (an invalid publiccode.yml only updates the validation fields and the hash; provider removal). The table grows by about one row per solution save and is not purged (see open questions).

**Privacy.** Under publiccode.yml v0.8.0 (section *Contact*, local copy `mapping/taxonomy/sources/publiccode-v0.8.0-schema.core.rst`), `maintenance.contacts` must be physical persons with a direct e-mail address and phone number, and `maintenance.contractors[].email` must be a direct contact address. `PubliccodeSanitizer` removes both before any output. The raw text is never returned, because the stored copy is the only place these values sit together with everything else. The parsed document keeps dates as `YYYY-MM-DD`; Symfony YAML is called with `PARSE_DATETIME`, because the upstream resolver's comment warns that dates would otherwise become timestamps. The file in the repository stays the authoritative copy. Whether bulk re-publication of contractor names and of `legal.mainCopyrightOwner` needs a separate assessment is an open question; the standard allows a contractor to be "a physical person".

**JSON-LD (ADMS-AP style).** `AdmsApJsonLd` maps the same records as follows: `adms:Asset` (`@id` and `dct:identifier` = unaliased node URL); `dct:title`/`dct:description` with language tags; `dct:issued`/`dct:modified`; `dcat:landingPage`; `foaf:homepage`; `dcat:keyword`; `dct:publisher` (organisation.uri); `prov:wasDerivedFrom` (isBasedOn); `dct:requires` (dependsOn); `dct:conformsTo` (supports, URIs only); `dct:source` (source entry URLs, otherwise provider weblinks); `adms:status` (developmentStatus); `dcat:distribution` → `dcat:Distribution`/`adms:AssetDistribution` with `dcat:accessURL` = repository and `dct:license` = SPDX IRI. **Every choice is a proposal.** None has been validated against ADMS-AP (see `unreadable.json`).

**Caching and harvester friendliness.** Responses are `CacheableJsonResponse`/`CacheableResponse` with the cache tag `node_list:oss_solution` (`eu_oss_export_change` for `/changes`), the contexts `url.query_args`, `user.permissions` and `user.roles:anonymous`, and per-node dependencies. Drupal's page cache and dynamic page cache can then serve repeated harvests without queries, and the cache is invalidated when a solution is saved. Headers: `Cache-Control: public, max-age=3600` (300 for `/changes`) for anonymous clients, `private` otherwise; `ETag` (SHA-256 of the body); `Last-Modified` (the latest `changed` in the response); `X-Robots-Tag: noindex`. The controller does **not** answer `304` itself, because a 304 stored by the page cache or a proxy under a 200 URL would break clients; conditional requests are left to the caches in front. Drupal core may replace `Cache-Control` on uncacheable or authenticated responses. This is from general knowledge of `FinishResponseSubscriber` and was not verified here (`unreadable.json`). Suggested guidance to publish with the API:
- identify yourself in `User-Agent` with a contact URL; harvest fully once (`per_page=500`, `cursor`), then poll `/changes?since=` at most every 5 minutes;
- honour `Retry-After` on 429/503;
- the operator exempts `/api/eu-oss/` from the HTML WAF rule and rate-limits it separately (e.g. per IP), and `robots.txt` keeps `Disallow` for HTML facets but does not block `/api/` for declared harvesters.

**B. Patch to the core module** ([`patches/eu_oss_catalogue-source-ref-and-relations.patch`](patches/eu_oss_catalogue-source-ref-and-relations.patch); `git apply --check` passes against the pinned commit):

1. **`oss_source_ref`**, a new multi-value field with a small field type `eu_oss_source_ref` (`provider`, `entry_id`, `entry_url`), one item per provider. A new optional `Project::$sourceRef` property carries the reference from the fetch to the queue worker; the queue item serialises the `Project`, and the worker uses a fresh provider instance. `Project::getHash()` excludes the property. As a result, old hashes stay valid and a solution listed by two providers does not flip hashes between them every day. `Project::withSourceRef()` returns a copy, keeping the object read-only. `EuOssCatalogueParserPluginBase::parse()` calls `->setSourceRef($provider, $project->sourceRef)` after `addProvider()`, and `OssSolution::removeProvider()` drops the provider's reference. Providers:
   - `DevelopersItalia` stores `$newItem['id']` and `ENDPOINT/{id}`;
   - `UrlListCatalogueProviderBase` stores the list URL (`apiUrl`), plus an entry ID when an endpoint declares the new optional `idKeys` (validated like `urlKeys`). It covers offentligkod.se, the French, Finnish and Belgian lists, and `custom:other`;
   - forge scans already keep the forge project ID in `oss_platform_reference`.

   A deploy hook clears `oss_source_hash` once, so the next fetch re-parses every solution and fills the new fields. The cost is one new revision and one validator call per solution.
2. **Fields for the keys dropped today**, following the existing `third_party_settings.eu_oss_catalogue.publiccode_yml.resolvers` pattern (copied from `field.field.node.oss_solution.oss_owner.yml`). The fields: `oss_is_based_on` (link, `default`, `isBasedOn`), `oss_depends_on` (string, new `dependency` resolver, `dependsOn`), `oss_organisation_uri` and `oss_organisation_name` (`default`, `organisation/uri`, `organisation/name`), and `oss_supports` (new generic `pluck` resolver, `supports` + `key: id`, with a schema entry in `eu_oss_catalogue.schema.yml`). Part A reads the same values from the stored YAML, so B is needed only to show, search or facet on them.

The patch does not include the `config/sync` copies (with UUIDs) or display settings for the new fields.

## 3. Files

| File | Purpose |
|---|---|
| `eu_oss_export/eu_oss_export.info.yml`, `.routing.yml`, `.permissions.yml`, `.services.yml` | module definition, 3 GET routes, permission, autowired services |
| `eu_oss_export/eu_oss_export.install` | `hook_schema()` (change table), `hook_install()` (permission grant, log start), `hook_uninstall()` |
| `eu_oss_export/eu_oss_export.module` | `#[LegacyHook]` wrappers for Drupal < 11.1 |
| `eu_oss_export/config/install/eu_oss_export.settings.yml`, `config/schema/…` | page sizes, max-age, `expose_publiccode`, `archived_stubs` |
| `eu_oss_export/src/Controller/ExportController.php` | the three endpoints, validation, paging, headers |
| `eu_oss_export/src/SolutionNormalizer.php` | node → record, field access, privacy |
| `eu_oss_export/src/PubliccodeSanitizer.php` | YAML parse, contact stripping, relations |
| `eu_oss_export/src/AdmsApJsonLd.php`, `src/CsvWriter.php` | JSON-LD and CSV views |
| `eu_oss_export/src/ChangeLog.php`, `ChangeLogInterface.php`, `src/Hook/EuOssExportEntityHooks.php` | change log and tombstones |
| `eu_oss_export/tests/src/Unit/PubliccodeSanitizerTest.php` | unit test (no Drupal bootstrap needed) |
| `eu_oss_export/tests/src/Kernel/ExportApiTest.php` | kernel test **outline** |
| `patches/eu_oss_catalogue-source-ref-and-relations.patch` | part B |
| `openapi.yaml` | OpenAPI 3.1 |
| `unreadable.json` | what we could not read or verify (JSON cannot carry the PROPOSAL header; it applies to that file too) |

The code is EUPL-1.2, the licence of `digit-joinup-reference`. The module's own `composer.json` says `GPL-2.0+`, so maintainers may prefer that.

## 4. How to apply

```bash
# in a digit-joinup-reference checkout at 592e1973 (or later)
cp -r proposals/eu-oss-api/eu_oss_export web/modules/custom/eu_oss_catalogue/modules/eu_oss_export
git apply proposals/eu-oss-api/patches/eu_oss_catalogue-source-ref-and-relations.patch   # optional, part B
# add 'access eu oss export' to config/sync/user.role.{anonymous,authenticated}.yml
# add eu_oss_export to config/sync/core.extension.yml; export the new field config for part B
```

## 5. How to test

```bash
drush en eu_oss_export -y && drush cr
drush deploy:hook            # part B only: clears oss_source_hash once
drush cron                   # next fetch fills oss_source_ref and the relation fields

B=https://<site>/api/eu-oss/v1
curl -s "$B/solutions?per_page=2" | jq '.meta, .links, .data[0].sources'
curl -s "$B/solutions?source=developers_italia&updated_since=2026-12-01T00:00:00Z&per_page=500" | jq '.meta.total'
curl -s "$B/solutions?format=csv&per_page=500" -D - -o solutions.csv      # Link, X-Total-Count, ETag
curl -s "$B/solutions?include_archived=1" | jq '[.data[] | select(.stub)] | length'
curl -s "$B/solutions/123?include=publiccode" | jq '.publiccode.document.maintenance'   # no contacts, no emails
curl -s "$B/solutions/123?format=jsonld" | jq '."@graph"[0]'
curl -s "$B/changes?since=2026-12-14T00:00:00Z" | jq '.meta, .data[0]'
curl -s -o /dev/null -w '%{http_code}\n' "$B/solutions?per_page=501"     # 400
curl -sI "$B/solutions" | grep -i -E 'cache-control|etag|last-modified|x-drupal-cache'
```

PHPUnit (`phpunit -c core web/modules/custom/eu_oss_catalogue/modules/eu_oss_export`):
- **Unit** `PubliccodeSanitizerTest`: contacts and contractor e-mails removed, dates kept as `YYYY-MM-DD`, relations extracted, invalid YAML returns NULL.
- **Kernel** `ExportApiTest` (outline): enable `eu_oss_catalogue` + dependencies, install its config, create two `oss_solution` nodes and archive one. Then check:
  1. the default list hides the archived node;
  2. `include_archived=1` returns a stub;
  3. `per_page=501` and a bad `updated_since` give 400;
  4. after a delete, `/changes` lists `created, created, archived, deleted` and `/solutions/{nid}` returns 410;
  5. CSV content type and the JSON-LD `@type`;
  6. the cache tag `node_list:oss_solution`, the context `url.query_args` and an `ETag` are present;
  7. personal data never appears with `include=publiccode`.
- Part B (to write): extend `DevelopersItaliaFetchTest` (fixture `tests/fixtures/http_response/developers_italia.yml`) to assert `oss_source_ref` = `developers_italia` + the API id; extend `UrlListCatalogueProviderTest` for `idKeys`; check that `Project::getHash()` is unchanged for a project without `sourceRef`.

## 6. Upstream files this relies on (all consulted 2026-12-14)

Base: `https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/`

| Part | File (pinned link) | What we rely on |
|---|---|---|
| A | [eu_oss_catalogue/src/Entity/OssSolutionInterface.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/Entity/OssSolutionInterface.php) | `PUBLICCODE_YAML_FIELD`, `PUBLICCODE_VALIDATION_*` constants, `isArchived()`, `getPublicCodeYaml()` |
| A, B | [eu_oss_catalogue/src/Entity/OssSolution.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/Entity/OssSolution.php#L48-60) | bundle class, `removeProvider()` (L48-53), `isArchived()` (L58-60) |
| A | [eu_oss_catalogue/src/Hook/EuOssCatalogueAccessHooks.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/Hook/EuOssCatalogueAccessHooks.php#L22-32) | archived solutions forbidden without `administer eu oss catalogue` |
| A | [eu_oss_catalogue/src/Plugin/eu_oss_catalogue/Parser/PublicCodeYml.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/Plugin/eu_oss_catalogue/Parser/PublicCodeYml.php#L80-93) | delete + re-create on language change (L81-93); resolver loop (L95-153) |
| A | [eu_oss_catalogue/src/EuOssCatalogue.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/EuOssCatalogue.php#L175-198) | revision log messages and `oss_archived` on save (L175-198), archive on provider removal (L279-298), hash check (L320-336), invalid-file save (L386-398) |
| A | [eu_oss_catalogue/src/Plugin/eu_oss_catalogue/Resolver/PubliccodeYmlContentResolver.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/Plugin/eu_oss_catalogue/Resolver/PubliccodeYmlContentResolver.php#L287-291) | raw text stored to avoid date → timestamp conversion |
| A | [eu_oss_catalogue/src/Attribute/EuOssCatalogueProvider.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/Attribute/EuOssCatalogueProvider.php), [src/Entity/CatalogueType.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/Entity/CatalogueType.php) | provider definition keys `label`, `type`, `weblinks`, `country` |
| A | [eu_oss_catalogue/eu_oss_catalogue.services.yml](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/eu_oss_catalogue.services.yml), [.routing.yml](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/eu_oss_catalogue.routing.yml), [.permissions.yml](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/eu_oss_catalogue.permissions.yml), [.info.yml](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/eu_oss_catalogue.info.yml) | service `plugin.manager.eu_oss_catalogue.provider`, autowiring style, admin-only routes, permission name |
| A | [eu_oss_catalogue/config/install/](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/tree/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/config/install) `field.storage.node.oss_*.yml`, `field.field.node.oss_solution.oss_*.yml` | field names, types, cardinality, translatability |
| A | [config/sync/core.base_field_override.node.oss_solution.changed.yml](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/config/sync/core.base_field_override.node.oss_solution.changed.yml), [config/sync/pathauto.pattern.node__oss_solution.yml](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/config/sync/pathauto.pattern.node__oss_solution.yml), [config/sync/language.content_settings.node.oss_solution.yml](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/config/sync/language.content_settings.node.oss_solution.yml) | `changed` not translatable (one sort key per node); alias pattern; content translation enabled |
| A | [config/sync/user.role.anonymous.yml](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/config/sync/user.role.anonymous.yml#L34-47), [config/sync/rest.resource.entity.node.yml](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/config/sync/rest.resource.entity.node.yml) | anonymous permissions; existing node REST resource (GET; jsonld, rdfxml, ntriples, turtle, n3; cookie auth) |
| A | [joinup_communities/joinup_oss_catalogue/joinup_oss_catalogue.routing.yml](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/joinup_communities/joinup_oss_catalogue/joinup_oss_catalogue.routing.yml) | public route `joinup_oss_catalogue.catalogue_source` = `/eu-oss-catalogue/source/{plugin}` |
| A | [joinup_oss_catalogue/src/Hook/JoinupOssCatalogueAccessHooks.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/joinup_communities/joinup_oss_catalogue/src/Hook/JoinupOssCatalogueAccessHooks.php#L57-82), [src/Hook/JoinupOssCatalogueEntityHooks.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/joinup_communities/joinup_oss_catalogue/src/Hook/JoinupOssCatalogueEntityHooks.php#L27-32), [src/Hook/JoinupOssCatalogueTranslationHooks.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/joinup_communities/joinup_oss_catalogue/src/Hook/JoinupOssCatalogueTranslationHooks.php#L30-60) | `oss_validation_issues` hidden when there are no errors; bundle class replaced by `JoinupOssSolution` (still an `OssSolutionInterface`); translations re-translated by continuous TMGMT jobs |
| B | [eu_oss_catalogue/src/Model/Project.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/Model/Project.php#L14-30) | constructor (L14-30), `getHash()` (L68-70) |
| B | [eu_oss_catalogue/src/EuOssCatalogueParserPluginBase.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/EuOssCatalogueParserPluginBase.php#L62-98) | `parse()`: `loadByProperties(['oss_git_url' => …])` (L66), `->addProvider($provider)` (L95) |
| B | [eu_oss_catalogue/src/Plugin/eu_oss_catalogue/Provider/DevelopersItalia.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/Plugin/eu_oss_catalogue/Provider/DevelopersItalia.php#L135-150) | yield loop (L135-150); `$newItem['id']` (L197) and `yamlContent` keyed by URL (L228-230) |
| B | [eu_oss_catalogue/src/Plugin/eu_oss_catalogue/Provider/UrlListCatalogueProviderBase.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/Plugin/eu_oss_catalogue/Provider/UrlListCatalogueProviderBase.php#L547-595) | endpoint validation (L383-404), yield (L438-446), `processResponseData()` (L547-595) |
| B | [eu_oss_catalogue/src/Plugin/eu_oss_catalogue/Resolver/DefaultResolver.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/Plugin/eu_oss_catalogue/Resolver/DefaultResolver.php#L64-87), [config/schema/eu_oss_catalogue.schema.yml](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/config/schema/eu_oss_catalogue.schema.yml), [field.field.node.oss_solution.oss_owner.yml](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/config/install/field.field.node.oss_solution.oss_owner.yml), [src/Plugin/Field/FieldType/ValidationIssueItem.php](https://gitlab.dhs.tech.ec.europa.eu/ec-europa/digit-joinup-reference/-/blob/592e197317c563a2afa0348878fecda3de6e94b9/web/modules/custom/eu_oss_catalogue/src/Plugin/Field/FieldType/ValidationIssueItem.php) | resolver pattern and config schema; field type pattern for `SourceRefItem` |

## 7. Upstream facts found while writing this (add to or correct HOW-IT-WORKS.md)

All at commit `592e1973`, consulted 2026-12-14.

1. **The "Other" provider is public.** `custom:other` is `web/modules/custom/joinup_communities/joinup_oss_catalogue/src/Plugin/eu_oss_catalogue/Provider/CustomOther.php`, a `UrlListCatalogueProviderBase` reading `https://code.europa.eu/eu-oss-catalogue/conf/-/raw/main/projects.json` (`rootKeys: [projects]`, `urlKeys: [url]`). HOW-IT-WORKS §6 and §10 call it "inferred" and "not in the public module": it is not in `eu_oss_catalogue` but it is in the same public repository. The inference was right.
2. **Archived solutions are hidden from the public.** `EuOssCatalogueAccessHooks::nodeAccess()` forbids `view` of an archived solution without `administer eu oss catalogue`. Re-users cannot see what was archived today; the change feed above fixes this.
3. **A language switch deletes the node.** `PublicCodeYml::getProcessedSolution()` deletes and re-creates the solution, keeping nid and uuid, when the language with most features changes. Revision history is lost at that point.
4. **REST.** No role in `config/sync/user.role.*.yml` has a `restful get entity:node` permission. The anonymous role has `access content` and `sparql endpoint query`. `rest.resource.entity.node.yml` enables GET in RDF formats with cookie authentication. Whether anonymous `GET /node/{nid}?_format=jsonld` works for `oss_solution` depends on core's entity resource access (not verified, see `unreadable.json`). The portal has no JSON:API configuration in `config/sync` (no `jsonapi*` file), consistent with our 404 on `/jsonapi`.
5. **Controller directory.** `src/Controller/EuOssCatalogueController.php` exists. It holds one admin page (`/admin/content/eu-oss-catalogue`, permission `administer eu oss catalogue`): a placeholder provider table with a `@todo` for per-provider statistics (ISAICP-7947). The only public EU OSS route besides node pages is `/eu-oss-catalogue/source/{plugin}` (`_access: 'TRUE'`) in `joinup_oss_catalogue`.
6. **Machine translation.** `JoinupOssCatalogueTranslationHooks::nodePresave()` marks the translations that were not updated by the import as outdated when the source text changes, "so that the continuous TMGMT jobs re-translate them". `tmgmt`, `tmgmt_content` and `tmgmt_ec_etranslation` are enabled (`config/sync/core.extension.yml`). This supports the open question in HOW-IT-WORKS §10: languages absent from publiccode.yml are produced on the portal, very probably by eTranslation. The continuous job configuration is content, not config, so it is not verified.
7. **Platform.** The site runs Drupal core 11.4.14 (`composer.lock`) and requires PHP ≥ 8.5 (`composer.json`). `eu_oss_catalogue.info.yml` declares `core_version_requirement: ">=10.0"`, but the module uses only `#[Hook]` classes and has no `.module` file, so in practice it needs Drupal 11.1 or later.
8. **Licences.** The repository `LICENSE` is EUPL-1.2. The module's own `composer.json` says `"license": "GPL-2.0+"` and points to a drupal.org sandbox (`itamair/3372413`).
9. **Minor bug.** In `UrlListCatalogueProviderBase::processResponseData()` (L548-551), a non-array row is logged but not skipped (no `continue`). The log message also uses `@endpoint-url` without passing it.
10. **Bundle class.** `joinup_oss_catalogue` replaces the `oss_solution` bundle class with `JoinupOssSolution extends OssSolution`.

## 8. Open questions for the maintainers

1. Is a public read API acceptable on the portal? Under which data licence would the solution metadata be published (not stated on the About page)?
2. Should archived solutions be exposed as stubs (identifiers + repository URL), given that the pages are hidden today?
3. Contractor names and `legal.mainCopyrightOwner` can be physical persons under the standard. Should they stay in the bulk export, as on the HTML pages? A data-protection assessment by the controller is out of scope here.
4. Can `/api/eu-oss/` get its own WAF/rate-limit rule? What limit?
5. Tombstone retention: keep forever (small table) or purge after N months?
6. ADMS-AP: is this mapping, or a Joinup-native ADMS-AP serialiser (`joinup_rdf`), the better route? Which identifiers (node URL, uuid, a new PURL) should be the asset IRIs?
7. Part B: is a custom field type acceptable, or should `oss_source_ref` reuse `link` (uri = entry URL, title = provider)? Should the re-parse deploy hook run, or should the fields fill gradually?
8. Would the team rather store a per-solution "last valid publiccode.yml" date, so the export can show how long a frozen (invalid) solution has been stale?
9. Licence of a contributed submodule: EUPL-1.2 (repository) or GPL-2.0+ (module composer.json)?

## 9. Checks done and limits

- `git apply --check` of the patch against the pinned commit: passes. The patch was produced as a diff of edited copies of the real upstream files.
- PHP syntax: **`php -l` was not available** on our server (no PHP binary; Docker not accessible). Every PHP file of the submodule and every PHP file touched or added by the patch was instead parsed with [glayzzle/php-parser](https://github.com/glayzzle/php-parser) 3.7.0 (PHP 8 mode): all files parse; two deliberately broken samples were rejected. This is a syntax check only: no static analysis, no Drupal bootstrap, no test run.
- YAML files load with PyYAML. All `$ref`s in `openapi.yaml` resolve and its component schemas pass a JSON Schema 2020-12 meta-schema check. It was not validated with an OpenAPI linter.
- Not checked: behaviour on a running Joinup instance, performance on 1,286 nodes × 24 translations, the WAF, Drupal core response-header handling, ADMS-AP conformance (see `unreadable.json`).
- Conflict of interest: none known. The proposal supports this project's own EU index idea (`docs/EU-INDEX-PROPOSAL.md`).
