"""Fit one shrunk points shift per state and judge it by the wave's pass rule. Reads ``states.csv.gz`` (build.py) and season_table.
Writes ``shift.csv.gz``, ``weights.json`` and ``fit_output.json``. Run from the repo root with PYTHONPATH=src."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from prediction_market_bot.nba_engine import season_stakes as SS
from prediction_market_bot.quant.inference import cluster_bootstrap

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
TABLE = HERE.parent / "nba_joined_run" / "season_table.csv.gz"
STATES = (SS.SHUT, SS.SAFE, SS.DESPERATE)
K, SEED, DRAWS = 42.0, 20261224, 4000
JUDGED = (2023, 2024, 2025)


def load():
    s = pd.read_csv(HERE / "states.csv.gz", dtype={"game_id": str})
    t = pd.read_csv(TABLE, dtype={"game_id": str})
    d = s.merge(t[["game_id", "eng_margin", "eng_total", "margin", "total", "kalshi_margin"]], on="game_id", validate="1:1")
    assert len(d) == len(t)
    return d


def design(d, sign):
    return np.column_stack([(d.home_state == x).astype(float) + sign * (d.away_state == x).astype(float) for x in STATES])


def ridge(x, y, intercept):
    if intercept:
        x = np.column_stack([np.ones(len(x)), x])
    pen = np.eye(x.shape[1]) * K
    if intercept:
        pen[0, 0] = 0.0
    b = np.linalg.solve(x.T @ x + pen, x.T @ y)
    return b[1:] if intercept else b


def weights(d):
    wm = ridge(design(d, -1), (d.margin - d.eng_margin).to_numpy(), False)
    wt = ridge(design(d, 1), (d.total - d.eng_total).to_numpy(), True)
    return dict(zip(STATES, wm.round(4).tolist())), dict(zip(STATES, wt.round(4).tolist()))


def boot(g, col):
    by = {str(k): v[col].tolist() for k, v in g.groupby("date")}
    m, lo, hi = cluster_bootstrap(by, b=DRAWS, seed=SEED)
    return round(m, 3), round(lo, 3), round(hi, 3)


def main():
    d = load()
    folds = {y: weights(d[d.season.isin([s for s in JUDGED if s != y])]) for y in JUDGED}
    folds[2026] = weights(d[d.season.isin(JUDGED)])
    d["shift_margin"] = d["shift_total"] = 0.0
    for y, (wm, wt) in folds.items():
        for i in d.index[d.season == y]:
            m, t = SS.shift_from_states(d.home_state[i], d.away_state[i], wm, wt)
            d.loc[i, ["shift_margin", "shift_total"]] = round(m, 4), round(t, 4)
    d[["game_id", "shift_margin", "shift_total"]].to_csv(safe_out("nba_season_stakes/shift.csv.gz"), index=False)
    live_m, live_t = folds[2026]
    safe_out("nba_season_stakes/weights.json").write_text(json.dumps({"margin": live_m, "total": live_t, "k": K, "fit_on": list(JUDGED),
                                                   "folds": {str(y): {"margin": a, "total": b} for y, (a, b) in folds.items()}},
                                                  indent=1) + "\n")
    out = {"folds": {str(y): v for y, v in folds.items()}}
    for stat in ("margin", "total"):
        res = d[stat] - d[f"eng_{stat}"]
        d[f"dm_{stat}"] = (res - d[f"shift_{stat}"]) ** 2 - res ** 2
    late = (d.home_played + d.away_played) / 2 >= SS.JUDGE_AFTER
    either = (d.home_played >= SS.JUDGE_AFTER) | (d.away_played >= SS.JUDGE_AFTER)
    old = d.season.isin(JUDGED)
    for stat in ("margin", "total"):
        for name, mask in (("late", late), ("either", either)):
            g = d[mask & old]
            m, lo, hi = boot(g, f"dm_{stat}")
            out[f"{stat}_{name}"] = {"n": len(g), "change": m, "lo": lo, "hi": hi, "se": round((hi - lo) / 3.92, 3),
                                     "by_season": g.groupby("season")[f"dm_{stat}"].mean().round(3).to_dict()}
    applied = (d.home_state != SS.PLAYING) | (d.away_state != SS.PLAYING)
    miss = {}
    for y, g in d[applied].groupby("season"):
        res = g.margin - g.eng_margin
        after = res - g.shift_margin
        miss[int(y)] = {"n": len(g), "mae_before": round(res.abs().mean(), 2), "mae_after": round(after.abs().mean(), 2),
                        "rmse_before": round(float(np.sqrt((res ** 2).mean())), 2), "rmse_after": round(float(np.sqrt((after ** 2).mean())), 2)}
    out["miss_where_applied"] = miss
    view = {}
    for st in STATES:                       # margin and total miss from the state team's side, opponent in another state
        for y in (2023, 2024, 2025, 2026):
            g = d[d.season == y]
            h, a = g[(g.home_state == st) & (g.away_state != st)], g[(g.away_state == st) & (g.home_state != st)]
            r = pd.concat([h.margin - h.eng_margin, -(a.margin - a.eng_margin)])
            tt = pd.concat([h.total - h.eng_total, a.total - a.eng_total])
            view[f"{st} {y}"] = {"n": len(r), "margin": round(r.mean(), 2), "se": round(r.std() / np.sqrt(len(r)), 2),
                                 "total": round(tt.mean(), 2)}
    out["state_team_view"] = view
    all_late = d[late]
    out["late_games_with_state"] = {int(y): [int(((g.home_state != g.away_state)).sum()), len(g)] for y, g in all_late.groupby("season")}
    k = d[(d.season == 2026) & late & d.kalshi_margin.notna()]
    rms = lambda e: round(float(np.sqrt((e ** 2).mean())), 2)
    out["seen_before_2026"] = {"n": len(k), "engine": rms(k.margin - k.eng_margin), "shifted": rms(k.margin - k.eng_margin - k.shift_margin),
                               "kalshi": rms(k.margin - k.kalshi_margin), "change": boot(k, "dm_margin")}
    n_neg = sum(v < 0 for v in out["margin_late"]["by_season"].values())
    out["pass"] = bool(out["margin_late"]["hi"] < 0 and n_neg >= 2)
    safe_out("nba_season_stakes/fit_output.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
