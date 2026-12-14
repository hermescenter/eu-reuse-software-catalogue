<?php

// PROPOSAL — not submitted, not tested against a running Joinup instance.

declare(strict_types=1);

namespace Drupal\eu_oss_export\Controller;

use Drupal\Component\Datetime\TimeInterface;
use Drupal\Core\Cache\CacheableJsonResponse;
use Drupal\Core\Cache\CacheableMetadata;
use Drupal\Core\Cache\CacheableResponse;
use Drupal\Core\Cache\CacheableResponseInterface;
use Drupal\Core\Controller\ControllerBase;
use Drupal\Core\Entity\Query\QueryInterface;
use Drupal\Core\Url;
use Drupal\eu_oss_catalogue\Entity\OssSolutionInterface;
use Drupal\eu_oss_export\AdmsApJsonLd;
use Drupal\eu_oss_export\ChangeLogInterface;
use Drupal\eu_oss_export\CsvWriter;
use Drupal\eu_oss_export\SolutionNormalizer;
use Symfony\Component\DependencyInjection\ContainerInterface;
use Symfony\Component\HttpFoundation\JsonResponse;
use Symfony\Component\HttpFoundation\Request;
use Symfony\Component\HttpFoundation\Response;

/**
 * Read-only export endpoints for EU OSS solutions.
 *
 * - GET /api/eu-oss/v1/solutions          paged list (json, csv, jsonld)
 * - GET /api/eu-oss/v1/solutions/{nid}    one record (json, jsonld)
 * - GET /api/eu-oss/v1/changes?since=     change feed with tombstones
 *
 * Responses carry Drupal cacheability metadata (bundle list tag
 * node_list:oss_solution, url.query_args and user.permissions contexts) so
 * that Drupal's page cache and dynamic page cache can serve repeated
 * harvests without touching the database, plus Cache-Control, ETag and
 * Last-Modified headers for HTTP caches in front of the site.
 */
final class ExportController extends ControllerBase {

  private const string JSON_TYPE = 'application/json';
  private const string JSONLD_TYPE = 'application/ld+json';
  private const string CSV_TYPE = 'text/csv; charset=utf-8';

  /**
   * ISO 8601 date or date-time (RFC 3339 profile, offset optional).
   */
  private const string ISO_8601 = '/^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}(:\d{2}(\.\d+)?)?(Z|[+-]\d{2}:?\d{2})?)?$/';

  public function __construct(
    private readonly SolutionNormalizer $normalizer,
    private readonly AdmsApJsonLd $admsAp,
    private readonly CsvWriter $csv,
    private readonly ChangeLogInterface $changeLog,
    private readonly TimeInterface $time,
  ) {}

  /**
   * {@inheritdoc}
   */
  public static function create(ContainerInterface $container): static {
    return new static(
      $container->get('eu_oss_export.solution_normalizer'),
      $container->get('eu_oss_export.adms_ap'),
      $container->get('eu_oss_export.csv'),
      $container->get('eu_oss_export.change_log'),
      $container->get('datetime.time'),
    );
  }

