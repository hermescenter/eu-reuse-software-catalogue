<?php

// PROPOSAL — not submitted, not tested against a running Joinup instance.

declare(strict_types=1);

namespace Drupal\eu_oss_export;

/**
 * Minimal ADMS-AP-style JSON-LD view of export records.
 *
 * Every mapping choice below is a proposal for discussion. The output has not
 * been validated against the ADMS-AP SHACL shapes. In particular:
 * - adms:Asset per solution, identified by its unaliased node URL;
 * - one dcat:Distribution (also typed adms:AssetDistribution) per repository,
 *   with the SPDX licence IRI when the licence term is a single SPDX ID;
 * - dct:source points to the source catalogue entries when known (needs the
 *   proposed oss_source_ref field), otherwise to the provider weblinks;
 * - isBasedOn -> prov:wasDerivedFrom (PROV-O, outside ADMS-AP);
 * - dependsOn -> dct:requires (blank nodes with a title);
 * - supports (URIs only) -> dct:conformsTo; "alias:" values are not IRIs and
 *   are left out;
 * - developmentStatus -> adms:status, mapping in STATUS (to be checked
 *   against the ADMS status vocabulary used by Joinup).
 */
final class AdmsApJsonLd {

  /**
   * JSON-LD context.
   */
  private const array CONTEXT = [
    'adms' => 'http://www.w3.org/ns/adms#',
    'dcat' => 'http://www.w3.org/ns/dcat#',
    'dct' => 'http://purl.org/dc/terms/',
    'foaf' => 'http://xmlns.com/foaf/0.1/',
    'prov' => 'http://www.w3.org/ns/prov#',
    'xsd' => 'http://www.w3.org/2001/XMLSchema#',
  ];

  /**
   * Proposed publiccode.yml developmentStatus -> ADMS status mapping.
   */
  private const array STATUS = [
    'concept' => 'http://purl.org/adms/status/UnderDevelopment',
    'development' => 'http://purl.org/adms/status/UnderDevelopment',
    'beta' => 'http://purl.org/adms/status/UnderDevelopment',
    'stable' => 'http://purl.org/adms/status/Completed',
    'obsolete' => 'http://purl.org/adms/status/Deprecated',
  ];

  /**
   * Builds a JSON-LD document for one or more records.
   *
   * @param list<array<string, mixed>> $records
   *   Records from SolutionNormalizer::normalize().
   * @param array<string, mixed> $meta
   *   Paging metadata, added as a non-RDF "meta" member.
   *
   * @return array<string, mixed>
   *   The JSON-LD document.
   */
  public function document(array $records, array $meta = []): array {
    $document = [
      '@context' => self::CONTEXT,
      '@graph' => array_map($this->asset(...), array_values(array_filter($records, static fn(array $r): bool => empty($r['stub'])))),
    ];
    if ($meta !== []) {
      // Ignored by JSON-LD processors (not in the context).
      $document['meta'] = $meta;
    }
    return $document;
  }

  /**
   * Maps one record to an adms:Asset node.
   */
  private function asset(array $record): array {
    $lang = $record['langcode'] ?? NULL;
    $asset = [
      '@id' => $record['canonical'],
      '@type' => 'adms:Asset',
      'dct:identifier' => $record['canonical'],
      'dct:title' => $this->literal($record['name'], $lang),
      'dct:issued' => ['@value' => $record['created'], '@type' => 'xsd:dateTime'],
      'dct:modified' => ['@value' => $record['changed'], '@type' => 'xsd:dateTime'],
      'dcat:landingPage' => ['@id' => $record['url']],
    ];

    $descriptions = [];
    foreach ($record['descriptions'] ?? [] as $langcode => $description) {
      if (!empty($description['short'])) {
        $descriptions[] = $this->literal($description['short'], (string) $langcode);
      }
    }
    if ($descriptions) {
      $asset['dct:description'] = $descriptions;
    }
    if (!empty($record['landing_url'])) {
      $asset['foaf:homepage'] = ['@id' => $record['landing_url']];
    }
    if (!empty($record['categories'])) {
      // Term names of the oss_category vocabulary; their language is not
      // asserted.
      $asset['dcat:keyword'] = array_map(fn(string $c): array => $this->literal($c, NULL), $record['categories']);
    }
    if (isset(self::STATUS[$record['development_status'] ?? ''])) {
      $asset['adms:status'] = ['@id' => self::STATUS[$record['development_status']]];
    }

    $relations = $record['relations'] ?? NULL;
    if (!empty($relations['organisation']['uri'])) {
      $publisher = ['@id' => $relations['organisation']['uri']];
      if (!empty($relations['organisation']['name'])) {
        $publisher['foaf:name'] = $relations['organisation']['name'];
      }
      $asset['dct:publisher'] = $publisher;
    }
    if (!empty($relations['is_based_on'])) {
      $asset['prov:wasDerivedFrom'] = array_map(static fn(string $u): array => ['@id' => $u], $relations['is_based_on']);
    }
    $requires = [];
    foreach ($relations['depends_on'] ?? [] as $kind => $dependencies) {
      foreach ($dependencies as $dependency) {
        $requires[] = ['dct:title' => (string) $dependency['name'], 'dct:type' => (string) $kind];
      }
    }
    if ($requires) {
      $asset['dct:requires'] = $requires;
    }
    $conformsTo = array_values(array_filter($relations['supports'] ?? [], static fn(string $id): bool => !str_starts_with($id, 'alias:')));
    if ($conformsTo) {
      $asset['dct:conformsTo'] = array_map(static fn(string $u): array => ['@id' => $u], $conformsTo);
    }

    $sources = [];
    foreach ($record['sources'] ?? [] as $source) {
      if (!empty($source['entry_url'])) {
        $sources[] = ['@id' => $source['entry_url']];
      }
      else {
        foreach ($source['weblinks'] ?? [] as $weblink) {
          $sources[] = ['@id' => $weblink];
        }
      }
    }
    if ($sources) {
      $asset['dct:source'] = $sources;
    }

    if (!empty($record['repository']['url'])) {
      $distribution = [
        '@type' => ['dcat:Distribution', 'adms:AssetDistribution'],
        'dcat:accessURL' => ['@id' => $record['repository']['url']],
      ];
      $licence = $record['license'] ?? NULL;
      if (is_string($licence) && preg_match('/^[A-Za-z0-9.+-]+$/', $licence)) {
        $distribution['dct:license'] = ['@id' => 'https://spdx.org/licenses/' . $licence];
      }
      $asset['dcat:distribution'] = [$distribution];
    }

    return $asset;
  }

  /**
   * Returns a language-tagged literal, or a plain one without a language.
   */
  private function literal(string $value, ?string $langcode): array {
    return $langcode ? ['@value' => $value, '@language' => $langcode] : ['@value' => $value];
  }

}
