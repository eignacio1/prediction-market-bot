#!/usr/bin/env bash
# PreToolUse(Bash) hook: terminals never sit and wait on CI (operator 2026-12-18 09:16 PT).
# Blocks: gh run watch, gh pr checks, and any sleep/until/while loop that polls check runs or workflow runs.
# Run scripts/prepush_check.py BEFORE the push instead; push once; write the handoff; end. The window merges on green.
# Also (operator 2026-12-29 21:26 PT, "so it stops dicking around for an hour"): tests run in the foreground, never in a background shell or a monitor.
input=$(cat)
cmd=$(printf '%s' "$input" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("tool_input",{}).get("command",""))' 2>/dev/null)
away=$(printf '%s' "$input" | python3 -c 'import json,sys; d=json.load(sys.stdin); print("yes" if d.get("tool_name")=="Monitor" or d.get("tool_input",{}).get("run_in_background") is True else "no")' 2>/dev/null)
block() { echo "BLOCKED (no CI waiting, operator 12-18): $1. Run 'python3 scripts/prepush_check.py' before pushing; push ONCE; write the handoff and end. The window merges on green and owns CI-only failures." >&2; exit 2; }
echo "$cmd" | grep -Eq 'gh[[:space:]]+run[[:space:]]+watch' && block "gh run watch"
echo "$cmd" | grep -Eq 'gh[[:space:]]+pr[[:space:]]+checks' && block "gh pr checks"
if echo "$cmd" | grep -Eq '(^|[^a-z_])(sleep|until|while)[[:space:]]'; then
  echo "$cmd" | grep -Eq 'check-runs|check_runs|gh[[:space:]]+run[[:space:]]+(list|view)|statusCheckRollup|/actions/runs|commits/[^ ]*/status' && block "a loop that polls CI"
fi
if [ "$away" = "yes" ] && echo "$cmd" | grep -Eq '(^|[;&|(]|[[:space:]])(python3?[[:space:]]+-m[[:space:]]+)?pytest([[:space:]]|$)|python3?[[:space:]]+[^ ]*prepush_check\.py'; then
  echo "BLOCKED (tests run in the foreground, operator 12-29): run this same command directly, with a 600000 ms timeout. Test only the files you changed while you build; run scripts/prepush_check.py once at the end. No monitor, no background shell, no checking back." >&2; exit 2
fi
exit 0
