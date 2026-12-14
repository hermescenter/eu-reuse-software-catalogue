<?php

// PROPOSAL — not submitted, not tested against a running Joinup instance.
// OUTLINE: the module list and setUp() mirror what eu_oss_catalogue needs
// according to its info.yml and config/install; they were not run.

declare(strict_types=1);

namespace Drupal\Tests\eu_oss_export\Kernel;

use Drupal\eu_oss_export\ChangeLogInterface;
use Drupal\KernelTests\KernelTestBase;
use Drupal\node\NodeInterface;
use Drupal\Tests\user\Traits\UserCreationTrait;
use PHPUnit\Framework\Attributes\Group;
use Symfony\Component\HttpFoundation\Request;
use Symfony\Component\HttpFoundation\Response;

/**
 * Tests the export endpoints and the change log.
 */
#[Group('eu_oss_export')]
class ExportApiTest extends KernelTestBase {

  use UserCreationTrait;

  /**
   * {@inheritdoc}
   */
  protected static $modules = [
    'datetime',
    'field',
    'filter',
    'link',
    'markdown_easy',
    'multivalue_form_element',
    'node',
    'options',
    'path_alias',
    'pluginreference',
    'system',
    'taxonomy',
    'text',
    'user',
    'eu_oss_catalogue',
    'eu_oss_export',
  ];

  /**
   * {@inheritdoc}
   */
  protected function setUp(): void {
    parent::setUp();
    $this->installEntitySchema('user');
    $this->installEntitySchema('node');
    $this->installEntitySchema('taxonomy_term');
    $this->installEntitySchema('path_alias');
    $this->installSchema('node', ['node_access']);
    $this->installSchema('eu_oss_export', ['eu_oss_export_change']);
    $this->installConfig(['filter', 'node', 'eu_oss_catalogue', 'eu_oss_export']);
    \Drupal::state()->set('eu_oss_export.log_started', 0);
    // Anonymous-equivalent visitor.
    $this->setUpCurrentUser([], ['access content', 'access eu oss export']);
  }

  /**
   * Paging, filters, archived handling and the change feed.
   */
  public function testSolutionsAndChanges(): void {
    $active = $this->createSolution('Active', 'https://example.org/a/active');
    $archived = $this->createSolution('Archived', 'https://example.org/a/archived');
    $archived->set('oss_archived', 1)->setNewRevision();
    $archived->save();

    // 1. Default list hides archived solutions.
    $body = $this->getJson('/api/eu-oss/v1/solutions?per_page=10');
    $this->assertSame(1, $body['meta']['total']);
    $this->assertSame((int) $active->id(), $body['data'][0]['id']);
    $this->assertSame('https://example.org/a/active', $body['data'][0]['repository']['url']);

    // 2. include_archived=1 returns a stub for a visitor without the
    // "administer eu oss catalogue" permission (hook_node_access upstream).
    $body = $this->getJson('/api/eu-oss/v1/solutions?include_archived=1');
    $stubs = array_filter($body['data'], static fn(array $r): bool => !empty($r['stub']));
    $this->assertCount(1, $stubs);

    // 3. Validation.
    $this->assertSame(400, $this->request('/api/eu-oss/v1/solutions?per_page=501')->getStatusCode());
    $this->assertSame(400, $this->request('/api/eu-oss/v1/solutions?updated_since=yesterday')->getStatusCode());

    // 4. Change feed: created x2, archived x1, then a deletion tombstone.
    $archived->delete();
    $body = $this->getJson('/api/eu-oss/v1/changes?since=1970-01-01T00:00:00Z');
    $this->assertSame(
      [ChangeLogInterface::CREATED, ChangeLogInterface::CREATED, ChangeLogInterface::ARCHIVED, ChangeLogInterface::DELETED],
      array_column($body['data'], 'event'),
    );
    $this->assertSame(410, $this->request('/api/eu-oss/v1/solutions/' . $archived->id())->getStatusCode());

    // 5. CSV and JSON-LD.
    $csv = $this->request('/api/eu-oss/v1/solutions?format=csv');
    $this->assertStringStartsWith('text/csv', (string) $csv->headers->get('Content-Type'));
    $jsonld = $this->getJson('/api/eu-oss/v1/solutions?format=jsonld');
    $this->assertSame('adms:Asset', $jsonld['@graph'][0]['@type']);

    // 6. Cacheability.
    $response = $this->request('/api/eu-oss/v1/solutions');
    $this->assertContains('node_list:oss_solution', $response->getCacheableMetadata()->getCacheTags());
    $this->assertContains('url.query_args', $response->getCacheableMetadata()->getCacheContexts());
    $this->assertNotEmpty($response->getEtag());
  }

  /**
   * Personal data from publiccode.yml is never exported.
   */
  public function testNoPersonalData(): void {
    $solution = $this->createSolution('With contacts', 'https://example.org/a/contacts');
    $solution->set('oss_publiccode_yml_content', "publiccodeYmlVersion: '0.8.0'\nmaintenance:\n  type: internal\n  contacts:\n    - name: Jane Doe\n      email: jane.doe@example.org\n");
    $solution->save();
    $raw = (string) $this->request('/api/eu-oss/v1/solutions/' . $solution->id() . '?include=publiccode')->getContent();
    $this->assertStringNotContainsString('jane.doe', $raw);
    $this->assertStringNotContainsString('Jane Doe', $raw);
  }

  /**
   * Creates a published oss_solution node with the required source field.
   */
  private function createSolution(string $title, string $gitUrl): NodeInterface {
    $node = $this->container->get('entity_type.manager')->getStorage('node')->create([
      'type' => 'oss_solution',
      'title' => $title,
      'status' => 1,
      'oss_git_url' => $gitUrl,
      // Any provider plugin ID defined by eu_oss_catalogue.
      'oss_source' => 'developers_italia',
      'oss_archived' => 0,
    ]);
    $node->save();
    return $node;
  }

  /**
   * Handles a GET request through the kernel.
   */
  private function request(string $uri): Response {
    return $this->container->get('http_kernel')->handle(Request::create($uri));
  }

  /**
   * Handles a GET request and decodes its JSON body.
   */
  private function getJson(string $uri): array {
    $response = $this->request($uri);
    $this->assertSame(200, $response->getStatusCode(), (string) $response->getContent());
    return json_decode((string) $response->getContent(), TRUE, 512, JSON_THROW_ON_ERROR);
  }

}
