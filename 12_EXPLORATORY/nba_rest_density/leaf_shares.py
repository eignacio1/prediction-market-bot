"""W141.3: leaf shares of S6 (rest@side, density@total) over the vendored 2026-27 regular-season schedule. Schedule only: no outcome,
price or row is read. Run: PYTHONPATH=src python3 12_EXPLORATORY/nba_rest_density/leaf_shares.py"""
import json
from collections import Counter
from datetime import timezone

from prediction_market_bot.c1_signal_ingestion import nba_static_schedule as ss
from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code
from prediction_market_bot.decision_trees.filters import nba_depth as nd

d = ss.load()
games = d["games"]
c_rest, c_dens, c_joint = Counter(), Counter(), Counter()
for date_et, home, away, tip in games:
    ts = ss._utc(tip) - nd.timedelta(hours=1)          # a pre-tip row for this game
    leaves = nd.rest_leaves(kalshi_code(home), kalshi_code(away), ts)
    c_rest[leaves["rest@side"]] += 1
    c_dens[leaves["density@total"]] += 1
n = len(games)
print(json.dumps({"games": n, "snapshot_utc": d["snapshot_utc"],
                  "rest@side": {k: [v, round(v / n, 4)] for k, v in sorted(c_rest.items())},
                  "density@total": {k: [v, round(v / n, 4)] for k, v in sorted(c_dens.items())}}, indent=1))
