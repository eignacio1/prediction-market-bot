#!/bin/bash
# usage: boxtask.sh <task> <note>  -> files a request, waits for its result, prints it (head)
set -e
cd /home/claude/prediction-market-bot
T=$1; N=$2; S=$(date -u +%Y%m%dT%H%M%SZ)_$T
for a in 1 2 3; do
  git fetch -q --depth 20 origin main && git checkout -q -B sw10-box origin/main
  printf 'task = "%s"\nnote = "%s"\n' "$T" "$N" > 04_EXECUTION/BOX_TASKS/requests/$S.toml
  git add 04_EXECUTION/BOX_TASKS/requests/$S.toml
  git commit -q -m "SW-10 box request: $T

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01MWhC2iFkpsCEmBbq7iannB"
  git -c push.negotiate=true push -q origin HEAD:main && break || sleep 5
done
for i in $(seq 1 40); do
  sleep 20
  if gh api "repos/eignacio1/prediction-market-bot/contents/04_EXECUTION/BOX_TASKS/results/$S.md" --jq .download_url >/dev/null 2>&1; then
    gh api -H "Accept: application/vnd.github.raw" "repos/eignacio1/prediction-market-bot/contents/04_EXECUTION/BOX_TASKS/results/$S.md" > /tmp/$S.md
    echo "RESULT $S"; exit 0
  fi
done
echo "NO RESULT after ~13 min: $S"; exit 2
