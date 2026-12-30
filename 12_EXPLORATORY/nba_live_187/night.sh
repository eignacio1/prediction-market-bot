#!/bin/bash
# W187.1 step 4: one night, memory cut off then on, same switches and the same set order; draws and challenger rows compared.
# usage: night.sh N SCRATCH_DIR   (SCRATCH_DIR inside 12_EXPLORATORY for N above 4, e.g. $PWD/_raw/night)
set -e
cd "$(dirname "$0")"
N=$1; S=$2/night$N; rm -rf "$S"; mkdir -p "$S"
PY="/Users/earlignacio/Documents/Claude/Projects/Prediction Markets/.venv311/bin/python3"
export ARROW_DEFAULT_MEMORY_POOL=system PYTHONPATH=../../src:../.. PYTHONHASHSEED=0
export PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on PM_NBA_WHO_PLAYS=on PM_NBA_SEASON_SHIFTS=on PM_NHL_TEAM_FORM=on \
  PM_NFL_PLAYER_USAGE=on PM_NFL_SIM_V4=on PM_NFL_GAME_RATING=1 PM_NBA_NO_REPORT_PRICE=on PM_NBA_TOTAL_V2=on PM_NBA_PACE_FOLLOW=on \
  PM_NBA_TRIES=on PM_NBA_TRIM_CENTRE=on PM_NBA_THREE_FLOOR=on PM_PROP_TIE_TOL=on
if [ "$N" = 4 ]; then
  export TRACE_QUOTES="$PWD/_raw/r1228/quotes" TRACE_GAMES=26DEC28CLEBOS,26DEC28GSWPHX,26DEC28MINDEN,26DEC28NOPTOR
  M="$PWD/_raw/r1228/markets.json"
else
  export TRACE_GAMES=$("$PY" clone_night.py "$N" "$S") TRACE_QUOTES="$S/quotes"; M="$S/markets.json"
fi
for v in full slim; do
  [ $v = slim ] && export PM_BOARD_LOW_MEM=on || unset PM_BOARD_LOW_MEM
  echo "$v produce $(/usr/bin/time -l "$PY" mem_trace.py "$S/$v" quiet 2>&1 | awk '/maximum resident/{printf "%.1f MB", $1/1048576} /"built"/{b=$0} END{print ""}')"
  echo "$v challenge $(/usr/bin/time -l "$PY" ../../scripts/run_board_challenger.py --board --sport nba --draws-root "$S/$v/draws" \
    --quote-root "$TRACE_QUOTES" --out "$S/$v/rows.jsonl" --now 2026-12-28T23:55:00Z --markets "$M" 2>&1 | awk '/maximum resident/{printf "%.1f MB", $1/1048576}')"
done
"$PY" cmp_draws.py "$S/full/draws" "$S/slim/draws"
if cmp -s "$S/full/rows.jsonl" "$S/slim/rows.jsonl"; then echo "ROWS IDENTICAL $(wc -l < "$S/full/rows.jsonl")"; else echo "ROWS DIFFER $(wc -l "$S/full/rows.jsonl" "$S/slim/rows.jsonl")"; fi
