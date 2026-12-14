<?php

// PROPOSAL — not submitted, not tested against a running Joinup instance.

declare(strict_types=1);

namespace Drupal\eu_oss_export;

use Symfony\Component\Yaml\Exception\ParseException;
use Symfony\Component\Yaml\Yaml;

/**
 * Parses the stored publiccode.yml and removes personal contact data.
 *
 * The publiccode.yml standard (v0.8.0, "Contact") requires
 * maintenance.contacts to be physical persons with a direct e-mail address
 * and phone number, and allows maintenance.contractors[].email to be a
 * person's direct address. These are removed before anything is exported.
 * The raw text is never exported: the file in the repository stays the
 * authoritative copy for anyone who needs it.
 */
final class PubliccodeSanitizer {

  /**
   * Keys removed from the document, as paths. '*' matches every list item.
   *
   * @var list<list<string>>
   */
  private const array REMOVED_PATHS = [
    ['maintenance', 'contacts'],
    ['maintenance', 'contractors', '*', 'email'],
  ];

  /**
   * Parses YAML text into an array, or returns NULL if it cannot.
   *
   * Dates are parsed as dates and written back as YYYY-MM-DD strings, so
   * unquoted dates do not turn into Unix timestamps (the reason why the
   * upstream PubliccodeYmlContentResolver stores the raw text).
   */
  public function parse(?string $yaml): ?array {
    if ($yaml === NULL || trim($yaml) === '') {
      return NULL;
    }
    try {
      $data = Yaml::parse($yaml, Yaml::PARSE_DATETIME);
    }
    catch (ParseException) {
      return NULL;
    }
    return is_array($data) ? $this->normaliseDates($data) : NULL;
  }

  /**
   * Returns the document without personal contact data.
   */
  public function sanitize(array $publiccode): array {
    foreach (self::REMOVED_PATHS as $path) {
      $this->unsetPath($publiccode, $path);
    }
    return $publiccode;
  }

  /**
   * Extracts the identifiers and relations the catalogue does not map.
   *
   * @return array{organisation: array{uri: ?string, name: ?string}, is_based_on: list<string>, depends_on: array<string, list<array>>, supports: list<string>}
   *   Structured values, empty when absent.
   */
  public function relations(array $publiccode): array {
    $isBasedOn = $publiccode['isBasedOn'] ?? [];
    // A single string is the deprecated form of the same key.
    $isBasedOn = is_string($isBasedOn) ? [$isBasedOn] : (is_array($isBasedOn) ? $isBasedOn : []);

    $dependsOn = [];
    foreach (['open', 'proprietary', 'hardware'] as $kind) {
      foreach ((array) ($publiccode['dependsOn'][$kind] ?? []) as $dependency) {
        if (is_array($dependency) && isset($dependency['name']) && is_scalar($dependency['name'])) {
          $dependsOn[$kind][] = array_intersect_key($dependency, array_flip(['name', 'version', 'versionMin', 'versionMax', 'optional']));
        }
      }
    }

    $supports = [];
    foreach ((array) ($publiccode['supports'] ?? []) as $item) {
      if (is_array($item) && isset($item['id']) && is_scalar($item['id'])) {
        $supports[] = (string) $item['id'];
      }
    }

    $organisation = is_array($publiccode['organisation'] ?? NULL) ? $publiccode['organisation'] : [];
    return [
      'organisation' => [
        'uri' => isset($organisation['uri']) && is_scalar($organisation['uri']) ? (string) $organisation['uri'] : NULL,
        'name' => isset($organisation['name']) && is_scalar($organisation['name']) ? (string) $organisation['name'] : NULL,
      ],
      'is_based_on' => array_values(array_filter(array_map(
        static fn(mixed $url): ?string => is_scalar($url) && $url !== '' ? (string) $url : NULL,
        $isBasedOn,
      ))),
      'depends_on' => $dependsOn,
      'supports' => $supports,
    ];
  }

  /**
   * Returns the language keys of the description section.
   *
   * @return list<string>
   *   Language codes for which the publisher wrote a description.
   */
  public function descriptionLanguages(array $publiccode): array {
    $description = $publiccode['description'] ?? [];
    return is_array($description) ? array_map('strval', array_keys($description)) : [];
  }

  /**
   * Removes the value at a path; '*' walks every element of a list.
   */
  private function unsetPath(array &$data, array $path): void {
    $key = array_shift($path);
    if ($key === '*') {
      foreach ($data as &$item) {
        if (is_array($item)) {
          $this->unsetPath($item, $path);
        }
      }
      unset($item);
      return;
    }
    if (!array_key_exists($key, $data)) {
      return;
    }
    if ($path === []) {
      unset($data[$key]);
      return;
    }
    if (is_array($data[$key])) {
      $this->unsetPath($data[$key], $path);
    }
  }

  /**
   * Converts parsed dates back to strings, recursively.
   */
  private function normaliseDates(array $data): array {
    foreach ($data as $key => $value) {
      if ($value instanceof \DateTimeInterface) {
        $data[$key] = $value->format('H:i:s') === '00:00:00' ? $value->format('Y-m-d') : $value->format(\DATE_ATOM);
      }
      elseif (is_array($value)) {
        $data[$key] = $this->normaliseDates($value);
      }
    }
    return $data;
  }

}
