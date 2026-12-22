#!/bin/sh
# W167.4: ``sh 12_EXPLORATORY/board_anchor/run_w167_4.sh nfl|nba|nhl`` from the repo root. Engine anchored vs the anchored generic vs the mid,
# moneyline held out, spread / puck line sealed from 2026-12-14 (H-POOLED-1). Resumable (rows cache). Coverage files come from coverage.py --hi.
set -e
S="$1"; O=12_EXPLORATORY/board_anchor/w167_4_out
COV=$O/coverage_nba_nfl.json; [ "$S" = nhl ] && COV=$O/coverage_nhl.json
ACCEPT_RSS_LIMIT_MB=6000 PYTHONPATH=src:.:scripts exec python3 -u 12_EXPLORATORY/board_anchor/acceptance.py exp_output/PRICE_ARCHIVE $COV \
  --out $O/result_$S.json --cache $O/settle_$S.json --rows-cache $O/rows_$S.jsonl --draws engine --sport $S --alt standin \
  --spread-cap 2026-12-14T00:00:00Z --ml-holdout
