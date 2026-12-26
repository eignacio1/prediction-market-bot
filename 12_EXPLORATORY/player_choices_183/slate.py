"""One night's saved NBA prop quotes through ``prop_decision`` with PM_ONE_MACHINE_PLAYERS off and on. Offline, no order. Writes slate.json."""
import gzip
import json
import os
from collections import Counter
from pathlib import Path

from prediction_market_bot.board_draws import challenger as C, legs as L

HERE = Path(__file__).resolve().parent
def safe_out(path):   # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    p = Path(path).resolve()
    if not p.is_relative_to(Path(__file__).resolve().parent):
        raise ValueError(f"write outside this folder: {p}")
    return p


d = json.load(gzip.open(HERE.parent / "nba_props_tree_182" / "quotes.json.gz"))   # ledger-read-ok: a committed quote file
rows = [dict(zip(d["columns"], r)) for r in d["rows"]]
night = max(r["date"] for r in rows if r["bid30"] is not None and r["season_type"] == "regular-season")
out, n = [], Counter()
for r in rows:
    if r["date"] != night:
        continue
    leg = L.parse_ticker(r["ticker"])
    for band, mins in (("T2", 240), ("T3", 30)):
        bid, ask = r[f"bid{mins}" if mins != 30 else "bid30"], r[f"ask{mins}" if mins != 30 else "ask30"]
        if bid is None or ask is None or leg.kind != "player":
            continue
        row = {"yes_bid": bid, "yes_ask": ask, "band": band, "horizon_hours_to_start": mins / 60, "market_type": f"NBA_PLAYER_{r['stat'].upper()}"}
        os.environ.pop(C.PLAYERS_SWITCH, None)
        off = C.prop_decision(row, leg, None)
        os.environ[C.PLAYERS_SWITCH] = "on"
        on = C.prop_decision(row, leg, None)
        n["rows"] += 1
        n["got_choice"] += "choice" in on
        n["arm_changed"] += off.get("arm") != on.get("arm")
        n["reason_changed"] += off.get("arm_reason") != on.get("arm_reason")
        out.append({"ticker": r["ticker"], "band": band, "cell": row["market_type"], "bid": bid, "ask": ask, "before": [off.get("arm"), off.get("arm_reason")],
                    "after": [on.get("arm"), on.get("arm_reason")], "scored_arms": on.get("choice", {}).get("arms")})
json.dump({"night": night, "counts": dict(n), "rows": out}, open(safe_out(HERE / "slate.json"), "w"), indent=1)
print(night, dict(n))
ex = next(x for x in out if x["scored_arms"] and x["band"] == "T2")
print(json.dumps(ex, indent=1))