  /**
   * GET /api/eu-oss/v1/solutions.
   */
  public function solutions(Request $request): Response {
    $settings = $this->config('eu_oss_export.settings');
    $cache = $this->baseCacheability()->addCacheTags(['node_list:oss_solution']);

    $errors = [];
    $format = $this->choice($request, 'format', ['json', 'csv', 'jsonld'], 'json', $errors);
    $page = $this->integer($request, 'page', 0, 0, PHP_INT_MAX, $errors);
    $perPage = $this->integer($request, 'per_page', (int) $settings->get('default_per_page'), 1, (int) $settings->get('max_per_page'), $errors);
    $includeArchived = $this->choice($request, 'include_archived', ['0', '1'], '0', $errors) === '1';
    $updatedSince = $this->timestamp($request, 'updated_since', $errors);
    $source = $request->query->get('source');
    if ($source !== NULL && (!is_string($source) || !preg_match('/^[a-z0-9_:]+$/', $source) || !$this->normalizer->providerExists($source))) {
      $errors['source'] = 'Unknown provider plugin ID.';
    }
    $cursor = $this->cursor($request, $errors);
    if ($errors) {
      return $this->problem(400, 'Invalid query parameters', $errors, $cache);
    }

    $query = $this->baseQuery($includeArchived);
    if ($updatedSince !== NULL) {
      $query->condition('changed', $updatedSince, '>=');
    }
    if ($source !== NULL) {
      $query->condition('oss_source', $source);
    }
    $total = (int) (clone $query)->count()->execute();

    if ($cursor !== NULL) {
      // Keyset paging: stable while the catalogue changes underneath.
      [$cursorChanged, $cursorNid] = $cursor;
      $query->condition($query->orConditionGroup()
        ->condition('changed', $cursorChanged, '>')
        ->condition($query->andConditionGroup()
          ->condition('changed', $cursorChanged)
          ->condition('nid', $cursorNid, '>')));
      $query->range(0, $perPage);
    }
    else {
      $query->range($page * $perPage, $perPage);
    }
    $ids = $query->sort('changed')->sort('nid')->execute();

    [$records, $lastModified, $last] = $this->loadRecords(array_values($ids), $includeArchived, $cache);

    $links = $this->links($request, $page, $perPage, $total, $cursor !== NULL, $last, count($ids) === $perPage, $cache);
    $meta = [
      'total' => $total,
      'page' => $cursor === NULL ? $page : NULL,
      'per_page' => $perPage,
      'count' => count($records),
      'sort' => 'changed,id',
      'next_cursor' => $last !== NULL && count($ids) === $perPage ? $last : NULL,
    ];

    $response = match ($format) {
      'csv' => $this->csvResponse($records, $links, $total),
      'jsonld' => $this->jsonResponse($this->admsAp->document($records, $meta + ['links' => $links]), self::JSONLD_TYPE),
      default => $this->jsonResponse(['meta' => $meta, 'links' => $links, 'data' => $records], self::JSON_TYPE),
    };
    return $this->finish($response, $cache, $lastModified, (int) $settings->get('max_age'));
  }

  /**
   * GET /api/eu-oss/v1/solutions/{nid}.
   */
  public function solution(Request $request, string $nid): Response {
    $settings = $this->config('eu_oss_export.settings');
    $cache = $this->baseCacheability();
    $errors = [];
    $format = $this->choice($request, 'format', ['json', 'jsonld'], 'json', $errors);
    $include = $this->choice($request, 'include', ['', 'publiccode'], '', $errors);
    if ($errors) {
      return $this->problem(400, 'Invalid query parameters', $errors, $cache);
    }

    $node = $this->entityTypeManager()->getStorage('node')->load((int) $nid);
    if (!$node instanceof OssSolutionInterface || $node->bundle() !== 'oss_solution') {
      // Deleted solution: answer with its tombstone.
      $cache->addCacheTags([ChangeLogInterface::CACHE_TAG, 'node_list:oss_solution']);
      if ($tombstone = $this->changeLog->getTombstone((int) $nid)) {
        return $this->finish($this->jsonResponse([
          'id' => $tombstone['nid'],
          'uuid' => $tombstone['uuid'],
          'deleted' => $this->normalizer->iso($tombstone['created']),
          'repository' => ['url' => $tombstone['repository'] ?: NULL],
        ], self::JSON_TYPE, 410), $cache, $tombstone['created'], (int) $settings->get('max_age'));
      }
      return $this->problem(404, 'No EU OSS solution with this ID', [], $cache);
    }

    $access = $node->access('view', NULL, TRUE);
    $cache->addCacheableDependency($access)->addCacheableDependency($node);
    if (!$access->isAllowed()) {
      if ($node->isArchived() && $settings->get('archived_stubs')) {
        // 410: the solution is no longer listed; identifiers stay resolvable.
        $stub = $this->normalizer->stub($node, $cache);
        return $this->finish($this->jsonResponse($stub, self::JSON_TYPE, 410), $cache, (int) $node->getChangedTime(), (int) $settings->get('max_age'));
      }
      // Same answer as for a missing node: do not reveal unpublished content.
      return $this->problem(404, 'No EU OSS solution with this ID', [], $cache);
    }

    $includePubliccode = $include === 'publiccode' && $settings->get('expose_publiccode');
    $record = $this->normalizer->normalize($node, $cache, TRUE, $includePubliccode);
    $response = $format === 'jsonld'
      ? $this->jsonResponse($this->admsAp->document([$record]), self::JSONLD_TYPE)
      : $this->jsonResponse($record, self::JSON_TYPE);
    return $this->finish($response, $cache, (int) $node->getChangedTime(), (int) $settings->get('max_age'));
  }

