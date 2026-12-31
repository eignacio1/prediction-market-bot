#!/bin/bash
# W189.4 step 6: the 12-28 slate (N=4) or a cloned N-game night (memory only), bundle on, PM_NBA_TEAM_MINUTES off then on.
# A copy of nba_stars_188/night188.sh (same bundle, the trim on in both arms; its ../nba_stars_188/mem188.py and clone_night.py are run from there).
# usage: night189.sh N      rows and draws under _raw/night<N>/{off,on}
set -e
cd "$(dirname "$0")"
N=$1; S=$PWD/_raw/night$N; rm -rf "$S"; mkdir -p "$S"
PY="/Users/earlignacio/Documents/Claude/Projects/Prediction Markets/.venv311/bin/python3"
S187="/Users/earlignacio/Documents/Claude/Projects/PM-worktrees/20261230T164907Z-w187-1-nba-live/12_EXPLORATORY/nba_live_187/_raw"
export ARROW_DEFAULT_MEMORY_POOL=system PYTHONPATH=$PWD/nonet:../../src:../.. PYTHONHASHSEED=0
export PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on PM_NBA_WHO_PLAYS=on PM_NBA_SEASON_SHIFTS=on PM_NHL_TEAM_FORM=on \
  PM_NFL_PLAYER_USAGE=on PM_NFL_SIM_V4=on PM_NFL_GAME_RATING=1 PM_NBA_NO_REPORT_PRICE=on PM_NBA_TOTAL_V2=on PM_NBA_PACE_FOLLOW=on \
  PM_NBA_TRIES=on PM_NBA_TRIM_CENTRE=on PM_NBA_THREE_FLOOR=on PM_PROP_TIE_TOL=on PM_BOARD_LOW_MEM=on
if [ "$N" = 4 ]; then
  export TRACE_QUOTES="$S187/r1228/quotes" TRACE_GAMES=26DEC28CLEBOS,26DEC28GSWPHX,26DEC28MINDEN,26DEC28NOPTOR
  M="$S187/r1228/markets.json"
else
  export TRACE_GAMES=$("$PY" ../nba_stars_188/clone_night.py "$N" "$S") TRACE_QUOTES="$S/quotes"; M="$S/markets.json"
fi
mb='/maximum resident/{printf "%.1f MB", $1/1048576}'
for v in off on; do
  [ $v = on ] && export PM_NBA_TEAM_MINUTES=on || unset PM_NBA_TEAM_MINUTES
  echo "$v produce $(/usr/bin/time -l "$PY" ../nba_stars_188/mem188.py "$S/$v" quiet 2>&1 | awk "$mb"' /"built"/{b=$0} /Error|Traceback/{print} END{print " " b}')"
  echo "$v challenge $(/usr/bin/time -l "$PY" ../../scripts/run_board_challenger.py --board --sport nba --draws-root "$S/$v/draws" \
    --quote-root "$TRACE_QUOTES" --out "$S/$v/rows.jsonl" --now 2026-12-28T23:55:00Z --markets "$M" 2>&1 | awk "$mb"' /Error|Traceback/{print}')"
  echo "$v rows $(wc -l < "$S/$v/rows.jsonl")"
done
