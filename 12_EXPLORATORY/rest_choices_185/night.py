"""W185.2: one real night, the simple rule beside the file and beside the stat-and-spread tree, and what a 3-point move of our price
changes on 200 markets. ``PM_RESTING_ARM=on PM_REST_TREE=on python3.11 night.py <raw dir>``"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

import steps
from table import HERE, table
from unpooled import alone
from _fence import safe_out
from prediction_market_bot.decision_trees.arm_costs.resting import rest_answer
from prediction_market_bot.decision_trees.rest_answers import rest_tree_answer


def main(raw: Path) -> None:
    d = table(raw)
    orders = d[d.order]
    sample = orders.sample(200, random_state=20261228)
    moves = {}
    for name, levels, pool in (("S2", "S2", True), ("S3", "S3", True), ("S2 no pooling", "S2", False)):
        kept = steps.partial_pool
        if not pool:
            steps.partial_pool = alone
        tree = steps.fit(orders, steps.STEPS[levels])
        steps.partial_pool = kept
        base = steps.answer(tree, sample, steps.STEPS[levels])
        moved = {}
        for label, x in (("up", .03), ("down", -.03)):
            s = sample.assign(v2=sample.v2 + x, gap=sample.gap + x)
            moved[label] = int((steps.answer(tree, s, steps.STEPS[levels]) != base).sum())
        moves[name] = moved
    moves["the file"] = {"up": 0, "down": 0, "why": "asks only the spread"}
    full = d[d.date.astype(str) < "2026-04-13"]
    games = full.groupby("date").game.nunique()
    date = games[games >= 10].index.max()
    night = d[d.date == date]
    tree = steps.fit(orders[orders.date < date], steps.STEPS["S1"])
    s1 = steps.answer(tree, night, steps.STEPS["S1"])
    simple = np.array([bool(rest_answer("NBA", f"NBA_PLAYER_{r.stat.upper()}", "T2", getattr(r, "bid", None), getattr(r, "ask", None))) if r.order else False
                       for r in night.itertuples()])
    file = np.array([(rest_tree_answer(f"NBA_PLAYER_{r.stat.upper()}", "T2", r.bid, r.ask) or {}).get("pick") == "REST" if r.order else False
                     for r in night.itertuples()])
    out = {"moves_on_200": moves, "night": str(date)[:10], "games": int(night.game.nunique()), "listed": len(night), "file_differs_from_simple": int((file != simple).sum()), "by_stat": {}}
    for stat, at in night.groupby("stat").indices.items():
        t = night.iloc[at]
        out["by_stat"][stat] = {k: {"orders": int(v[at].sum()), "filled": int((t.filled.astype(float).fillna(0).to_numpy()[v[at]]).sum()),
                                    "cents": round(100 * float(t.worth.to_numpy()[v[at]].sum()), 1)}
                                for k, v in (("simple", simple), ("file", file), ("stat_spread_tree", s1))}
    pick = night[night.order].sort_values(["game", "ticker"]).groupby("stat").head(1)
    out["rows"] = [{"ticker": r.ticker, "bid": r.bid, "ask": r.ask, "our_over": round(r.v2, 3), "simple": bool(simple[night.index.get_loc(r.Index)]),
                    "file": bool(file[night.index.get_loc(r.Index)]), "no_price": r.price, "filled": bool(r.filled), "cents": round(100 * r.worth, 1)}
                   for r in pick.itertuples()]
    safe_out(HERE / "night.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
