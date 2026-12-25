# Upstreaming: forks, copies and the reuse re-merging bot (#39)

Public bodies fix and extend open-source software in their forks and copies, and most of that work never reaches the
original project. This folder measures it, so that useful changes can be proposed back upstream and tracked on our side,
on the fork and on the original project. Plan and phases: issue #39 and [docs/ROADMAP.md](../../docs/ROADMAP.md).

## Phase 0: divergence of declared forks (`divergence.py`)

For every fork of the index whose repository is on GitHub (relations of type `fork`, 1,932 repositories on 25/12/2026):

- `GET /repos/{fork}`: upstream (`parent`), default branches, dates, archived;
- `GET /repos/{upstream}/compare/{upstream_branch}...{fork_owner}:{fork_branch}`: commits ahead and behind, and the
  files touched by the commits ahead (up to 300).

Output `divergence.jsonl`, one line per fork: `status` (`ahead`, `behind`, `diverged`, `identical`, `unreadable`,
`not-a-fork-now`, `compare-failed`), `ahead_by`, `behind_by`, `files`, `last_ahead_commit`, `checked`, `method`.
No LLM. Polite: at least 5 s between requests, resumable (forks already read are skipped), run as a supervised user
service with a memory limit that retries at most three times.

## Next phases

1. Undeclared forks and copies: shared history from the local mirror (#35) and `copy-of` relations from the origin stage (#37).
2. What changed: commits ahead classified from the files touched (configuration, branding, translations, fixes, features, security), in code first.
3. Public page and open data per project.
4. One task per candidate change, with draft issues for the fork owner and the upstream project. **Nothing is sent without OK** (AGENTS.md rule 9).
5. The bot opens issues and pull requests itself only with consent rules agreed with maintainers (opt-out, one issue per project).