  /**
   * GET /api/eu-oss/v1/changes.
   */
  public function changes(Request $request): Response {
    $settings = $this->config('eu_oss_export.settings');
    $cache = $this->baseCacheability()->addCacheTags([ChangeLogInterface::CACHE_TAG]);
    $errors = [];
    $since = $this->timestamp($request, 'since', $errors);
    if ($since === NULL && !isset($errors['since'])) {
      $errors['since'] = 'Required: ISO 8601 date-time, e.g. 2026-12-01T00:00:00Z.';
    }
    $afterId = $this->integer($request, 'cursor', 0, 0, PHP_INT_MAX, $errors);
    $limit = $this->integer($request, 'limit', (int) $settings->get('max_changes'), 1, (int) $settings->get('max_changes'), $errors);
    if ($errors) {
      return $this->problem(400, 'Invalid query parameters', $errors, $cache);
    }

    $events = $this->changeLog->getEvents($since, $afterId, $limit);
    $data = [];
    $lastModified = NULL;
    foreach ($events as $event) {
      $item = [
        'id' => $event['id'],
        'at' => $this->normalizer->iso($event['created']),
        'event' => $event['event'],
        'solution' => [
          'id' => $event['nid'],
          'uuid' => $event['uuid'],
          'repository' => $event['repository'] ?: NULL,
        ],
        'reason' => $event['reason'] ?: NULL,
      ];
      if ($event['event'] !== ChangeLogInterface::DELETED) {
        $item['solution']['api_url'] = $this->absolute(Url::fromRoute('eu_oss_export.solution', ['nid' => $event['nid']]), $cache);
      }
      $data[] = $item;
      $lastModified = max($lastModified ?? 0, $event['created']);
    }

    $logStart = $this->changeLog->getLogStart();
    $nextCursor = count($events) === $limit ? end($events)['id'] : NULL;
    $meta = [
      'since' => $this->normalizer->iso($since),
      'log_started' => $logStart !== NULL ? $this->normalizer->iso($logStart) : NULL,
      // Events before the module was installed were not logged: use
      // /solutions?updated_since= for a full resync of that period.
      'complete' => $logStart !== NULL && $since >= $logStart,
      'count' => count($data),
      'next_cursor' => $nextCursor,
    ];
    $links = [
      'self' => $this->absolute(Url::fromRoute('eu_oss_export.changes', [], ['query' => $request->query->all()]), $cache),
      'next' => $nextCursor !== NULL
        ? $this->absolute(Url::fromRoute('eu_oss_export.changes', [], ['query' => ['cursor' => $nextCursor] + $request->query->all()]), $cache)
        : NULL,
    ];
    $response = $this->jsonResponse(['meta' => $meta, 'links' => $links, 'data' => $data], self::JSON_TYPE);
    return $this->finish($response, $cache, $lastModified, (int) $settings->get('changes_max_age'));
  }

  /**
   * Base entity query: published oss_solution nodes, one row per node.
   */
  private function baseQuery(bool $includeArchived): QueryInterface {
    $query = $this->entityTypeManager()->getStorage('node')->getQuery()
      // Node grants apply here; hook_node_access() (which hides archived
      // solutions from non-administrators upstream) is applied per record in
      // loadRecords().
      ->accessCheck(TRUE)
      ->condition('type', 'oss_solution')
      ->condition('status', 1)
      ->condition('default_langcode', 1);
    if (!$includeArchived) {
      $query->condition($query->orConditionGroup()
        ->condition('oss_archived', 0)
        ->notExists('oss_archived'));
    }
    return $query;
  }

