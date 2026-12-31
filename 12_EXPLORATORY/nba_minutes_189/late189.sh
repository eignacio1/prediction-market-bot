#!/bin/bash
# W189.4 step 6, second half: the box's NBA late pass on 12-28, PM_NBA_TEAM_MINUTES off then on. The rule applies only to a side whose
# list names who is out; the morning build (night189.sh) has none, the late pass reads the lineup feed. No network (nonet/).
# usage: after night189.sh 4:  late189.sh      rows and draws under _raw/late/{off,on}
set -e
cd "$(dirname "$0")"
NOW=2026-12-29T01:35:00Z
PY="/Users/earlignacio/Documents/Claude/Projects/Prediction Markets/.venv311/bin/python3"
Q="/Users/earlignacio/Documents/Claude/Projects/PM-worktrees/20261230T164907Z-w187-1-nba-live/12_EXPLORATORY/nba_live_187/_raw/r1228"
export ARROW_DEFAULT_MEMORY_POOL=system PYTHONPATH=$PWD/nonet:../../src:../.. PYTHONHASHSEED=0
export PM_BOARD_CHALLENGER=on PM_BOARD_PROP_SHAPES=on PM_NBA_WHO_PLAYS=on PM_NBA_SEASON_SHIFTS=on PM_NBA_NO_REPORT_PRICE=on \
  PM_NBA_TOTAL_V2=on PM_NBA_PACE_FOLLOW=on PM_NBA_TRIES=on PM_NBA_TRIM_CENTRE=on PM_NBA_THREE_FLOOR=on PM_PROP_TIE_TOL=on \
  PM_BOARD_LOW_MEM=on PM_MUSE_SNAPSHOT_VENDOR=on PM_MUSE_SNAPSHOT_FAMILIES=nba:lineups
rm -rf _raw/late; mkdir -p _raw/late
mb='/maximum resident/{printf "%.1f MB", $1/1048576}'
for v in off on; do
  S=$PWD/_raw/late/$v; mkdir -p "$S"; cp -R "_raw/night4/$v/draws" "$S/draws"
  [ $v = on ] && export PM_NBA_TEAM_MINUTES=on || unset PM_NBA_TEAM_MINUTES
  /usr/bin/time -l "$PY" ../../scripts/run_nba_late_reprice.py --reprice --draws-root "$S/draws" --now $NOW >"$S/reprice.log" 2>&1
  echo "$v reprice $(awk "$mb" "$S/reprice.log")"; grep BOARD_NBA "$S/reprice.log"
  "$PY" ../../scripts/run_board_challenger.py --board --sport nba --draws-root "$S/draws" --quote-root "$Q/quotes" \
    --out "$S/rows.jsonl" --now $NOW --markets "$Q/markets.json" > "$S/challenge.log" 2>&1
  echo "$v rows $(wc -l < "$S/rows.jsonl")"
done
