"""W180.5: simulate every cached game under one version of the player layer. Team goals are drawn once per game from the seed alone, so every
version allocates the same goals. One output file per call.

    python3 evaluate.py CACHE OUT.pkl '{"role":1,"who":1,"split":1,"pos":1,"h":2,"g":1}' N_DRAWS STEP SEASON [SEASON ...]
"""
import dataclasses
import glob
import json
import os
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from prediction_market_bot.nhl_engine import player_layer_v1 as PL  # noqa: E402
from prediction_market_bot.nhl_engine.player_usage_nhl import league_with_usage, position_priors, usage  # noqa: E402


STORE = os.environ.get("NHL_EVENTS_DIR", str(Path(__file__).resolve().parents[2] / "exp_output/NHL_EVENTS"))


U = {}


def team_goals(rec, n):
    """{side: (regulation goals, overtime goal credited to players)}."""
    rng = np.random.default_rng(rec["gid"])
    reg = {s: rng.poisson(rec["lam"][s], n) for s in ("home", "away")}
    tie = reg["home"] == reg["away"]
    home_wins = rng.random(n) < 0.5
    in_game = rng.random(n) >= (rec["p_so"] or 0.33)
    return {"home": (reg["home"], (tie & home_wins & in_game).astype(int)), "away": (reg["away"], (tie & ~home_wins & in_game).astype(int))}


def run_side(rec, side, v, games, n, goals):
    sd = rec["sides"][side]
    sk, lg = sd["skaters"], rec["league"]
    sizes = {k + "_x": v.get(k + "_x", 1.0) for k in ("m_shooting", "m_volume", "m_assist")}
    if v.get("split"):
        lg = league_with_usage(lg, sizes)
    else:
        lg = dataclasses.replace(lg, **{k: getattr(lg, k) * sizes[k + "_x"] for k in ("m_shooting", "m_volume", "m_assist")})
    if v.get("pos"):
        sk = [dataclasses.replace(s, prior=rec["priors"].get("defense" if sd["pos"][int(s.pid)] == "D" else "forwards")) for s in sk]
    aff = None
    if v.get("role") or v.get("who"):
        key = (rec["gid"], side, v.get("h", 2))
        if key not in U:                                   # g only rescales the affinity, so it is applied after the cache
            U[key] = usage([int(s.pid) for s in sk], sd["history"], games, half_life=key[2], g=1.0)
        u = dict(U[key])
        u["aff_ev"], u["aff_pp"] = u["aff_ev"] ** v.get("g", 1.0), u["aff_pp"] ** v.get("g", 1.0)
        if v.get("role"):
            sk = [dataclasses.replace(s, ev_share=float(u["ev"][i]), pp_share=float(u["pp"][i]) if u["pp"] is not None else s.pp_share)
                  for i, s in enumerate(sk)]
        if v.get("who"):
            aff = (u["aff_ev"], u["aff_pp"])
    reg, ot = goals[side]
    seed = [rec["gid"], side == "home"]
    a = PL.allocate_side(reg, sk, lg, lg.pp_goal_share, np.random.default_rng(seed), 0.0, aff)
    o = PL.allocate_ot(ot, sk, lg, np.random.default_rng(seed + [175]), aff)
    return sk, {s.pid: {k: a[s.pid][k] + o[s.pid][k] for k in ("goals", "assists")} for s in sk}, lg


def load(cache):
    games = {}
    for f in sorted(glob.glob(f"{cache}/role_*.pkl")):
        games.update(pickle.load(open(f, "rb"))["games"])
    box = pd.concat([pd.read_parquet(f"{STORE}/box_players_{y}.parquet", columns=["season", "group", "toi_s", "goals", "assists", "sog"])
                     for y in range(2021, 2027)], ignore_index=True)
    return games, box


def frame(cache, v, n, step, seasons, games, box):
    rows = []
    for season in seasons:
        priors = position_priors(box[box.season >= season - 1], season)
        if (cache, season) not in U:
            U[(cache, season)] = pickle.load(open(f"{cache}/inputs_{season}.pkl", "rb"))
        for rec in U[(cache, season)][::step]:
            rec["priors"] = priors
            goals = team_goals(rec, n)
            for side in ("home", "away"):
                sd = rec["sides"][side]
                sk, al, lg = run_side(rec, side, v, games, n, goals)
                actual_game = games.get(rec["gid"], {}).get(sd["team"])
                at = {} if actual_game is None else {int(p): j for j, p in enumerate(actual_game[0])}
                for s in sk:
                    pid = int(s.pid)
                    a = sd["actual"].get(pid)
                    if a is None:
                        continue
                    gd, ad = al[s.pid]["goals"], al[s.pid]["assists"]
                    pts = gd + ad
                    r = dict(season=season, date=rec["date"], gid=rec["gid"], team=sd["team"], pid=pid, pos=sd["pos"][pid], toi10=sd["toi10"][pid],
                             ppg10=sd["ppg10"][pid], p_g1=(gd >= 1).mean(), p_a1=(ad >= 1).mean(), p_p1=(pts >= 1).mean(), p_p2=(pts >= 2).mean(),
                             e_g=gd.mean(), e_a=ad.mean(), e_toi=sd["toi10"][pid],
                             e_sog=PL._shrunk(s.shots, s.toi_min, lg.m_volume, lg.shots_per_min) * sd["toi10"][pid] / 60.0,
                             e_ppshare=s.pp_share, goals=a["goals"], assists=a["assists"], sog=a["sog"], toi=a["toi"])
                    j = at.get(pid)
                    if j is not None:
                        r["ev_sec"], r["pp_sec"] = float(actual_game[1][j]), float(actual_game[2][j])
                        r["team_pp_sec"] = float(actual_game[2].sum()) / 5.0
                    rows.append(r)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    cache, out, spec, n, step = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    frame(cache, json.loads(spec), n, step, [int(x) for x in sys.argv[6:]], *load(cache)).to_pickle(safe_out(Path(out).resolve()))
