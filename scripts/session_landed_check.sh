#!/usr/bin/env bash
# ============================================================================
# session_landed_check.sh — W146.4 / GG-2054: a session's commits must be on origin/main before its handoff is written.
#
# WHY: W139.2 and W142.5 were committed on a stale Mac checkout, wrote handoffs and closure rows, and never reached main. The
# handoff said "done"; origin/main said nothing. The real failure is "committed but not landed", so the handoff is gated on it.
#
# Checks `git branch -r --contains HEAD` lists origin/main (HEAD is an ancestor of, or equal to, origin/main), else that this
# repo's squash/rebase merge of it is on main (git cherry, or a merged PR with this exact head), and prints the commits not there. Exit 0 = landed; exit 1 = REFUSED. Read-only apart from `git fetch origin main`.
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

# This repo squash-merges PRs, so a landed branch's HEAD is usually NOT an ancestor of origin/main. Two further proofs, both exact:
#  (1) `git cherry`: every commit here has a patch-equivalent on origin/main (rebase merge, or a one-commit squash);
#  (2) a MERGED PR whose head commit is exactly this HEAD (any squash), asked of GitHub when `gh` is available.
if [ -z "$(git cherry origin/main HEAD 2>/dev/null | grep '^+')" ] && [ -n "$(git cherry origin/main HEAD 2>/dev/null)" ]; then
  echo "OK  every commit on $(git rev-parse --abbrev-ref HEAD) has a patch-equivalent on origin/main (rebase / one-commit squash merge).${FETCH_NOTE}"
  exit 0
fi
if command -v gh >/dev/null 2>&1; then
  MERGED_AT="$(gh pr list --head "$(git rev-parse --abbrev-ref HEAD)" --state merged --json headRefOid,mergedAt \
      --jq ".[] | select(.headRefOid==\"$(git rev-parse HEAD)\") | .mergedAt" 2>/dev/null | head -1)"
  if [ -n "$MERGED_AT" ]; then
    echo "OK  a PR with head $(git rev-parse --short HEAD) was merged at $MERGED_AT (squash merge).${FETCH_NOTE}"
    exit 0
  fi
fi

# (3) HANDED OFF (operator 2026-12-18 09:16 PT: terminals never wait on CI). The commits are on origin in an OPEN PR whose head is exactly
#     this HEAD, and scripts/prepush_check.py came back CLEAN for this HEAD (it writes <git-dir>/prepush_clean). The window merges on green.
#     This still refuses the GG-2054 failure (work that never reached origin): the PR must exist and carry this exact commit.
HEAD_SHA="$(git rev-parse HEAD)"
PREPUSH_FILE="$(git rev-parse --git-dir)/prepush_clean"
if [ -f "$PREPUSH_FILE" ] && [ "$(cat "$PREPUSH_FILE")" = "$HEAD_SHA" ] && command -v gh >/dev/null 2>&1; then
  OPEN_PR="$(gh pr list --head "$(git rev-parse --abbrev-ref HEAD)" --state open --json number,headRefOid \
      --jq ".[] | select(.headRefOid==\"$HEAD_SHA\") | .number" 2>/dev/null | head -1)"
  if [ -n "$OPEN_PR" ]; then
    echo "OK  HANDED OFF: PR #$OPEN_PR is open at $(git rev-parse --short HEAD) and prepush_check was CLEAN at this commit. Do NOT wait on CI; the window merges on green.${FETCH_NOTE}"
    exit 0
  fi
fi

N="$(git rev-list --count origin/main..HEAD 2>/dev/null || echo '?')"
echo "REFUSED: $N commit(s) on $(git rev-parse --abbrev-ref HEAD) are not on origin/main; do not write the handoff yet.${FETCH_NOTE}"
git --no-pager log --oneline origin/main..HEAD 2>/dev/null | head -10
echo "Land them first (fast-forward per session-end Step 8), or hand them off: run scripts/prepush_check.py (CLEAN), push ONCE, open the PR, re-run this check. Never wait on CI."
if [ "${PM_SESSION_END_ALLOW_UNLANDED:-0}" = "1" ]; then
  echo "!! OVERRIDE PM_SESSION_END_ALLOW_UNLANDED=1: continuing with UNLANDED commits. The handoff MUST say so on its first line."
  exit 0
fi
exit 1