  /**
   * Loads and normalises nodes in the given order.
   *
   * @param list<int|string> $ids
   *   Node IDs.
   * @param bool $includeArchived
   *   Whether archived solutions may be returned (as stubs if not viewable).
   * @param \Drupal\Core\Cache\CacheableMetadata $cache
   *   Collects cacheability.
   *
   * @return array{0: list<array<string, mixed>>, 1: ?int, 2: ?string}
   *   Records, the largest "changed" timestamp and the cursor of the last one.
   */
  private function loadRecords(array $ids, bool $includeArchived, CacheableMetadata $cache): array {
    $records = [];
    $lastModified = NULL;
    $last = NULL;
    $allowStubs = (bool) $this->config('eu_oss_export.settings')->get('archived_stubs');
    $nodes = $this->entityTypeManager()->getStorage('node')->loadMultiple($ids);
    foreach ($ids as $id) {
      $node = $nodes[$id] ?? NULL;
      if (!$node instanceof OssSolutionInterface) {
        continue;
      }
      $changed = (int) $node->getChangedTime();
      $last = $changed . ':' . $node->id();
      $lastModified = max($lastModified ?? 0, $changed);

      $access = $node->access('view', NULL, TRUE);
      $cache->addCacheableDependency($access);
      if ($access->isAllowed()) {
        $records[] = $this->normalizer->normalize($node, $cache);
      }
      elseif ($includeArchived && $allowStubs && $node->isArchived()) {
        $records[] = $this->normalizer->stub($node, $cache);
      }
    }
    return [$records, $lastModified, $last];
  }

  /**
   * Builds self/first/prev/next links (RFC 8288 relations).
   *
   * @return array<string, ?string>
   *   Absolute URLs.
   */
  private function links(Request $request, int $page, int $perPage, int $total, bool $cursorMode, ?string $last, bool $full, CacheableMetadata $cache): array {
    $query = $request->query->all();
    $url = fn(array $params): string => $this->absolute(Url::fromRoute('eu_oss_export.solutions', [], ['query' => $params]), $cache);
    unset($query['page'], $query['cursor']);

    $links = ['self' => $url($request->query->all())];
    if ($cursorMode) {
      $links['next'] = $full && $last !== NULL ? $url(['cursor' => $last] + $query) : NULL;
      return $links;
    }
    $lastPage = max(0, (int) ceil($total / $perPage) - 1);
    $links['first'] = $url(['page' => 0] + $query);
    $links['prev'] = $page > 0 ? $url(['page' => min($page - 1, $lastPage)] + $query) : NULL;
    $links['next'] = $page < $lastPage ? $url(['page' => $page + 1] + $query) : NULL;
    $links['last'] = $url(['page' => $lastPage] + $query);
    // A cursor link for harvesters that prefer keyset paging.
    $links['next_cursor'] = $full && $last !== NULL ? $url(['cursor' => $last] + $query) : NULL;
    return $links;
  }

  /**
   * Cacheability shared by every response of this controller.
   */
  private function baseCacheability(): CacheableMetadata {
    return (new CacheableMetadata())
      ->addCacheContexts(['url.query_args', 'user.permissions', 'user.roles:anonymous'])
      ->addCacheTags(['config:eu_oss_export.settings']);
  }

  /**
   * Returns an absolute URL string, collecting its cacheability.
   */
  private function absolute(Url $url, CacheableMetadata $cache): string {
    $generated = $url->setAbsolute()->toString(TRUE);
    $cache->addCacheableDependency($generated);
    return $generated->getGeneratedUrl();
  }

  /**
   * Builds a cacheable JSON response.
   */
  private function jsonResponse(array $data, string $contentType, int $status = 200): CacheableJsonResponse {
    $response = new CacheableJsonResponse(NULL, $status, ['Content-Type' => $contentType]);
    $response->setEncodingOptions(JsonResponse::DEFAULT_ENCODING_OPTIONS | JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_PRESERVE_ZERO_FRACTION);
    $response->setData($data);
    return $response;
  }

  /**
   * Builds a cacheable CSV response with paging in Link headers.
   */
  private function csvResponse(array $records, array $links, int $total): CacheableResponse {
    $response = new CacheableResponse($this->csv->write($records), 200, [
      'Content-Type' => self::CSV_TYPE,
      'Content-Disposition' => 'inline; filename="eu-oss-solutions.csv"',
      'X-Total-Count' => (string) $total,
    ]);
    $link = [];
    foreach (['first', 'prev', 'next', 'last'] as $rel) {
      if (!empty($links[$rel])) {
        $link[] = '<' . $links[$rel] . '>; rel="' . $rel . '"';
      }
    }
    if ($link) {
      $response->headers->set('Link', implode(', ', $link));
    }
    return $response;
  }

