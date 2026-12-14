<?php

// PROPOSAL — not submitted, not tested against a running Joinup instance.

declare(strict_types=1);

namespace Drupal\Tests\eu_oss_export\Unit;

use Drupal\eu_oss_export\PubliccodeSanitizer;
use Drupal\Tests\UnitTestCase;
use PHPUnit\Framework\Attributes\CoversClass;
use PHPUnit\Framework\Attributes\Group;

/**
 * Tests that personal contact data never leaves the export.
 */
#[CoversClass(PubliccodeSanitizer::class)]
#[Group('eu_oss_export')]
class PubliccodeSanitizerTest extends UnitTestCase {

  private const string YAML = <<<'YAML'
publiccodeYmlVersion: "0.8.0"
name: Example
url: https://example.org/repo.git
releaseDate: 2026-01-31
isBasedOn: https://example.org/upstream.git
organisation:
  uri: "urn:x-example:pa-0001"
  name: "Example municipality"
supports:
  - id: alias:gdpr
  - id: https://www.w3.org/TR/WCAG21/
dependsOn:
  proprietary:
    - name: Oracle Database
      versionMin: "19"
description:
  it:
    shortDescription: Esempio
  en:
    shortDescription: Example
maintenance:
  type: contract
  contractors:
    - name: Example Coop
      until: 2027-12-31
      email: jane.doe@example.org
      website: https://example.org
  contacts:
    - name: Jane Doe
      email: jane.doe@example.org
      phone: "+390000000"
YAML;

  /**
   * Personal contact data is removed, the rest is kept.
   */
  public function testSanitize(): void {
    $sanitizer = new PubliccodeSanitizer();
    $parsed = $sanitizer->parse(self::YAML);
    $this->assertIsArray($parsed);
    $clean = $sanitizer->sanitize($parsed);

    $this->assertArrayNotHasKey('contacts', $clean['maintenance']);
    $this->assertArrayNotHasKey('email', $clean['maintenance']['contractors'][0]);
    $this->assertSame('Example Coop', $clean['maintenance']['contractors'][0]['name']);
    $this->assertStringNotContainsString('jane.doe', json_encode($clean, JSON_THROW_ON_ERROR));
    // Dates stay dates, not Unix timestamps.
    $this->assertSame('2026-01-31', $clean['releaseDate']);
    $this->assertSame('2027-12-31', $clean['maintenance']['contractors'][0]['until']);
  }

  /**
   * Relations the catalogue drops are extracted.
   */
  public function testRelations(): void {
    $sanitizer = new PubliccodeSanitizer();
    $relations = $sanitizer->relations($sanitizer->parse(self::YAML));
    $this->assertSame('urn:x-example:pa-0001', $relations['organisation']['uri']);
    $this->assertSame(['https://example.org/upstream.git'], $relations['is_based_on']);
    $this->assertSame(['alias:gdpr', 'https://www.w3.org/TR/WCAG21/'], $relations['supports']);
    $this->assertSame('Oracle Database', $relations['depends_on']['proprietary'][0]['name']);
    $this->assertSame(['it', 'en'], $sanitizer->descriptionLanguages($sanitizer->parse(self::YAML)));
  }

  /**
   * Invalid YAML yields NULL instead of an exception.
   */
  public function testInvalidYaml(): void {
    $this->assertNull((new PubliccodeSanitizer())->parse("name: [unclosed"));
    $this->assertNull((new PubliccodeSanitizer())->parse(NULL));
  }

}
