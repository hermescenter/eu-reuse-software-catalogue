#!/usr/bin/env bash
# Extract the catalogue part of opensource1st (with history) into a branch of this repository.
# Usage: migration/extract.sh [SOURCE] [WORKDIR]   (default SOURCE: /home/ubuntu/progetti/opensource-1st)
# Never touches SOURCE: it clones it (git clone --no-local) and rewrites the clone.
# Result: branch `import/opensource1st` in this repo, ready for
#   git merge --allow-unrelated-histories import/opensource1st
set -euo pipefail
HERE=$(cd "$(dirname "$0")/.." && pwd)
SRC=${1:-/home/ubuntu/progetti/opensource-1st}
WORK=${2:-$(mktemp -d)}
export PATH="$HOME/.local/bin:$PATH"
command -v git-filter-repo >/dev/null || { echo "git-filter-repo missing (see migration/PLAN.md)"; exit 1; }
if [ -n "$(git -C "$SRC" status --porcelain -- $(grep -v '^#' "$HERE/migration/paths.txt" | grep . ))" ]; then
  echo "WARNING: $SRC has uncommitted changes in the paths to move (agents still running?):"
  git -C "$SRC" status --short -- $(grep -v '^#' "$HERE/migration/paths.txt" | grep .)
  [ "${FORCE:-0}" = 1 ] || { echo "abort (FORCE=1 to extract anyway, for a dry run)"; exit 2; }
fi
SRC_HEAD=$(git -C "$SRC" rev-parse HEAD)
rm -rf "$WORK/os1st"
git clone -q --no-local --single-branch --branch main "$SRC" "$WORK/os1st"
cd "$WORK/os1st"
grep -v '^#' "$HERE/migration/paths.txt" | grep . > "$WORK/paths.clean"
git filter-repo --force --paths-from-file "$WORK/paths.clean" \
  --commit-callback '
import re
# "#9" in old messages means an opensource1st issue: make the reference absolute so it does not
# point to an unrelated issue of this repository; record the original commit for traceability.
m = re.sub(rb"(?<![\w/])#(\d+)\b", rb"hermescenter/opensource1st#\1", commit.message)
if b"Imported-From:" not in m:
    m = m.rstrip(b"\n") + b"\n\nImported-From: hermescenter/opensource1st@" + commit.original_id + b"\n"
commit.message = m
'
echo "source HEAD: $SRC_HEAD"
echo "commits kept: $(git rev-list --count HEAD)   files: $(git ls-files | wc -l)   pack: $(git count-objects -vH | awk '/size-pack/{print $2,$3}')"
git -C "$HERE" fetch -q "$WORK/os1st" "main:import/opensource1st" --force
echo "branch import/opensource1st updated in $HERE (from $SRC_HEAD)"
