<?php

// PROPOSAL — not submitted, not tested against a running Joinup instance.

declare(strict_types=1);

namespace Drupal\eu_oss_export;

use Drupal\Core\Cache\CacheableMetadata;
use Drupal\Core\Field\FieldItemListInterface;
use Drupal\Core\Routing\RouteProviderInterface;
use Drupal\Core\Url;
use Drupal\eu_oss_catalogue\Entity\OssSolutionInterface;
use Drupal\eu_oss_catalogue\EuOssCataloguePluginManagerInterface;
use Drupal\node\NodeInterface;
use Symfony\Component\DependencyInjection\Attribute\Autowire;

/**
 * Turns oss_solution nodes into export records (plain arrays).
 *
 * Field names are those of eu_oss_catalogue/config/install at commit
 * 592e197317c563a2afa0348878fecda3de6e94b9. Every field goes through field
 * access, so site-level restrictions (e.g. joinup_oss_catalogue hiding
 * oss_validation_issues when there are no errors) are honoured.
 *
 * Never exported: oss_maintenance_contacts (persons), contractor e-mail
 * addresses, oss_source_hash, the raw oss_publiccode_yml_content text.
 */
final class SolutionNormalizer {

  /**
   * Route of the per-source page, provided by joinup_oss_catalogue.
   */
  private const string SOURCE_PAGE_ROUTE = 'joinup_oss_catalogue.catalogue_source';

  public function __construct(
    #[Autowire(service: 'plugin.manager.eu_oss_catalogue.provider')]
    private readonly EuOssCataloguePluginManagerInterface $providerManager,
    private readonly PubliccodeSanitizer $sanitizer,
    private readonly RouteProviderInterface $routeProvider,
  ) {}

  /**
   * Whether a provider plugin ID exists.
   */
  public function providerExists(string $providerId): bool {
    return $this->providerManager->hasDefinition($providerId);
  }

