<?php

// PROPOSAL — not submitted, not tested against a running Joinup instance.

declare(strict_types=1);

namespace Drupal\eu_oss_export;

/**
 * Flattens export records into CSV (RFC 4180, UTF-8, header row).
 *
 * Lists are joined with " | ". Cells that a spreadsheet would read as a
 * formula are prefixed with an apostrophe (CSV injection guard).
 */
final class CsvWriter {

  /**
   * Column name => callable extracting the cell from a record.
   *
   * @return array<string, callable(array): (string|int|float|bool|null)>
   *   The columns.
   */
  private function columns(): array {
    $join = static fn(?array $values): string => implode(' | ', array_map('strval', $values ?? []));
    return [
      'id' => static fn(array $r) => $r['id'],
      'uuid' => static fn(array $r) => $r['uuid'],
      'name' => static fn(array $r) => $r['name'] ?? NULL,
      'url' => static fn(array $r) => $r['url'] ?? NULL,
      'canonical' => static fn(array $r) => $r['canonical'] ?? NULL,
      'repository_url' => static fn(array $r) => $r['repository']['url'] ?? NULL,
      'hosting_platform' => static fn(array $r) => $r['repository']['hosting_platform'] ?? NULL,
      'sources' => static fn(array $r) => $join(array_column($r['sources'] ?? [], 'provider')),
      'source_entry_ids' => static fn(array $r) => $join(array_map(
        static fn(array $s): string => $s['provider'] . '=' . ($s['entry_id'] ?? ''),
        array_filter($r['sources'] ?? [], static fn(array $s): bool => !empty($s['entry_id'])),
      )),
      'license' => static fn(array $r) => $r['license'] ?? NULL,
      'categories' => static fn(array $r) => $join($r['categories'] ?? []),
      'development_status' => static fn(array $r) => $r['development_status'] ?? NULL,
      'software_type' => static fn(array $r) => $r['software_type'] ?? NULL,
      'platforms' => static fn(array $r) => $join($r['platforms'] ?? []),
      'available_languages' => static fn(array $r) => $join($r['available_languages'] ?? []),
      'software_version' => static fn(array $r) => $r['software_version'] ?? NULL,
      'release_date' => static fn(array $r) => $r['release_date'] ?? NULL,
      'publiccode_version' => static fn(array $r) => $r['publiccode']['version'] ?? NULL,
      'validation_status' => static fn(array $r) => $r['publiccode']['validation_status'] ?? NULL,
      'organisation_uri' => static fn(array $r) => $r['relations']['organisation']['uri'] ?? NULL,
      'is_based_on' => static fn(array $r) => $join($r['relations']['is_based_on'] ?? []),
      'short_description' => static fn(array $r) => $r['descriptions'][$r['langcode'] ?? '']['short'] ?? NULL,
      'archived' => static fn(array $r) => !empty($r['archived']) ? 1 : 0,
      'stub' => static fn(array $r) => !empty($r['stub']) ? 1 : 0,
      'created' => static fn(array $r) => $r['created'] ?? NULL,
      'changed' => static fn(array $r) => $r['changed'] ?? NULL,
    ];
  }

  /**
   * Returns the CSV text for the records.
   *
   * @param list<array<string, mixed>> $records
   *   Records from SolutionNormalizer.
   */
  public function write(array $records): string {
    $columns = $this->columns();
    $handle = fopen('php://temp', 'r+');
    fputcsv($handle, array_keys($columns), ',', '"', '', "\r\n");
    foreach ($records as $record) {
      $row = [];
      foreach ($columns as $extract) {
        $row[] = $this->cell($extract($record));
      }
      fputcsv($handle, $row, ',', '"', '', "\r\n");
    }
    rewind($handle);
    $csv = (string) stream_get_contents($handle);
    fclose($handle);
    return $csv;
  }

  /**
   * Converts a value to a safe cell.
   */
  private function cell(string|int|float|bool|null $value): string {
    if ($value === NULL) {
      return '';
    }
    $value = is_bool($value) ? ($value ? '1' : '0') : (string) $value;
    if ($value !== '' && in_array($value[0], ['=', '+', '-', '@', "\t", "\r"], TRUE) && !is_numeric($value)) {
      $value = "'" . $value;
    }
    return $value;
  }

}
