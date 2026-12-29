"""One night's saved NBA prop quotes: the answer at the ask, and the answer when the choice may wait. Offline, no order. Writes slate.json."""
import gzip
import json
import os
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parents[1] / "src"), str(HERE.parent)]

from _fence import safe_out  # noqa: E402
from prediction_market_bot.board_draws import challenger as C, legs as L  # noqa: E402
from prediction_market_bot.decision_trees.arm_costs import resting as R  # noqa: E402

d = json.load(gzip.open(HERE.parent / "nba_props_tree_182" / "quotes.json.gz"))   # ledger-read-ok: a committed quote file
rows = [dict(zip(d["columns"], r)) for r in d["rows"]]
night = max(r["date"] for r in rows if r["bid30"] is not None and r["season_type"] == "regular-season")
os.environ[C.PLAYERS_SWITCH] = "on"
out, n = [], Counter()
for r in rows:
    leg = L.parse_ticker(r["ticker"]) if r["date"] == night else None
    bid, ask = r["bid240"], r["ask240"]
    if leg is None or leg.kind != "player" or bid is None or ask is None:
        continue
    market = f"NBA_PLAYER_{r['stat'].upper()}"
    row = {"yes_bid": bid, "yes_ask": ask, "band": "T2", "horizon_hours_to_start": 4.0, "market_type": market}
    os.environ.pop(R.SWITCH, None)
    at_ask = R.with_rest(C.prop_decision(row, leg, None), "NBA", market, "T2", bid, ask)
    os.environ[R.SWITCH] = "on"
    waits = R.with_rest(C.prop_decision(row, leg, None), "NBA", market, "T2", bid, ask)
    n["markets"] += 1
    n[f"{r['stat']}:markets"] += 1
    n[f"{r['stat']}:rests"] += "resting" in waits
    n["rests"] += "resting" in waits
    out.append({"ticker": r["ticker"], "cell": market, "yes_bid": bid, "yes_ask": ask, "at_ask": at_ask.get("arm"), "may_wait": waits.get("resting")})
json.dump({"night": night, "counts": dict(n), "rows": out}, open(safe_out(HERE / "slate.json"), "w"), indent=1)
print(night, dict(n))
for x in [x for x in out if x["may_wait"]][:6]:
    print(json.dumps(x))