  /**
   * Normalises a solution the viewer has access to.
   *
   * @param \Drupal\eu_oss_catalogue\Entity\OssSolutionInterface $solution
   *   The solution (default translation).
   * @param \Drupal\Core\Cache\CacheableMetadata $cache
   *   Collects the cacheability of everything read.
   * @param bool $full
   *   TRUE for the single-record endpoint (long texts, contractors, issues).
   * @param bool $includePubliccode
   *   TRUE to add the sanitised publiccode.yml document.
   *
   * @return array<string, mixed>
   *   The export record.
   */
  public function normalize(OssSolutionInterface $solution, CacheableMetadata $cache, bool $full = FALSE, bool $includePubliccode = FALSE): array {
    $cache->addCacheableDependency($solution);

    // The stored publiccode.yml copy feeds the relations the catalogue does
    // not map (organisation.uri, isBasedOn, dependsOn, supports) and the
    // origin of each description language. It is never exported raw.
    $publiccode = $this->sanitizer->parse(
      $this->value($solution, OssSolutionInterface::PUBLICCODE_YAML_FIELD, $cache),
    );

    $record = [
      'id' => (int) $solution->id(),
      'uuid' => (string) $solution->uuid(),
      'name' => (string) $solution->label(),
      'langcode' => $solution->language()->getId(),
      'url' => $this->url($solution->toUrl('canonical', ['absolute' => TRUE]), $cache),
      // Unaliased, stable even when the title (and so the alias) changes.
      'canonical' => $this->url($solution->toUrl('canonical', ['absolute' => TRUE, 'alias' => TRUE]), $cache),
      'api_url' => $this->url(Url::fromRoute('eu_oss_export.solution', ['nid' => $solution->id()], ['absolute' => TRUE]), $cache),
      'repository' => [
        'url' => $this->uri($solution, 'oss_git_url', $cache),
        'hosting_platform' => $this->pluginIds($solution, 'oss_hosting_platform', $cache)[0] ?? NULL,
        'default_branch' => $this->value($solution, 'oss_default_branch', $cache),
        'platform_reference' => $this->value($solution, 'oss_platform_reference', $cache),
      ],
      'sources' => $this->sources($solution, $cache),
      'landing_url' => $this->uri($solution, 'oss_landing_url', $cache),
      'logo' => $this->uri($solution, 'oss_logo', $cache),
      'descriptions' => $this->descriptions($solution, $publiccode, $full, $cache),
      'categories' => $this->labels($solution, 'oss_categories', $cache),
      'license' => $this->labels($solution, 'oss_license', $cache)[0] ?? NULL,
      'development_status' => $this->value($solution, 'oss_development_status', $cache),
      'software_type' => $this->labels($solution, 'oss_software_type', $cache)[0] ?? NULL,
      'platforms' => $this->labels($solution, 'oss_platforms', $cache),
      'scope' => $this->labels($solution, 'oss_scope', $cache),
      'maintenance_type' => $this->value($solution, 'oss_maintenance_type', $cache),
      'main_copyright_owner' => $this->value($solution, 'oss_owner', $cache),
      'available_languages' => $this->values($solution, 'oss_available_languages', $cache),
      'used_by' => $this->labels($solution, 'oss_used_by', $cache),
      'software_version' => $this->value($solution, 'oss_software_version', $cache),
      'release_date' => $this->value($solution, 'oss_release_date', $cache),
      'forge' => [
        'stars' => $this->int($solution, 'oss_git_stars', $cache),
        'forks' => $this->int($solution, 'oss_git_forks', $cache),
        'open_issues' => $this->int($solution, 'oss_git_open_issues', $cache),
        'open_pull_requests' => $this->int($solution, 'oss_git_open_pull_requests', $cache),
      ],
      'publiccode' => [
        'version' => $this->value($solution, 'oss_publiccode_yml_version', $cache),
        'validation_status' => $this->value($solution, OssSolutionInterface::PUBLICCODE_VALIDATION_STATUS_FIELD, $cache),
      ],
      'relations' => $publiccode !== NULL ? $this->sanitizer->relations($publiccode) : NULL,
      'vitality' => $solution->hasField('oss_vitality_index') ? [
        'index' => $this->float($solution, 'oss_vitality_index', $cache),
        'range' => $this->value($solution, 'oss_vitality_index_range', $cache),
      ] : NULL,
      'archived' => $solution->isArchived(),
      'created' => $this->iso((int) $solution->getCreatedTime()),
      'changed' => $this->iso((int) $solution->getChangedTime()),
    ];

    if ($full) {
      $record['git_description'] = $this->value($solution, 'oss_git_description', $cache);
      $record['documentation'] = $this->uri($solution, 'oss_documentation', $cache);
      $record['screenshots'] = $this->uris($solution, 'oss_screenshots', $cache);
      $record['maintenance_contractors'] = $this->contractors($solution, $cache);
      $record['publiccode']['validation_issues'] = $this->validationIssues($solution, $cache);
    }

    if ($includePubliccode && $publiccode !== NULL) {
      $record['publiccode']['document'] = $this->sanitizer->sanitize($publiccode);
      $record['publiccode']['document_note'] = 'Parsed from the copy stored by the catalogue; maintenance.contacts and contractor e-mail addresses removed. The authoritative file is publiccode.yml in the repository.';
    }

    return $record;
  }

  /**
   * Minimal record for an archived solution the viewer may not see in full.
   *
   * @return array<string, mixed>
   *   Identifiers, repository, archived flag and change time only.
   */
  public function stub(OssSolutionInterface $solution, CacheableMetadata $cache): array {
    $cache->addCacheableDependency($solution);
    $repository = $solution->get('oss_git_url')->isEmpty() ? NULL : (string) $solution->get('oss_git_url')->first()->get('uri')->getValue();
    return [
      'id' => (int) $solution->id(),
      'uuid' => (string) $solution->uuid(),
      'stub' => TRUE,
      'repository' => ['url' => $repository],
      'archived' => $solution->isArchived(),
      'changed' => $this->iso((int) $solution->getChangedTime()),
    ];
  }

  /**
   * Formats a Unix timestamp as ISO 8601 in UTC.
   */
  public function iso(int $timestamp): string {
    return gmdate('Y-m-d\TH:i:s\Z', $timestamp);
  }

