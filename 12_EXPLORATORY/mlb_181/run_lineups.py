"""W181.8 steps 2-3: fit tomorrow's starter and lineup on 2024-25, grade 2026 once (third look), freeze the coefficients.

usage: PYTHONPATH=src python3 12_EXPLORATORY/mlb_181/run_lineups.py"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

from prediction_market_bot.mlb_engine import expected_lineup as el  # noqa: E402
from prediction_market_bot.mlb_engine.lineup_aware import BF_START0, K_START  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

T = Path(os.path.expanduser("~/mlb_store/tables"))


def load():
    pa, games, lineups = [pd.read_parquet(T / f"{n}.parquet") for n in ("pa", "games", "lineups")]  # ledger-read-ok: season tables
    dn = pd.read_csv(HERE / "daynight_2024_2026.csv.gz")
    return pa, games, lineups, dict(zip(dn.game_pk.astype(int), dn.day_night))


def team_games(games, h):
    """One row per team game, in date order, with its place in the team's log (what was played is used as labels only)."""
    where = {(t, x["pk"]): i for t, log in h.log.items() for i, x in enumerate(log)}
    for r in games.sort_values(["game_date", "game_pk"]).itertuples(index=False):
        for team, opp in ((r.home_team, r.away_team), (r.away_team, r.home_team)):
            yield int(r.game_pk), r.game_date.year, np.datetime64(r.game_date, "D"), team, opp, where[(team, int(r.game_pk))]


def main():
    pa, games, lineups, dn = load()
    h = el.History(games, lineups, pa, dn)
    rows = list(team_games(games, h))
    sx, sy, bx, by = [], [], [], []
    feats = []
    for pk, year, date, team, opp, i in rows:
        game = h.log[team][i]
        ids, X = el.starter_rows(h, team, date)
        lu = el.lineup_rows(h, team, date, game["night"])
        lab = np.zeros(len(ids))
        lab[ids.index(game["sp"]) if game["sp"] in ids else -1] = 1.0
        feats.append((ids, X))
        if year <= 2025:
            sx.append(X), sy.append(lab)
            hand = h.hand(game["vs"], date + 1)          # fit on the hand that started; the grade and the price use the mixture
            if lu["cands"] and hand is not None:
                bx.append(lu["X"][hand]), by.append(np.isin(lu["cands"], game["order"]).astype(float))
    models = {"starter": el.fit_logit(np.vstack(sx), np.concatenate(sy)).tolist(),
              "lineup": el.fit_logit(np.vstack(bx), np.concatenate(by)).tolist()}

    # length of start: the engine's shrunk batters faced against one weighting the last three starts, picked on 2025
    bf = pa.groupby(["game_pk", "pitcher"]).size()
    hist, err = {}, {y: {"engine": [], "last3": []} for y in (2025, 2026)}
    for pk, year, date, team, opp, i in rows:
        p = h.log[team][i]["sp"]
        past = [b for d, b in hist.get(p, []) if d < date]
        real = float(bf.get((pk, p), 0))
        eng = (sum(past) + K_START * BF_START0) / (len(past) + K_START)
        last = past[-3:]
        alt = (sum(last) + K_START * eng) / (len(last) + K_START)
        if year in err and real:
            err[year]["engine"].append((eng - real) ** 2), err[year]["last3"].append((alt - real) ** 2)
        hist.setdefault(p, []).append((date, real))
    length = {str(y): {k: float(np.sqrt(np.mean(v))) for k, v in d.items()} for y, d in err.items()}

    opening = min(date for _, year, date, *_ in rows if year == 2026)
    out = []
    for (pk, year, date, team, opp, i), (ids, X) in zip(rows, feats):
        if year != 2026:
            continue
        log, game = h.log[team], h.log[team][i]
        sp = el.starter_probs(X, models["starter"])
        m = el.morning(h, team, opp, date, game["night"], models)
        prior = [x for x in log[:i] if x["date"] < date]
        real = game["order"]
        hand_top = int(m["opp_right"] >= 0.5)
        same_hand = next((x["order"] for x in reversed(prior) if h.hand(x["vs"], date) == hand_top), prior[-1]["order"])
        r = {"game_pk": pk, "date": str(date), "team": team, "early": bool(date < opening + 14),
             "starter": game["sp"], "starter_pred": ids[int(np.argmax(sp))],
             "p_real": float(sp[ids.index(game["sp"])] if game["sp"] in ids[:-1] else sp[-1]),
             "other": game["sp"] not in ids[:-1], "starter_turn5": prior[-5]["sp"] if len(prior) >= 5 else el.OTHER}
        for name, nine in (("model", m["nine"]), ("same_nine", prior[-1]["order"]), ("same_hand", same_hand)):
            r[f"{name}_named"] = len(set(nine) & set(real) - {el.OTHER})
            r[f"{name}_within1"] = sum(1 for k, b in enumerate(nine) if b != el.OTHER and b in real and abs(real.index(b) - k) <= 1)
        r["outside"] = sum(1 for b in real if b not in m["cands"])
        out.append(r)
    f = pd.DataFrame(out)
    f.to_csv(safe_out(HERE / "lineups_2026.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})

    res = {"team_games_2026": len(f), "length_rmse": length, "outside_per_game": float(f.outside.mean())}
    res["starter"] = {"top_pick": float((f.starter == f.starter_pred).mean()), "mean_p_real": float(f.p_real.mean()),
                      "turn5": float((f.starter == f.starter_turn5).mean()), "not_on_list": float(f.other.mean())}
    for part, d in (("all", f), ("first_14_days", f[f.early]), ("rest", f[~f.early])):
        res[part] = {"n": len(d), "starter_top": float((d.starter == d.starter_pred).mean())}
        for k in ("named", "within1"):
            for name in ("model", "same_nine", "same_hand"):
                res[part][f"{name}_{k}"] = float(d[f"{name}_{k}"].mean())
            for name in ("same_nine", "same_hand"):
                diff = (d[f"model_{k}"] - d[f"{name}_{k}"]).groupby(d.game_pk)
                res[part][f"model_minus_{name}_{k}"] = cluster_bootstrap({str(g): v.tolist() for g, v in diff}, b=2000, seed=0)
    res["coef"] = {"starter": dict(zip(el.STARTER_COLS, np.round(models["starter"], 3).tolist())),
                   "lineup": dict(zip(el.BAT_COLS, np.round(models["lineup"], 3).tolist()))}
    safe_out(HERE / "lineup_models.json").write_text(json.dumps(models, indent=1) + "\n")
    safe_out(HERE / "lineup_results.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
