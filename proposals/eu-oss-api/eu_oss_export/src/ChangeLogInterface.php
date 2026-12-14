<?php

// PROPOSAL — not submitted, not tested against a running Joinup instance.

declare(strict_types=1);

namespace Drupal\eu_oss_export;

use Drupal\eu_oss_catalogue\Entity\OssSolutionInterface;

/**
 * Append-only log of oss_solution changes, including deletions.
 */
interface ChangeLogInterface {

  public const string CREATED = 'created';
  public const string UPDATED = 'updated';
  public const string ARCHIVED = 'archived';
  public const string UNARCHIVED = 'unarchived';
  public const string PUBLISHED = 'published';
  public const string UNPUBLISHED = 'unpublished';
  public const string DELETED = 'deleted';

  /**
   * Cache tag invalidated whenever an event is recorded.
   */
  public const string CACHE_TAG = 'eu_oss_export_change';

  /**
   * Records an event for a solution.
   *
   * @param \Drupal\eu_oss_catalogue\Entity\OssSolutionInterface $solution
   *   The solution, in the state after the operation.
   * @param string $event
   *   One of the event constants of this interface.
   */
  public function record(OssSolutionInterface $solution, string $event): void;

  /**
   * Returns events with an ID above $afterId and a timestamp from $since.
   *
   * @param int $since
   *   Unix timestamp; events older than this are skipped.
   * @param int $afterId
   *   Cursor: only events with a greater ID are returned.
   * @param int $limit
   *   Maximum number of events.
   *
   * @return list<array{id: int, nid: int, uuid: string, event: string, repository: string, revision_id: ?int, reason: string, created: int}>
   *   Events ordered by ID.
   */
  public function getEvents(int $since, int $afterId, int $limit): array;

  /**
   * Returns the latest deletion event of a node, if any.
   *
   * @return array{id: int, nid: int, uuid: string, event: string, repository: string, revision_id: ?int, reason: string, created: int}|null
   *   The tombstone, or NULL.
   */
  public function getTombstone(int $nid): ?array;

  /**
   * Returns the time from which events are logged (module install time).
   */
  public function getLogStart(): ?int;

}
