#!/usr/bin/env bash
# ============================================================================
# session_landed_check.sh — W146.4 / GG-2054: a session's commits must be on origin/main before its handoff is written.
#
# WHY: W139.2 and W142.5 were committed on a stale Mac checkout, wrote handoffs and closure rows, and never reached main. The
# handoff said "done"; origin/main said nothing. The real failure is "committed but not landed", so the handoff is gated on it.
#
# Checks `git branch -r --contains HEAD` lists origin/main (HEAD is an ancestor of, or equal to, origin/main) and prints the
# commits that are not there. Exit 0 = landed; exit 1 = REFUSED. Read-only apart from `git fetch origin main`.
#
# Fetch failure: refuses (it cannot prove landing), and says so. A stale last-fetched origin/main can only produce a false
# REFUSE, never a false OK. The one override, PM_SESSION_END_ALLOW_UNLANDED=1, prints a loud line so the handoff must say it.
#
# Usage: scripts/session_landed_check.sh [repo-dir]
# ============================================================================
set -uo pipefail
cd "${1:-.}" || { echo "REFUSED: cannot cd to ${1:-.}"; exit 1; }

FETCH_NOTE=""
git fetch --quiet origin main 2>/dev/null || FETCH_NOTE="  (fetch failed: measured against the LAST-FETCHED origin/main; a commit landed since then would show as unlanded)"

if ! git rev-parse --verify --quiet origin/main >/dev/null; then
  echo "REFUSED: no origin/main ref; cannot prove this session's commits landed.${FETCH_NOTE}"
  exit 1
fi

if git branch -r --contains HEAD 2>/dev/null | sed 's/^[* ]*//' | grep -qx 'origin/main'; then
  echo "OK  HEAD $(git rev-parse --short HEAD) is on origin/main — this session's commits have landed.${FETCH_NOTE}"
  exit 0
fi

N="$(git rev-list --count origin/main..HEAD 2>/dev/null || echo '?')"
echo "REFUSED: $N commit(s) on $(git rev-parse --abbrev-ref HEAD) are not on origin/main; do not write the handoff yet.${FETCH_NOTE}"
git --no-pager log --oneline origin/main..HEAD 2>/dev/null | head -10
echo "Land them first (push the branch, merge the PR, or fast-forward per session-end Step 8), then re-run this check."
if [ "${PM_SESSION_END_ALLOW_UNLANDED:-0}" = "1" ]; then
  echo "!! OVERRIDE PM_SESSION_END_ALLOW_UNLANDED=1: continuing with UNLANDED commits. The handoff MUST say so on its first line."
  exit 0
fi
exit 1
