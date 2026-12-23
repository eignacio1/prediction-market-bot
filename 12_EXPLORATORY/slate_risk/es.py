"""W173.5 expert review: expected shortfall, and the cut against a pro-rata haircut of the same total stake. No outcome read.
Run from the repo root: PYTHONPATH=src python3 12_EXPLORATORY/slate_risk/es.py   -> writes es.json"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import ladders  # noqa: E402
import run  # noqa: E402

from prediction_market_bot.c4_risk_engine import slate_exposure as sx  # noqa: E402


def tail(p, staked):
    """Per-night mean of the 99% quantile loss and of the mean loss at or beyond it."""
    worst = np.sort(p, axis=1)[:, :max(int(p.shape[1] * 0.01), 1)]
    return {"loss100": float(-np.quantile(p, 0.01, axis=1).mean()), "es100": float(-worst.mean(axis=1).mean()),
            "staked_per_night": float(staked.mean()), "es100_per_unit_staked": float((-worst.mean(axis=1) / staked).mean())}


if __name__ == "__main__":
    bets = [b for b in run.armed_bets(ladders.load())[0] if not b["nfl_withheld"]]
    cut, _ = run.resize(bets)
    pnl, staked, _ = run.simulate(bets, cut)
    out = {k: tail(pnl[k], staked[k]) for k in ("independent", "same_game_night", "fixed_same_game_night")}
    share = float(cut.sum() / len(bets))  # one haircut for every bet, same total stake as the cut
    out["haircut_same_game_night"] = tail(pnl["same_game_night"] * share, staked["same_game_night"] * share)
    nights = {}
    for i, b in enumerate(bets):
        nights.setdefault(b["date"], []).append(i)
    p, st = [], []
    for n, (_, idx) in enumerate(sorted(nights.items())):  # the cut book as today's sizing would see it: every bet its own coin
        night = [bets[i] for i in idx]
        w = sx.pnl_per_dollar(night, sx.win_matrix(night, run.N, 0.0, False, seed=n + 1), [b["cost"] for b in night])
        p.append(cut[idx] @ w)
        st.append(cut[idx].sum())
    out["fixed_independent"] = tail(np.asarray(p), np.asarray(st))
    ladders.safe_out(Path(__file__).parent / "es.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
