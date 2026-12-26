"""W183.6: which of the old map's picks change once cost and fill are in, over every leaf and on one real slate.
Run from the repo root: python3 12_EXPLORATORY/fills_back_183/picks.py. Reads the map's fit-window nets; no outcome."""
import collections
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from _fence import safe_out
from prediction_market_bot.decision_trees.arm_costs.choice_cost import choose_with_costs, costs_for, reprice
from prediction_market_bot.decision_trees.one_machine import load_lessons
from prediction_market_bot.quant import retro_route as rr

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FOLDED = {2: 0.425, 3: 0.275, 4: 0.10}  # the map's favourite-price bins 0.5-0.65, 0.65-0.8, 0.8+ folded to the cheap side
NBA_ROWS = ROOT / "12_EXPLORATORY/tree_refit_nba/rows_w173_1.csv.gz"


def arms_of(rec):
    return {a: ({"net": v[0]} if v else None) for a, v in ((a, rec["fit"].get(a)) for a in rr.ARMS)}


def old_choices(leaves, sport):
    cells = collections.defaultdict(lambda: {"leaves": []})
    for key, rec in sorted(leaves.items()):
        s, market, band, price_bin, _move = key.split("|")
        if s == sport and rec["fit"] and not rec.get("thin"):
            cells[f"{market}|{band}"]["leaves"].append({"pick": rec["arm"], "arms": arms_of(rec), "bin": int(price_bin), "key": key})
    return {"cells": cells}


def kind(was, pick, how):
    if was == pick:
        return "same pick, rest instead of take" if how == "rest" else "unchanged"
    return f"{'no bet' if was == 'NO_BET' else 'another arm'} -> {how}"


def main():
    leaves = json.loads((ROOT / "src/prediction_market_bot/decision_trees/leaf_map.json").read_text())["leaves"]
    lessons = load_lessons()
    by_sport, values, rule_only = {}, collections.defaultdict(list), {}
    for sport in ("MLB", "NBA", "NFL", "NHL"):
        doc = old_choices(leaves, sport)
        rows = reprice(doc, lessons, sport, price_of=lambda cell, leaf: FOLDED[leaf["bin"]])
        cells = [leaf for cell in doc["cells"].values() for leaf in cell["leaves"]]
        free = {"take_cost": (0.0, 0.0), "rest_cost": (0.0, 0.0), "rest_fill": (0.0, 0.0)}
        rule_only[sport] = sum(choose_with_costs(leaf["arms"], free)["pick"] != leaf["pick"] for leaf in cells)
        by_sport[sport] = dict(collections.Counter(kind(r["was"], r["pick"], r["how"]) for r in rows))
        for r in rows:
            if r["was"] != r["pick"]:
                values[sport].append(r["value"])

    d = pd.read_csv(NBA_ROWS, usecols=["game", "date", "family", "ticker", "band", "bid", "ask", "move"])
    d = d[d.band.isin(["T1", "T2", "T3"])]
    day = d.groupby("date").game.nunique().idxmax()
    slate = []
    for r in d[d.date == day].itertuples():
        market = {"spread": "NBA_SPREAD", "total": "NBA_GAME_TOTAL", "teamtotal": "NBA_TEAM_TOTAL",
                  "winner": "NBA_MONEYLINE"}[r.family]
        mid = (r.bid + r.ask) / 2
        row = {"sport": "NBA", "market_type": market, "band": r.band, "mid": mid, "move": None if pd.isna(r.move) else r.move}
        rec = leaves.get("|".join(str(x) for x in rr.leaf_key(row)))
        if rec is None or rec.get("thin") or not rec["fit"]:
            continue
        new = choose_with_costs(arms_of(rec), costs_for(lessons, "NBA", market, r.band, mid))
        slate.append({"game": r.game, "ticker": r.ticker, "band": r.band, "mid": round(mid, 3), "was": rec["arm"],
                      "pick": new["pick"], "how": new["how"],
                      "cents_per_order": round(new["value"] * 100, 3)})
    changed = [s for s in slate if s["was"] != s["pick"] or s["how"] == "rest"]
    game = collections.Counter(s["game"] for s in changed).most_common(1)
    res = {"leaves_scored": by_sport,
           "differ_from_map_with_no_cost_at_all": rule_only,
           "new_resting_picks_cents_per_order": {k: [len(v), round(sum(v) / len(v) * 100, 3), round(max(v) * 100, 3)]
                                                 for k, v in values.items()},
           "slate": {"date": str(day), "markets": len(slate), "changed": len(changed),
                     "bets_before": sum(s["was"] != "NO_BET" for s in slate),
                     "bets_after": sum(s["pick"] != "NO_BET" for s in slate),
                     "one_game": [s for s in slate if game and s["game"] == game[0][0]][:12]}}
    safe_out(HERE / "picks.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
