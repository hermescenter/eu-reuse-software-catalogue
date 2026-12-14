#!/bin/bash
# Track S finaliser used on 2026-12-13: waits for the slow harvesters and the repository health run,
# rewrites the affected listings from cache, completes the health check for repos added meanwhile,
# rebuilds software/relations/diffs/README and commits mapping/software/** (commit only when something changed).
set -u
SW=/home/ubuntu/progetti/opensource-1st/mapping/software
cd "$SW" || exit 1
log() { echo "$(date '+%F %T') $*"; }
running() { ps -eo args | grep -q "^python3 $1"; }   # exact process match (pgrep -f would also match shells quoting the name)
commit() {
  cd /home/ubuntu/progetti/opensource-1st || return
  git add mapping/software
  if ! git diff --cached --quiet; then
    git commit -q -m "$1

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01D25ELNQSs6EtUTfQ9N6YAS" && git pull -q --rebase --autostash && git push -q origin main && log "pushed: $1"
  fi
  cd "$SW"
}
while running "h_comptoir.py --details" || running "h_opencode_directory.py"; do sleep 60; done
log "openCoDE directory finished"
(cd harvest && python3 h_comptoir.py && python3 h_opencode_directory.py) 2>&1 | grep -E "wrote|Error|Traceback"
python3 build_software.py >/dev/null && commit "Track S: openCoDE directory listing complete; rebuild"
while running "repo_health.py"; do sleep 120; python3 build_software.py >/dev/null 2>&1; [ $(( $(date +%s) / 3600 % 2 )) -eq 0 ] && [ $(( $(date +%s) / 60 % 60 )) -lt 3 ] && commit "Track S: repository health checkpoint"; done
log "health run 1 finished; checking repos added after it started"
python3 repo_health.py > raw/health-run2.log 2>&1
python3 build_software.py >/dev/null && commit "Track S: repository health check complete; rebuild software, relations, diffs, README"
# the EU OSS Catalogue WAF allows about one page per minute: wait for that harvest, then health for its repos, rebuild
while running "h_eu_oss.py"; do sleep 300; done
(cd harvest && python3 h_eu_oss.py) 2>&1 | grep -E "wrote|Error|Traceback"
python3 repo_health.py > raw/health-run3.log 2>&1
python3 build_software.py >/dev/null && commit "Track S: EU OSS Catalogue listings complete; repository health for its repos; rebuild"
log "done"
