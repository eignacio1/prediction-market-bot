#!/bin/sh
# The NFL passer's one weekly command, run off the box: fetch the free nflverse files, rebuild, promote the ratings file.
#   sh 12_EXPLORATORY/nfl_passer_181/weekly.sh <data_dir>      (data_dir outside git, filled once with the 2016-on history)
set -eu
D=$1
R=https://github.com/nflverse/nflverse-data/releases/download
Y=2026
cd "$(dirname "$0")/../.."
get() { curl -sSfL "$R/$1" -o "$D/$2.part" && mv "$D/$2.part" "$D/$2"; }
for f in pbp/play_by_play_$Y.csv.gz:pbp_$Y.csv.gz injuries/injuries_$Y.csv:injuries_$Y.csv snap_counts/snap_counts_$Y.csv:snap_counts_$Y.csv \
         depth_charts/depth_charts_$Y.csv:depth_charts_$Y.csv players/players.csv:players.csv schedules/games.csv:games.csv \
         stats_team/stats_team_week_$Y.csv:ts/$Y.csv; do
  get "${f%:*}" "${f#*:}"
done
export PYTHONPATH=src
PY=${PYTHON:-python3}
"$PY" -c 'import sys; sys.path.insert(0, "12_EXPLORATORY/nfl_passer_181"); import common as C; from pathlib import Path; C.B.prep(Path(sys.argv[1]))' "$D"
"$PY" 12_EXPLORATORY/nfl_passer_181/weekly.py "$D"
cp 12_EXPLORATORY/nfl_passer_181/nfl_game_ratings.json data/reference/nfl_game_ratings.json