  /**
   * Builds an RFC 9457 problem response.
   */
  private function problem(int $status, string $title, array $errors, CacheableMetadata $cache): CacheableJsonResponse {
    $response = $this->jsonResponse(['type' => 'about:blank', 'title' => $title, 'status' => $status, 'errors' => $errors], 'application/problem+json', $status);
    $response->addCacheableDependency($cache);
    $response->setPrivate();
    return $response;
  }

  /**
   * Adds cacheability and HTTP caching headers.
   *
   * The controller sets validators but does not answer 304 itself: a 304
   * stored by Drupal's page cache or a proxy under the URL of a 200 would be
   * served to clients without the body. Conditional requests are left to the
   * HTTP caches in front of the application (see README, "Caching").
   */
  private function finish(Response $response, CacheableMetadata $cache, ?int $lastModified, int $maxAge): Response {
    if ($response instanceof CacheableResponseInterface) {
      $response->addCacheableDependency($cache);
    }
    if ($this->currentUser()->isAnonymous()) {
      $response->setPublic();
      $response->setMaxAge($maxAge);
    }
    else {
      // Authenticated responses may contain records hidden from anonymous.
      $response->setPrivate();
      $response->setMaxAge(0);
    }
    $response->setEtag(hash('sha256', (string) $response->getContent()));
    $response->setLastModified(new \DateTimeImmutable('@' . ($lastModified ?? $this->time->getRequestTime())));
    $response->headers->set('X-Robots-Tag', 'noindex');
    return $response;
  }

  /**
   * Reads an enumerated query parameter.
   */
  private function choice(Request $request, string $name, array $allowed, string $default, array &$errors): string {
    $value = $request->query->get($name, $default);
    if (!is_string($value) || !in_array($value, $allowed, TRUE)) {
      $errors[$name] = 'Allowed values: ' . implode(', ', array_map(static fn(string $v): string => $v === '' ? '(empty)' : $v, $allowed)) . '.';
      return $default;
    }
    return $value;
  }

  /**
   * Reads a bounded integer query parameter.
   */
  private function integer(Request $request, string $name, int $default, int $min, int $max, array &$errors): int {
    $value = $request->query->get($name);
    if ($value === NULL || $value === '') {
      return $default;
    }
    if (!is_string($value) || !ctype_digit($value) || (int) $value < $min || (int) $value > $max) {
      $errors[$name] = sprintf('Integer between %d and %d.', $min, $max);
      return $default;
    }
    return (int) $value;
  }

  /**
   * Reads an ISO 8601 date or date-time as a Unix timestamp (UTC default).
   */
  private function timestamp(Request $request, string $name, array &$errors): ?int {
    $value = $request->query->get($name);
    if ($value === NULL || $value === '') {
      return NULL;
    }
    if (!is_string($value) || !preg_match(self::ISO_8601, $value)) {
      $errors[$name] = 'ISO 8601 date or date-time, e.g. 2026-12-01 or 2026-12-01T00:00:00Z.';
      return NULL;
    }
    try {
      return (new \DateTimeImmutable($value, new \DateTimeZone('UTC')))->getTimestamp();
    }
    catch (\Exception) {
      $errors[$name] = 'Invalid date.';
      return NULL;
    }
  }

  /**
   * Reads the keyset cursor "<changed>:<nid>".
   *
   * @return array{0: int, 1: int}|null
   *   The cursor, or NULL when absent.
   */
  private function cursor(Request $request, array &$errors): ?array {
    $value = $request->query->get('cursor');
    if ($value === NULL || $value === '') {
      return NULL;
    }
    if (!is_string($value) || !preg_match('/^(\d+):(\d+)$/', $value, $matches)) {
      $errors['cursor'] = 'Opaque cursor from links.next_cursor.';
      return NULL;
    }
    if ($request->query->has('page')) {
      $errors['page'] = 'Use either page or cursor, not both.';
    }
    return [(int) $matches[1], (int) $matches[2]];
  }

}
