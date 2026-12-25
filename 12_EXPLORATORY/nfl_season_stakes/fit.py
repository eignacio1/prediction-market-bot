"""W178.6 fit and score (SPEC.md). Run: PYTHONPATH=src python3 12_EXPLORATORY/nfl_season_stakes/fit.py"""
from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

from prediction_market_bot.nfl_engine import season_stakes_nfl as SS
from prediction_market_bot.nfl_engine.player_layer import _name_key
from prediction_market_bot.quant.inference import cluster_bootstrap

HERE = Path(__file__).parent


def safe_out(path):  # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    p, root = Path(path).resolve(), Path(__file__).resolve().parent
    if root != p and root not in p.parents:
        raise PermissionError(f"refusing to write outside {root}: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p
STORE = Path("exp_output/NFL_EVENTS/raw")
SEASONS = range(2016, 2026)
K, B, SEED = 20.0, 4000, 20261224
POS = tuple(SS.USUAL_MIN)


def schedule() -> pd.DataFrame:
    return pd.read_parquet(sorted((STORE / "schedules").glob("*.parquet"))[-1])


def season_games(sched: pd.DataFrame, season: int) -> list:
    return sched[(sched.season == season) & (sched.game_type == "REG")].to_dict("records")


def rows_and_states() -> tuple:
    sched = schedule()
    rows, team_states = [], []
    for season in SEASONS:
        games = season_games(sched, season)
        last = max(int(g["week"]) for g in games)
        sn = pd.read_parquet(STORE / "snaps" / f"snaps_{season}.parquet")
        sn = sn[sn.game_type == "REG"].assign(team=lambda d: d.team.map(SS.code))
        by_team = {t: g.to_dict("records") for t, g in sn.groupby("team")}
        inj = pd.read_parquet(STORE / "injuries" / f"injuries_{season}.parquet")
        inj = inj[inj.report_status.isin(["Out", "Doubtful"])]
        hurt = {(int(r.week), SS.code(r.team), _name_key(r.full_name)) for r in inj.itertuples()
                if not re.search(r"rest|not injury", str(r.report_primary_injury), re.I)}
        starting = {t: SS.starters(rs, last - 1) for t, rs in by_team.items()}
        for week in (last - 2, last - 1, last):
            first_day = min(str(g["gameday"]) for g in games if int(g["week"]) == week)
            st = SS.states(*SS.split_games(games, first_day, week), season)
            print(season, week, dict(Counter(st.values())), flush=True)
            for g in games:
                if int(g["week"]) != week:
                    continue
                for side in ("home", "away"):
                    team = SS.code(g[f"{side}_team"])
                    team_states.append({"season": season, "week": week, "team": team, "state": st[team], "game_id": g["game_id"]})
                    if week == last - 2:
                        continue
                    played = {r["pfr_player_id"]: float(r["offense_pct"]) for r in by_team.get(team, []) if int(r["week"]) == week}
                    if not played:
                        raise RuntimeError(f"no snap rows for {team} {season} week {week}")
                    for p in starting[team]:
                        if (week, team, _name_key(p["name"])) in hurt:
                            continue
                        rows.append({"season": season, "slot": "last" if week == last else "penultimate", "team": team, "state": st[team],
                                     "game_id": g["game_id"], "pos": p["pos"], "name": p["name"], "usual": p["usual"], "share": played.get(p["pid"], 0.0)})
    return pd.DataFrame(rows), pd.DataFrame(team_states)


def cells(d: pd.DataFrame) -> dict:
    """{slot: {state: {pos: {p_sit, ratio, n}}}}, each cell shrunk by K pseudo-rows toward its state's all-position value."""
    out: dict = {}
    for slot, s in d.groupby("slot"):
        groups = {"ALL": s, **{st: g for st, g in s.groupby("state") if st != "UNKNOWN"}}
        out[slot] = {}
        for st, g in groups.items():
            sit0 = float((g.share == 0).mean())
            on = g[g.share > 0]
            ratio0 = float((on.share / on.usual).mean())
            out[slot][st] = {}
            for pos in POS:
                c = g[g.pos == pos]
                c_on = c[c.share > 0]
                out[slot][st][pos] = {"p_sit": (float((c.share == 0).sum()) + K * sit0) / (len(c) + K),
                                      "ratio": (float((c_on.share / c_on.usual).sum()) + K * ratio0) / (len(c_on) + K), "n": int(len(c))}
    return out


def predict(table: dict, d: pd.DataFrame, use_state: bool) -> np.ndarray:
    out = []
    for r in d.itertuples():
        sit, ratio = SS.snap_factor({"cells": table}, r.slot, r.state if use_state else "ALL", r.pos)
        out.append(min(1.0, r.usual * (1.0 - sit) * ratio))
    return np.array(out)


def interval(d: pd.DataFrame, col: str) -> tuple:
    return cluster_bootstrap({k: list(v) for k, v in d.groupby("game_id")[col]}, b=B, seed=SEED)


def main() -> None:
    d, ts = rows_and_states()
    ts.to_csv(safe_out(HERE / "team_states.csv"), index=False)
    d = d[d.state != "UNKNOWN"].reset_index(drop=True)
    for season in SEASONS:
        t = cells(d[d.season != season])
        m = d.season == season
        d.loc[m, "ours"] = predict(t, d[m], True)
        d.loc[m, "flat"] = predict(t, d[m], False)
    for name in ("usual", "flat", "ours"):
        d[f"se_{name}"] = (d[name] - d.share) ** 2
        d[f"ae_{name}"] = (d[name] - d.share).abs()
    d["vs_usual"] = d.se_ours - d.se_usual
    d["vs_flat"] = d.se_ours - d.se_flat
    d.to_csv(safe_out(HERE / "snap_rows.csv.gz"), index=False)
    res = {}
    subsets = {"both_weeks": d, "last": d[d.slot == "last"], "penultimate": d[d.slot == "penultimate"]}
    subsets.update({f"last_{s}": g for s, g in d[d.slot == "last"].groupby("state")})
    for name, s in subsets.items():
        res[name] = {"n": len(s), "games": int(s.game_id.nunique()),
                     **{f"mse_{k}": float(s[f"se_{k}"].mean()) for k in ("usual", "flat", "ours")},
                     **{f"mae_{k}": float(s[f"ae_{k}"].mean()) for k in ("usual", "flat", "ours")},
                     "ours_minus_usual": interval(s, "vs_usual"), "ours_minus_flat": interval(s, "vs_flat")}
    res["pass"] = bool(res["both_weeks"]["ours_minus_usual"][2] < 0 and res["both_weeks"]["ours_minus_flat"][2] < 0)
    res["seasons_better_than_flat"] = int(sum(g.vs_flat.mean() < 0 for _, g in d.groupby("season")))
    safe_out(HERE / "score.json").write_text(json.dumps(res, indent=1))
    safe_out(HERE / "snap_table.json").write_text(json.dumps({"fit_seasons": [2016, 2025], "shrink_k": K, "rows": len(d), "cells": cells(d)}, indent=1))
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
