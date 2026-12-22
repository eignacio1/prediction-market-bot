#!/bin/bash
# W165.4: event listing once, then 5 shards in parallel; 60-minute hard cap on the whole collection (shard budget 3100 s after the listing).
cd "$(dirname "$0")/../.." && export PYTHONPATH=src
python3 -c "
import sys; sys.path.insert(0,'12_EXPLORATORY/nba_props_shape')
import collect as C; from prediction_market_bot.quant import props_candles as PC
print(len(C.event_set(PC.make_fetch(sleep=0.3))),'events')"
for i in 0 1 2 3 4; do python3 12_EXPLORATORY/nba_props_shape/collect.py --shard $i/5 --budget-s 3000 > 12_EXPLORATORY/nba_props_shape/out/log_$i.txt 2>&1 & done
wait
