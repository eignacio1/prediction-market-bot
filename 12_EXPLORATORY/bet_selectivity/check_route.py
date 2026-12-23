"""The simulator's TODAY rule must arm exactly what `retro_route.route` arms on the same simulated rows.
PYTHONPATH=src python3 12_EXPLORATORY/bet_selectivity/check_route.py [seeds]"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import bet_rules as br  # noqa: E402
import sim  # noqa: E402

from prediction_market_bot.quant import retro_route as rr  # noqa: E402

skel, books, bad = sim.skeleton(), sim.Books(), 0
rr.split_games = lambda rows, frac=0.7: ({rr.game_id(r) for r in rows}, set())  # every simulated row is a fit row
for seed in range(int(sys.argv[1]) if len(sys.argv) > 1 else 3):
    s = sim.Slate(books, seed, skel)
    y = s.outcomes(s.draw(np.random.default_rng(seed), 1), s.p_true())
    st = [br.clustered_stats(x[0], s.leaf, s.game, s.n_leaf, s.n_game) for x in s.nets(y)]
    mean, se, n, g = (np.stack(v, axis=1) for v in zip(*st))
    arm, _ = br.apply_rule("TODAY", mean, se, n, g, None)
    rows = []
    for i in range(len(s.leaf)):
        k = s.keys[s.leaf[i]]
        rows.append(dict(sport=k[0], market_type=k[1], band=k[2], mid=s.mid[i], y=int(y[0, i]), i=i, event_ticker="x-%d" % s.game[i],
                         move={"up": 0.01, "down": -0.01, "flat": 0.0, "na": None}[k[4]], start_time_utc="%06d" % s.game[i],
                         p_yes=(0.999 if s.model_yes[i] else 0.001) if s.model_row[i] else None))

    def side_net(r, side, s=s):  # the router prices with the old fee; the slate carries today's
        y_, i = r["y"], r["i"]
        return (y_ - s.cost_yes[i]) if side == "YES" else (1 - y_ - s.cost_no[i])

    rr.side_net = side_net
    got = {tuple(x["leaf"]): x["arm"] for x in rr.route(rows)["leaves"]}
    diff = [k for i, k in enumerate(s.keys) if got.get(k, "NO_BET") != (sim.ARMS[arm[i]] if arm[i] >= 0 else "NO_BET")]
    bad += len(diff)
    print("seed", seed, "rows", len(rows), "armed", int((arm >= 0).sum()), "leaves differing", len(diff), diff[:3])
sys.exit(bad > 0)
