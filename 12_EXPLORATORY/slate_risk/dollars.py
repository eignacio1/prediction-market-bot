"""W173.5: the operator table in whole contracts (kalshi_client: max(1, floor(size / price))) at $1 / $5 / $20, flat vs switch on.
PYTHONPATH=src python3 12_EXPLORATORY/slate_risk/dollars.py   -> writes dollars.json"""
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import ladders  # noqa: E402
from ladders import safe_out  # noqa: E402
import run  # noqa: E402

from prediction_market_bot.c4_risk_engine import slate_exposure as sx  # noqa: E402

N = run.N


def main():
    bets, _ = run.armed_bets(ladders.load())
    bets = [b for b in bets if not b["nfl_withheld"]]
    unit, _ = run.resize(bets)  # the cut scales with the flat stake, so one pass serves every bet size
    cost = np.asarray([b["cost"] for b in bets])
    paid = np.asarray([b["paid"] for b in bets])
    nights = defaultdict(list)
    for i, b in enumerate(bets):
        nights[b["date"]].append(i)
    sizes = (1, 5, 20)
    stake = {}
    for s in sizes:
        for name, u in (("flat", np.ones(len(bets))), ("fixed", unit)):
            n = np.asarray([0 if x <= 0 else max(1, math.floor(s * x / p + 1e-9)) for x, p in zip(u, paid)])
            stake[(s, name)] = n * cost
    pnl = {k: np.empty((len(nights), N), np.float32) for k in stake}
    for k_n, (_date, idx) in enumerate(sorted(nights.items())):
        night = [bets[i] for i in idx]
        per = sx.pnl_per_dollar(night, sx.win_matrix(night, N, sx.NIGHT_CORR, True, seed=k_n + 1), [b["cost"] for b in night]).astype(np.float32)
        for k, v in stake.items():
            pnl[k][k_n] = v[idx].astype(np.float32) @ per
    out = {}
    for (s, name), p in pnl.items():
        v = stake[(s, name)]
        game, event, night = defaultdict(float), defaultdict(float), defaultdict(float)
        for b, x in zip(bets, v):
            game[b["game"]] += x
            event[b["event"]] += x
            night[b["date"]] += x
        dd, total = run.season(p)
        out[f"{name}_{s}"] = {"staked_night_mean": float(np.mean(list(night.values()))), "staked_night_max": max(night.values()),
                              "game_max": max(game.values()), "game_mean": float(np.mean(list(game.values()))), "event_max": max(event.values()),
                              "expected_night": float(p.mean()), "loss20": float(-np.quantile(p, 0.05, axis=1).mean()),
                              "loss100": float(-np.quantile(p, 0.01, axis=1).mean()), "loss100_busiest": float((-np.quantile(p, 0.01, axis=1)).max()),
                              "season_drawdown_p95": dd, "season_mean": total}
    safe_out(Path(__file__).parent / "dollars.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