  /**
   * Returns the field items if the field exists and may be viewed.
   */
  private function items(NodeInterface $node, string $field, CacheableMetadata $cache): ?FieldItemListInterface {
    if (!$node->hasField($field)) {
      return NULL;
    }
    $items = $node->get($field);
    $access = $items->access('view', NULL, TRUE);
    $cache->addCacheableDependency($access);
    return $access->isAllowed() ? $items : NULL;
  }

  /**
   * Returns the main property of the first item, as a string.
   */
  private function value(NodeInterface $node, string $field, CacheableMetadata $cache): ?string {
    $values = $this->values($node, $field, $cache);
    return $values[0] ?? NULL;
  }

  /**
   * Returns the main property of every item, as strings.
   *
   * @return list<string>
   *   The values.
   */
  private function values(NodeInterface $node, string $field, CacheableMetadata $cache): array {
    $items = $this->items($node, $field, $cache);
    if ($items === NULL) {
      return [];
    }
    $property = $items->getFieldDefinition()->getFieldStorageDefinition()->getMainPropertyName();
    $values = [];
    foreach ($items as $item) {
      $value = $item->get($property)->getValue();
      if ($value !== NULL && $value !== '') {
        $values[] = (string) $value;
      }
    }
    return $values;
  }

  /**
   * Returns the first value as an integer.
   */
  private function int(NodeInterface $node, string $field, CacheableMetadata $cache): ?int {
    $value = $this->value($node, $field, $cache);
    return $value === NULL ? NULL : (int) $value;
  }

  /**
   * Returns the first value as a float.
   */
  private function float(NodeInterface $node, string $field, CacheableMetadata $cache): ?float {
    $value = $this->value($node, $field, $cache);
    return $value === NULL ? NULL : (float) $value;
  }

  /**
   * Returns the URI of the first link item.
   */
  private function uri(NodeInterface $node, string $field, CacheableMetadata $cache): ?string {
    return $this->uris($node, $field, $cache)[0] ?? NULL;
  }

  /**
   * Returns the URIs of all link items.
   *
   * @return list<string>
   *   The URIs.
   */
  private function uris(NodeInterface $node, string $field, CacheableMetadata $cache): array {
    return $this->values($node, $field, $cache);
  }

  /**
   * Returns the plugin IDs of a plugin_reference field.
   *
   * @return list<string>
   *   The plugin IDs.
   */
  private function pluginIds(NodeInterface $node, string $field, CacheableMetadata $cache): array {
    return $this->values($node, $field, $cache);
  }

  /**
   * Returns the labels of referenced entities the viewer may see.
   *
   * @return list<string>
   *   The labels (taxonomy term names for the oss_* vocabularies).
   */
  private function labels(NodeInterface $node, string $field, CacheableMetadata $cache): array {
    $items = $this->items($node, $field, $cache);
    if ($items === NULL) {
      return [];
    }
    $labels = [];
    foreach ($items->referencedEntities() as $entity) {
      $access = $entity->access('view', NULL, TRUE);
      $cache->addCacheableDependency($access)->addCacheableDependency($entity);
      if ($access->isAllowed()) {
        $labels[] = (string) $entity->label();
      }
    }
    return $labels;
  }

  /**
   * Returns the absolute URL string and collects its cacheability.
   */
  private function url(Url $url, CacheableMetadata $cache): string {
    $generated = $url->toString(TRUE);
    $cache->addCacheableDependency($generated);
    return $generated->getGeneratedUrl();
  }

