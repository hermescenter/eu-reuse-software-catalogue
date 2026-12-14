<?php

// PROPOSAL — not submitted, not tested against a running Joinup instance.

declare(strict_types=1);

namespace Drupal\eu_oss_export;

use Drupal\Component\Datetime\TimeInterface;
use Drupal\Core\Cache\CacheTagsInvalidatorInterface;
use Drupal\Core\Database\Connection;
use Drupal\Core\State\StateInterface;
use Drupal\eu_oss_catalogue\Entity\OssSolutionInterface;

/**
 * Database-backed change log for oss_solution nodes.
 *
 * Why a table and not only node revisions: deleting a node also deletes its
 * revisions, so a harvester cannot learn about a deletion from the node
 * tables. The upstream parser deletes and re-creates a solution (same nid and
 * uuid) when the language of its richest description changes
 * (PublicCodeYml::getProcessedSolution()); that pair is folded into a single
 * "updated" event here.
 */
final class ChangeLog implements ChangeLogInterface {

  private const string TABLE = 'eu_oss_export_change';

  public function __construct(
    private readonly Connection $database,
    private readonly TimeInterface $time,
    private readonly StateInterface $state,
    private readonly CacheTagsInvalidatorInterface $cacheTagsInvalidator,
  ) {}

  /**
   * {@inheritdoc}
   */
  public function record(OssSolutionInterface $solution, string $event): void {
    $now = $this->time->getRequestTime();
    $nid = (int) $solution->id();
    $reason = (string) $solution->getRevisionLogMessage();

    if ($event === self::CREATED) {
      // Delete + re-create of the same node in the same request: the upstream
      // language switch. Report it as an update.
      $deleted = $this->database->delete(self::TABLE)
        ->condition('nid', $nid)
        ->condition('event', self::DELETED)
        ->condition('created', $now)
        ->execute();
      if ($deleted > 0) {
        $event = self::UPDATED;
        $reason = 'Re-created by the import (default language changed). ' . $reason;
      }
    }

    $this->database->insert(self::TABLE)
      ->fields([
        'nid' => $nid,
        'uuid' => (string) $solution->uuid(),
        'event' => $event,
        'repository' => mb_substr($this->repository($solution), 0, 2048),
        'revision_id' => $event === self::DELETED ? NULL : (int) $solution->getRevisionId(),
        'reason' => mb_substr($reason, 0, 255),
        'created' => $now,
      ])
      ->execute();

    $this->cacheTagsInvalidator->invalidateTags([self::CACHE_TAG]);
  }

  /**
   * {@inheritdoc}
   */
  public function getEvents(int $since, int $afterId, int $limit): array {
    $rows = $this->database->select(self::TABLE, 'c')
      ->fields('c')
      ->condition('c.created', $since, '>=')
      ->condition('c.id', $afterId, '>')
      ->orderBy('c.id')
      ->range(0, $limit)
      ->execute()
      ->fetchAll(\PDO::FETCH_ASSOC);
    return array_map($this->castRow(...), $rows);
  }

  /**
   * {@inheritdoc}
   */
  public function getTombstone(int $nid): ?array {
    $row = $this->database->select(self::TABLE, 'c')
      ->fields('c')
      ->condition('c.nid', $nid)
      ->orderBy('c.id', 'DESC')
      ->range(0, 1)
      ->execute()
      ->fetchAssoc();
    if (!$row || $row['event'] !== self::DELETED) {
      return NULL;
    }
    return $this->castRow($row);
  }

  /**
   * {@inheritdoc}
   */
  public function getLogStart(): ?int {
    $start = $this->state->get('eu_oss_export.log_started');
    return is_numeric($start) ? (int) $start : NULL;
  }

  /**
   * Returns the repository URL of a solution, or an empty string.
   */
  private function repository(OssSolutionInterface $solution): string {
    if (!$solution->hasField('oss_git_url') || $solution->get('oss_git_url')->isEmpty()) {
      return '';
    }
    return (string) $solution->get('oss_git_url')->first()->get('uri')->getValue();
  }

  /**
   * Casts a database row to the documented types.
   */
  private function castRow(array $row): array {
    return [
      'id' => (int) $row['id'],
      'nid' => (int) $row['nid'],
      'uuid' => (string) $row['uuid'],
      'event' => (string) $row['event'],
      'repository' => (string) $row['repository'],
      'revision_id' => $row['revision_id'] === NULL ? NULL : (int) $row['revision_id'],
      'reason' => (string) $row['reason'],
      'created' => (int) $row['created'],
    ];
  }

}
