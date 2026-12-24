"""W176.2 comparison 1: new model against the plain walk on 2025-26. Run: python3 score_walk.py <games.parquet>."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nba_engine import rest_of_game as R  # noqa: E402
from prediction_market_bot.quant import inplay_nba as q  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

CHECKPOINTS = (("end Q1", 2160), ("half", 1440), ("end Q3", 720), ("6:00 left", 360), ("2:00 left", 120))
MARKETS = ("winner", "spread", "total")
CLIP = 0.001                      # both models; one impossible-looking outcome must not decide the mean


def logloss(p: float, y: bool) -> float:
    p = min(max(p, CLIP), 1 - CLIP)
    return float(-np.log(p if y else 1 - p))


def walk_probs(r, left: int, spread_line: float, total_line: float, w: dict) -> tuple:
    h, a, mins = getattr(r, f"h{left}"), getattr(r, f"a{left}"), left / 60.0
    return (q.p_home_win(h - a, mins, r.m, w["sigma2_margin"]),
            q.p_margin_gt(h - a, mins, r.m, w["sigma2_margin"], spread_line),
            q.p_total_gt(h + a, mins, r.t, w["sigma2_total"], total_line))


def new_probs(table, r, left: int, spread_line: float, total_line: float, state_late: bool, seed: int) -> tuple:
    g = R.draw_rest(table, r.m, r.t, getattr(r, f"h{left}"), getattr(r, f"a{left}"), left, n=20000, seed=seed,
                    state_late=state_late)
    margin, total = g.home - g.away, g.home + g.away
    return float(np.mean(margin > 0)), float(np.mean(margin > spread_line)), float(np.mean(total > total_line))


def main() -> None:
    table = R.load_table()
    g = pd.read_parquet(sys.argv[1])
    g = g[g.season == 2026].reset_index(drop=True)
    recs = []
    for i, r in enumerate(g.itertuples()):
        sl, tl = float(np.round(r.m)) + 0.5, float(np.round(r.t)) + 0.5
        y = (r.hf > r.af, r.hf - r.af > sl, r.hf + r.af > tl)
        for j, (name, left) in enumerate(CHECKPOINTS):
            seed = i * 8 + j
            probs = {"walk": walk_probs(r, left, sl, tl, table["walk"]),
                     "new": new_probs(table, r, left, sl, tl, True, seed),
                     "no_state": new_probs(table, r, left, sl, tl, False, seed)}
            for model, ps in probs.items():
                for mkt, p, yy in zip(MARKETS, ps, y):
                    recs.append((r.game_id, name, mkt, model, p, bool(yy), logloss(p, yy)))
    d = pd.DataFrame(recs, columns=["game", "checkpoint", "market", "model", "p", "y", "ll"])
    wide = d.pivot_table(index=["checkpoint", "market", "game"], columns="model", values="ll")
    out = {"games": int(len(g)), "checkpoints": {}}
    for name, _ in CHECKPOINTS:
        row = {}
        for mkt in MARKETS:
            x = wide.loc[(name, mkt)]
            diff = (x.new - x.walk)
            mean, lo, hi = cluster_bootstrap({k: [v] for k, v in diff.items()}, alpha=0.10)
            row[mkt] = dict(walk=float(x.walk.mean()), new=float(x.new.mean()), no_state=float(x.no_state.mean()),
                            diff=mean, lo=lo, hi=hi)
        per_game = wide.loc[name]
        for model in ("new", "no_state"):
            diff = (per_game[model] - per_game.walk).groupby("game").mean()
            mean, lo, hi = cluster_bootstrap({k: [v] for k, v in diff.items()}, alpha=0.10)
            row[f"all_{model}"] = dict(diff=mean, lo=lo, hi=hi)
        out["checkpoints"][name] = row
    below = sum(c["all_new"]["hi"] < 0 for c in out["checkpoints"].values())
    above = sum(c["all_new"]["lo"] > 0 for c in out["checkpoints"].values())
    out["pass"] = dict(below=below, above=above, passed=bool(below >= 2 and above == 0))
    d["bin"] = np.minimum((d.p * 10).astype(int), 9)
    cal = d[d.model != "no_state"].groupby(["model", "market", "bin"]).agg(n=("y", "size"), mean_p=("p", "mean"), rate=("y", "mean"))
    out["calibration"] = [dict(zip(("model", "market", "bin"), k), **{a: float(v) for a, v in row.items()})
                          for k, row in cal.iterrows()]
    gap = cal.assign(e=lambda c: c.n * (c.mean_p - c.rate).abs()).groupby(level=[0, 1]).agg({"e": "sum", "n": "sum"})
    out["mean_calibration_gap"] = {f"{m} {k}": float(v.e / v.n) for (m, k), v in gap.iterrows()}
    safe_out(HERE / "score_walk.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "calibration"}, indent=1))


if __name__ == "__main__":
    main()
