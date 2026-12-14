<?php

// PROPOSAL — not submitted, not tested against a running Joinup instance.

declare(strict_types=1);

namespace Drupal\eu_oss_export\Hook;

use Drupal\Core\Hook\Attribute\Hook;
use Drupal\eu_oss_catalogue\Entity\OssSolutionInterface;
use Drupal\eu_oss_export\ChangeLogInterface;
use Drupal\node\NodeInterface;

/**
 * Entity hooks feeding the change log.
 */
final class EuOssExportEntityHooks {

  public function __construct(
    private readonly ChangeLogInterface $changeLog,
  ) {}

  /**
   * Implements hook_ENTITY_TYPE_insert() for node entities.
   */
  #[Hook('node_insert')]
  public function nodeInsert(NodeInterface $node): void {
    if ($node instanceof OssSolutionInterface) {
      $this->changeLog->record($node, ChangeLogInterface::CREATED);
    }
  }

  /**
   * Implements hook_ENTITY_TYPE_update() for node entities.
   */
  #[Hook('node_update')]
  public function nodeUpdate(NodeInterface $node): void {
    if (!$node instanceof OssSolutionInterface) {
      return;
    }
    $original = $this->original($node);
    $event = ChangeLogInterface::UPDATED;
    if ($original instanceof OssSolutionInterface) {
      if ($node->isArchived() !== $original->isArchived()) {
        $event = $node->isArchived() ? ChangeLogInterface::ARCHIVED : ChangeLogInterface::UNARCHIVED;
      }
      elseif ($node->isPublished() !== $original->isPublished()) {
        $event = $node->isPublished() ? ChangeLogInterface::PUBLISHED : ChangeLogInterface::UNPUBLISHED;
      }
    }
    $this->changeLog->record($node, $event);
  }

  /**
   * Implements hook_ENTITY_TYPE_delete() for node entities.
   */
  #[Hook('node_delete')]
  public function nodeDelete(NodeInterface $node): void {
    if ($node instanceof OssSolutionInterface) {
      $this->changeLog->record($node, ChangeLogInterface::DELETED);
    }
  }

  /**
   * Returns the unchanged entity, on Drupal 10 and 11.
   */
  private function original(NodeInterface $node): ?NodeInterface {
    // EntityInterface::getOriginal() exists since Drupal 11.2 and replaces the
    // deprecated $entity->original property.
    $original = method_exists($node, 'getOriginal') ? $node->getOriginal() : ($node->original ?? NULL);
    return $original instanceof NodeInterface ? $original : NULL;
  }

}