  /**
   * Returns the source catalogues of a solution, with entry references.
   *
   * @return list<array<string, mixed>>
   *   One element per provider.
   */
  private function sources(OssSolutionInterface $solution, CacheableMetadata $cache): array {
    // Entry references exist only with the proposed oss_source_ref field
    // (patches/eu_oss_catalogue-source-ref-and-relations.patch).
    $refs = [];
    if ($items = $this->items($solution, 'oss_source_ref', $cache)) {
      foreach ($items as $item) {
        $refs[(string) $item->get('provider')->getValue()] = [
          'entry_id' => $item->get('entry_id')->getValue(),
          'entry_url' => $item->get('entry_url')->getValue(),
        ];
      }
    }

    $hasSourcePage = $this->routeProvider->getRoutesByNames([self::SOURCE_PAGE_ROUTE]) !== [];
    $sources = [];
    foreach ($this->pluginIds($solution, 'oss_source', $cache) as $providerId) {
      $definition = $this->providerManager->getDefinition($providerId, FALSE) ?? [];
      $type = $definition['type'] ?? NULL;
      $sources[] = [
        'provider' => $providerId,
        'label' => isset($definition['label']) ? (string) $definition['label'] : NULL,
        'type' => $type instanceof \BackedEnum ? $type->value : $type,
        'country' => $definition['country'] ?? NULL,
        'weblinks' => array_values(array_filter(array_map(
          static fn(mixed $link): ?string => is_array($link) && !empty($link['url']) ? (string) $link['url'] : NULL,
          $definition['weblinks'] ?? [],
        ))),
        'page' => $hasSourcePage
          ? $this->url(Url::fromRoute(self::SOURCE_PAGE_ROUTE, ['plugin' => $providerId], ['absolute' => TRUE]), $cache)
          : NULL,
        'entry_id' => $refs[$providerId]['entry_id'] ?? NULL,
        'entry_url' => $refs[$providerId]['entry_url'] ?? NULL,
      ];
    }
    return $sources;
  }

  /**
   * Returns descriptions per published translation, with their origin.
   *
   * @return array<string, array<string, mixed>>
   *   Keyed by langcode.
   */
  private function descriptions(OssSolutionInterface $solution, ?array $publiccode, bool $full, CacheableMetadata $cache): array {
    $publisherLanguages = $publiccode !== NULL ? $this->sanitizer->descriptionLanguages($publiccode) : [];
    $descriptions = [];
    foreach (array_keys($solution->getTranslationLanguages()) as $langcode) {
      $translation = $solution->getTranslation($langcode);
      if (!$translation instanceof OssSolutionInterface || !$translation->isPublished()) {
        continue;
      }
      $entry = [
        'short' => $this->value($translation, 'oss_short_description', $cache),
        // "publiccode.yml" when the publisher wrote this language; otherwise
        // the text was produced on the portal (joinup_oss_catalogue flags
        // such translations for re-translation by continuous TMGMT jobs).
        'origin' => in_array($langcode, $publisherLanguages, TRUE) ? 'publiccode.yml' : 'portal',
      ];
      if ($full) {
        $entry['long'] = $this->value($translation, 'oss_long_description', $cache);
        $entry['features'] = $this->values($translation, 'oss_features', $cache);
      }
      $descriptions[$langcode] = $entry;
    }
    return $descriptions;
  }

  /**
   * Returns contractors without e-mail addresses.
   *
   * @return list<array{name: string, website: ?string, until: ?string}>
   *   Contractor organisations.
   */
  private function contractors(OssSolutionInterface $solution, CacheableMetadata $cache): array {
    $items = $this->items($solution, 'oss_maintenance_contractors', $cache);
    if ($items === NULL) {
      return [];
    }
    $contractors = [];
    foreach ($items->referencedEntities() as $contractor) {
      $access = $contractor->access('view', NULL, TRUE);
      $cache->addCacheableDependency($access)->addCacheableDependency($contractor);
      if (!$access->isAllowed() || !$contractor instanceof NodeInterface) {
        continue;
      }
      $contractors[] = [
        'name' => (string) $contractor->label(),
        'website' => $this->uri($contractor, 'oss_contractor_website', $cache),
        'until' => $this->value($contractor, 'oss_contractor_until', $cache),
      ];
    }
    return $contractors;
  }

  /**
   * Returns the validation issues the viewer may see.
   *
   * @return list<array<string, mixed>>
   *   Issues with key, description, line, column and type.
   */
  private function validationIssues(OssSolutionInterface $solution, CacheableMetadata $cache): array {
    $items = $this->items($solution, OssSolutionInterface::PUBLICCODE_VALIDATION_ISSUES_FIELD, $cache);
    if ($items === NULL) {
      return [];
    }
    $issues = [];
    foreach ($items as $item) {
      $issues[] = [
        'key' => $item->get('key')->getValue(),
        'description' => $item->get('description')->getValue(),
        'line' => $item->get('line')->getValue(),
        'column' => $item->get('column')->getValue(),
        'type' => $item->get('type')->getValue(),
      ];
    }
    return $issues;
  }

}
