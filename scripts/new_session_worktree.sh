#!/usr/bin/env bash
# ============================================================================
# new_session_worktree.sh — isolated concurrent-session launcher
# Resolves GG-101 / T-259 (shared-working-tree concurrent-session risk).
#
# WHY: Every terminal session previously ran `cd` into the SAME physical git
# working tree on `main`. A git op in one session (stash / reset --hard /
# checkout -- / clean -fd) can touch another session's UNCOMMITTED files.
# SESSION_CLAIMS.md made sessions VISIBLE but did not ISOLATE them.
#
# This creates a dedicated `git worktree` + short-lived branch, checked out
# from a freshly-fetched origin/main. Two sessions launched this way have
# physically separate checkouts — one cannot clobber the other's files.
#
# USAGE:  scripts/new_session_worktree.sh "short-focus-slug"
# EXAMPLE: scripts/new_session_worktree.sh gg095-brier-ladder
# ============================================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(git -C "$SCRIPT_DIR" rev-parse --show-toplevel)"
cd "$REPO_ROOT"

SLUG="${1:-session}"
SLUG="$(printf '%s' "$SLUG" | tr '[:upper:] ' '[:lower:]-' | tr -cd '[:alnum:]-' | cut -c1-40)"
[ -n "$SLUG" ] || SLUG="session"
STAMP="$(date -u +%Y%m%dT%H%M%SZ)"
BRANCH="session/${STAMP}-${SLUG}"

WT_PARENT="$(dirname "$REPO_ROOT")/PM-worktrees"
WT_PATH="${WT_PARENT}/${STAMP}-${SLUG}"

echo "==> Fetching origin/main + sibling session branches (isolation always starts from a fresh base) ..."
# GG-199: a single-branch `fetch origin main` left this worktree's ref namespace
# blind to sibling session/* branches pushed by concurrent sessions (T-478 lost a
# full session to this — see DECISION_LOG.md). Widen to all heads so a new
# worktree can resolve a sibling branch without a manual wide fetch.
git fetch --quiet origin main '+refs/heads/*:refs/remotes/origin/*'

mkdir -p "$WT_PARENT"
echo "==> Creating isolated worktree"
echo "    path   : $WT_PATH"
echo "    branch : $BRANCH  (from origin/main)"
# 2026-12-29 (operator, Mac 98% full): a copy leaves out two old survey folders (about 100 MB) that no test or running job reads.
# A block that needs them:  git sparse-checkout disable
git worktree add --no-checkout -b "$BRANCH" "$WT_PATH" origin/main >/dev/null
git -C "$WT_PATH" sparse-checkout set --no-cone '/*' '!/exp_output/PHASE0_SURVEY/' '!/exp_output/EXP-031-MKT-EFF-SURVEY/'
git -C "$WT_PATH" checkout -q "$BRANCH"

cat <<EOF

✅ Isolated session worktree ready.

  cd "$WT_PATH"

Then, inside it:
  • You are on your own branch  $BRANCH  — a physically separate checkout.
  • Check the ground, get the brief and claim, in one command:
        python3 scripts/session_start.py W<block>      # or: task "<deliverable> FOR <measure>"
  • Commit early and often — do not accumulate large uncommitted state.
  • When done:
        git push -u origin "$BRANCH"     # then fast-forward-merge / PR into main
        scripts/end_session_worktree.sh "$WT_PATH"

Concurrent sessions launched this way CANNOT stash/reset/clobber each other.
(GG-101 / T-259)
EOF
