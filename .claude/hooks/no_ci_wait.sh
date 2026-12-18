#!/usr/bin/env bash
# PreToolUse(Bash) hook: terminals never sit and wait on CI (operator 2026-12-18 09:16 PT).
# Blocks: gh run watch, gh pr checks, and any sleep/until/while loop that polls check runs or workflow runs.
# Run scripts/prepush_check.py BEFORE the push instead; push once; write the handoff; end. The window merges on green.
cmd=$(python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))' 2>/dev/null)
block() { echo "BLOCKED (no CI waiting, operator 12-18): $1. Run 'python3 scripts/prepush_check.py' before pushing; push ONCE; write the handoff and end. The window merges on green and owns CI-only failures." >&2; exit 2; }
echo "$cmd" | grep -Eq 'gh[[:space:]]+run[[:space:]]+watch' && block "gh run watch"
echo "$cmd" | grep -Eq 'gh[[:space:]]+pr[[:space:]]+checks' && block "gh pr checks"
if echo "$cmd" | grep -Eq '(^|[^a-z_])(sleep|until|while)[[:space:]]'; then
  echo "$cmd" | grep -Eq 'check-runs|check_runs|gh[[:space:]]+run[[:space:]]+(list|view)|statusCheckRollup|/actions/runs|commits/[^ ]*/status' && block "a loop that polls CI"
fi
exit 0
