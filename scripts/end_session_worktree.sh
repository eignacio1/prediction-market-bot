#!/usr/bin/env bash
# ============================================================================
# end_session_worktree.sh — retire an isolated session worktree (GG-101/T-259)
# Refuses to remove a worktree that still has uncommitted work, so isolation
# never becomes silent loss at teardown.
#
# USAGE:  scripts/end_session_worktree.sh <worktree-path>
# ============================================================================
set -euo pipefail

WT="${1:-}"
[ -n "$WT" ] || { echo "usage: end_session_worktree.sh <worktree-path>" >&2; exit 2; }

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel)"
cd "$REPO_ROOT"

if [ ! -d "$WT" ]; then
  echo "⚠️  No such worktree path: $WT" >&2; exit 1
fi
if [ -n "$(git -C "$WT" status --porcelain)" ]; then
  echo "⚠️  $WT has uncommitted changes — commit & push before removing:" >&2
  git -C "$WT" status --short >&2
  exit 1
fi

# A copy made since 2026-12-29 is saved first (files git does not hold, unpushed commits), then removed: scripts/copies.py.
if [ -f "$(git -C "$WT" rev-parse --path-format=absolute --git-dir)/pm_copy.json" ]; then
  exec python3 "$SCRIPT_DIR/copies.py" retire "$WT"
fi

# git removes ignored files without a word, so data left in a copy must stop the removal here (2026-12-29).
LEFT="$(git -C "$WT" status --porcelain --ignored | grep '^!!' | grep -vE '(__pycache__|\.pytest_cache|\.ruff_cache|\.mypy_cache|\.DS_Store)/?$' || true)"
if [ -n "$LEFT" ]; then
  echo "STOP: $WT holds ignored files that exist nowhere in git; copy them out first:" >&2
  echo "$LEFT" >&2
  exit 1
fi
SHA="$(git -C "$WT" rev-parse HEAD)"
git fetch --quiet origin '+refs/heads/*:refs/remotes/origin/*'
if [ -z "$(git branch -r --contains "$SHA" 2>/dev/null)" ]; then
  echo "STOP: $WT's last commit $SHA is not on GitHub; push it first" >&2
  exit 1
fi

BRANCH="$(git -C "$WT" rev-parse --abbrev-ref HEAD)"
git worktree remove "$WT"
echo "✅ Removed worktree: $WT"
echo "   Branch '$BRANCH' retained. After it is merged to main, delete it with:"
echo "     git branch -d $BRANCH  &&  git push origin --delete $BRANCH"
