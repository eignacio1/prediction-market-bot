"""Steps 3 and 5 (rating): margin error against 180.2's rating, all games and games with a passer change. 95% by week.
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_passer_181/rating_study.py <data_dir>"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from common import HERE, B, done_games, load
import picks as P
from _fence import safe_out
from prediction_market_bot.nfl_engine import passer as PQ

SEASONS_J = [2024, 2025, 2026]


def walk_new(data, src, seasons, prm, coef, p_q, coefs, prior_n, mix: dict | None = None) -> pd.DataFrame:
    """B.walk with the new values. ``mix`` collects each game's margin if the passer term is the chance-weighted value."""
    qc: dict = {}
    g = data.games[data.games.season.isin(seasons) & data.games.home_score.notna() & (data.games.gameday < B.SEAL)]
    out, cache = [], {}
    for (season, week), wk in g.groupby(["season", "week"]):
        day = wk.day.min()
        vals, unk = P.values(data, src, coefs, day, prior_n, prm["hl_q"]) if coefs else data.passer_values(day, prior_n, prm["hl_q"])
        for p in data.qb_i:
            vals.setdefault(p, unk)
        st = data.state(season, day, prm, coef, (vals, unk))
        for r in wk.itertuples():
            inp = cache[r.game_id] = data.inputs(r, p_q)
            res = B.GR.rate(st, inp)
            row = {"game_id": r.game_id, "season": season, "week": week, "margin": res["margin"], "total": res["total"],
                   "home_qb": inp["home_qb"], "away_qb": inp["away_qb"],
                   "home_val": vals.get(inp["home_qb"], unk), "away_val": vals.get(inp["away_qb"], unk)}
            if mix is not None:
                delta = {}
                for side in ("home", "away"):
                    pr = P.start_probs(data, src, getattr(r, f"{side}_team"), season, week, r.day)
                    delta[side] = sum(pv * vals.get(p, unk) for p, pv in pr.items()) - row[f"{side}_val"]
                mix[r.game_id] = res["margin"] + delta["home"] - delta["away"]
            out.append(row)
    return pd.DataFrame(out)


def changes(data, src, x: pd.DataFrame) -> pd.DataFrame:
    """Games (180.2's 147) where a team started a different passer than in its previous judged game, and whether it was known."""
    g = done_games(data)
    g = g[g.game_id.isin(x.game_id)]
    prev, rows = {}, {}
    for r in g.itertuples():
        for side in ("home", "away"):
            team, act = getattr(r, f"{side}_team"), getattr(r, f"{side}_qb_id")
            old = data.__class__.starter(data, team, r.day, r.season, r.week, r.kick)
            changed = (team in prev and prev[team] != act) or (old[1] == "last starter ruled out")
            if changed:
                status = src.injuries.get((r.season, r.week, team), {}).get(prev.get(team), ("", ""))[0]
                chart = src.chart(team, r.season, r.week, r.day)
                known = status in ("Out", "Doubtful") or chart.get(act) == 1
                rows[r.game_id] = rows.get(r.game_id, True) and known
            prev[team] = act
    return pd.DataFrame({"game_id": list(rows), "known": list(rows.values())})


def main(d: Path) -> None:
    data, prm, coef, p_q = load(d)
    src = PQ.Sources(d, data.games, B.SS.code)
    base = pd.read_csv(HERE.parent / "nfl_rating_180" / "judge_games.csv")
    ch = changes(data, src, base)          # before the starter rule is swapped
    coefs = P.fit_prior(data, src)
    P.Named(data, src)
    tried = {}
    for pn in (200, 400, 800):
        v = walk_new(data, src, [2022, 2023], prm, coef, p_q, coefs, pn)
        v = v.merge(data.games[["game_id", "home_score", "away_score"]], on="game_id")
        tried[pn] = float(((v.margin - (v.home_score - v.away_score)) ** 2).mean())
    prior_n = min(tried, key=tried.get)
    mix: dict = {}
    new = walk_new(data, src, SEASONS_J, prm, coef, p_q, coefs, prior_n, mix)
    only_picks = walk_new(data, src, SEASONS_J, prm, coef, p_q, None, prm["prior_n"])
    x = base.merge(new[["game_id", "margin", "total", "home_qb", "away_qb", "home_val", "away_val"]].rename(columns={"margin": "new", "total": "new_total"}), on="game_id")
    x = x.merge(only_picks[["game_id", "margin", "total"]].rename(columns={"margin": "picks_only", "total": "picks_total"}), on="game_id")
    x["mix"] = x.game_id.map(mix)
    x = x.merge(ch, on="game_id", how="left")
    res = {"prior_coefs": dict(zip(PQ.PRIOR_FEATURES, coefs)), "prior_n": prior_n, "prior_n_tried_2022_23_mse": tried, "games": len(x)}
    groups = {"all": x.game_id.notna(), "change": x.known.notna(), "change_known": x.known == True,  # noqa: E712
              "change_surprise": x.known == False, "same": x.known.isna(), "weeks_1_3": x.week <= 3}  # noqa: E712
    for name, m in groups.items():
        y = x[m]
        rmse = lambda c: float(np.sqrt(((y[c] - y.y_margin) ** 2).mean()))  # noqa: E731
        rec = {"games": len(y), "rmse_180": rmse("margin"), "rmse_new": rmse("new"), "rmse_picks_only": rmse("picks_only"),
               "rmse_mix": rmse("mix"), "rmse_close": rmse("close_margin"),
               "to_close_180": float(np.sqrt(((y.margin - y.close_margin) ** 2).mean())),
               "to_close_new": float(np.sqrt(((y.new - y.close_margin) ** 2).mean()))}
        for a in ("new", "picks_only", "mix"):
            p = B.paired(y, a, "margin", "y_margin")
            rec[f"{a}_minus_180"] = {k: p[k] for k in ("mse_diff", "lo", "hi")}
        res[name] = rec
    pt = B.paired(x, "new_total", "total", "y_total")
    res["total_new_minus_180"] = {k: pt[k] for k in ("rmse_a", "rmse_b", "mse_diff", "lo", "hi")}
    pp = B.paired(x, "picks_total", "total", "y_total")
    res["total_picks_only_minus_180"] = {k: pp[k] for k in ("rmse_a", "rmse_b", "mse_diff", "lo", "hi")}
    x[["game_id", "season", "week", "margin", "new", "close_margin", "y_margin", "known", "home_qb", "away_qb", "home_val", "away_val"]].to_csv(
        safe_out(HERE / "rating_games.csv"), index=False, float_format="%.3f")
    safe_out(HERE / "rating_results.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
