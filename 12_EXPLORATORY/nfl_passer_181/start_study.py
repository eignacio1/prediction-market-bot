"""Step 2: who starts. Conditional logit over each team-game's candidates, fit 2016-2021; 2022-23 to choose; 2024-Oct 2026 judged.
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_passer_181/start_study.py <data_dir>"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import minimize

from common import HERE, ROOT, B, done_games, load
from _fence import safe_out
from prediction_market_bot.nfl_engine import passer as PQ


def main(d: Path) -> None:
    data, prm, coef, p_q = load(d)
    src = PQ.Sources(d, data.games, B.SS.code)
    g = done_games(data)
    rows = []
    for r in g.itertuples():
        st = data.stakes_states(r.season, r.week, r.day)
        for side in ("home", "away"):
            team, actual = getattr(r, f"{side}_team"), getattr(r, f"{side}_qb_id")
            if not isinstance(actual, str):
                continue
            dead = st.get(team) in PQ.GR.DEAD if st else False
            cands = src.candidates(team, r.season, r.week, r.day, dead)
            last = src.last_starter(team, r.day)
            old = data.starter(team, r.day, r.season, r.week, r.kick)[0]
            tg = f"{r.game_id}|{side}"
            for pid, x in cands.items():
                rows.append({"tg": tg, "game_id": r.game_id, "season": r.season, "week": r.week, "team": team, "pid": pid,
                             "y": float(pid == actual), "actual": actual, "last_id": last, "old": old, **x})
            if actual not in cands:
                rows.append({"tg": tg, "game_id": r.game_id, "season": r.season, "week": r.week, "team": team, "pid": actual,
                             "y": 1.0, "actual": actual, "last_id": last, "old": old, "missing": 1.0})
    t = pd.DataFrame(rows).fillna({k: 0.0 for k in PQ.FEATURES} | {"missing": 0.0})
    print("team games", t.tg.nunique(), "actual not among candidates", int(t.missing.sum()))

    def prep(x, feats):
        x = x[x.missing == 0]
        has = x.groupby("tg").y.transform("sum") > 0
        x = x[has].sort_values("tg")
        _, idx = np.unique(x.tg.to_numpy(), return_inverse=True)
        return x[feats].to_numpy(float), idx, x.y.to_numpy()

    def fit(x, feats, l2):
        X, idx, y = prep(x, feats)
        n = idx.max() + 1

        def nll(b):
            e = np.exp(X @ b)
            z = np.bincount(idx, weights=e, minlength=n)
            p = e / z[idx]
            return -np.sum(y * np.log(p + 1e-12)) + l2 * b @ b, X.T @ (p - y) + 2 * l2 * b

        return minimize(nll, np.zeros(len(feats)), jac=True, method="L-BFGS-B").x

    def score(x, feats, beta):
        x = x.copy()
        real = x.missing == 0
        e = np.exp(x.loc[real, feats].to_numpy(float) @ beta)
        x.loc[real, "p"] = e / pd.Series(e, index=x.index[real]).groupby(x.loc[real, "tg"]).transform("sum")
        x["p"] = x.p.fillna(0.0)
        pick = x.sort_values(["tg", "p"]).groupby("tg").tail(1)
        ours, old, plain = pick.pid != pick.actual, pick.old != pick.actual, pick["last_id"] != pick.actual
        pa = x[x.y == 1].set_index("tg").p.clip(0.01, 1)
        return x, pick, {"team_games": len(pick), "wrong": float(ours.mean()), "wrong_today": float(old.mean()),
                         "wrong_last_start": float(plain.mean()), "log_loss": float(-np.log(pa).mean())}

    variants = {"base": [f for f in PQ.FEATURES if f in ("last", "rank1", "rank2", "out", "doubtful", "questionable")],
                "practice": [f for f in PQ.FEATURES if f not in ("dead_last", "dead_rank2", "wk1_last")], "all": list(PQ.FEATURES)}
    tried = {}
    for name, feats in variants.items():
        for l2 in (0.1, 1.0):
            beta = fit(t[t.season <= 2021], feats, l2)
            tried[f"{name}_l2={l2}"] = {**score(t[t.season.isin((2022, 2023))], feats, beta)[2], "beta": dict(zip(feats, beta.round(3).tolist()))}
    best = min(tried, key=lambda k: tried[k]["log_loss"])
    feats, beta = list(tried[best]["beta"]), np.array(list(tried[best]["beta"].values()))
    x, pick, res = score(t[t.season.isin(B.JUDGE_SEASONS if hasattr(B, "JUDGE_SEASONS") else (2024, 2025, 2026))], feats, beta)
    wk = pick.assign(diff=(pick.pid != pick.actual).astype(float) - (pick.old != pick.actual).astype(float))
    from prediction_market_bot.quant.inference import cluster_bootstrap
    mean, lo, hi = cluster_bootstrap({f"{s}-{w}": list(v) for (s, w), v in wk.groupby(["season", "week"])["diff"]})
    res.update(diff_vs_today=mean, lo=lo, hi=hi)
    res["by_season"] = {int(s): {"n": int(len(v)), "ours": float((v.pid != v.actual).mean()), "today": float((v.old != v.actual).mean())} for s, v in pick.groupby("season")}
    res["by_group"] = {k: {"n": int(m.sum()), "ours": float((pick.pid != pick.actual)[m].mean()), "today": float((pick.old != pick.actual)[m].mean())}
                       for k, m in (("week1", pick.week == 1), ("later", pick.week > 1), ("starter_changed", pick["last_id"] != pick.actual),
                                    ("starter_same", pick["last_id"] == pick.actual))}
    # the old-format depth chart (to 2024) carries no timestamp: check it is no more clairvoyant than the dated one (2025 on)
    first = x[x.rank1 == 1]
    res["depth_rank1_right_when_changed"] = {int(s): float(v) for s, v in
                                             first[first["last_id"] != first.actual].groupby("season").y.mean().items()}
    out = {"chosen": best, "beta": tried[best]["beta"], "judge": res, "tried": {k: {a: b for a, b in v.items() if a != "beta"} for k, v in tried.items()}}
    safe_out(HERE / "start_results.json").write_text(json.dumps(out, indent=1))
    x[x.season.isin((2024, 2025, 2026))][["game_id", "season", "week", "team", "pid", "p", "y", "old", "last_id"]].to_csv(
        safe_out(HERE / "starter_table.csv"), index=False, float_format="%.4f")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
