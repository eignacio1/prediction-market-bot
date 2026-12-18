"""W161.4 item 1, NHL: correlation atlas on the 2025-26 regular season (all games before the 2026-11-06 floor): skater points x team goals, goals x team goals,
teammates' points (top 8 by ice time), team goals by period, home x away regulation goals. Realised vs the draws' normal-score correlation, game-clustered.
Run: PYTHONPATH=src python3 atlas_nhl.py <nhl_all.pkl> [--joint ID] [--out json]"""
import argparse, json, pickle, sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import atlas_lib as A
from prediction_market_bot.nhl_engine import player_layer_v1 as PL


def with_layer(gm, lg, joint_version="base"):
    kw = {} if joint_version == "base" else dict(joint_version=joint_version)
    return PL.add_player_layer(gm["d0"], skaters=gm["skaters"], goalies=gm["goalies"], league=lg, lam=gm["lam"], pp_goal_share=gm["pp"], seed=gm["gid"] % 99991, **kw)


def game_units(gm, g, w, rng, top=8):
    us = []
    ot = g.periods["OT"]
    reg = {"home": np.asarray(g.home, float) - np.asarray(ot[0], float), "away": np.asarray(g.away, float) - np.asarray(ot[1], float)}
    rl = lambda x: max(1, int(round(float(np.average(x, weights=w)))))
    for side in ("home", "away"):
        sk = gm["skaters"][side]
        real = gm["real_sk"][side]
        order = [s.pid for s in sorted(sk, key=lambda s: -s.ev_share) if s.pid in real][:top]
        tg, rg = reg[side], gm["real_reg"][side]
        for pid in order:
            pts, gls = np.asarray(g.players[(side, pid, "points")], float), np.asarray(g.players[(side, pid, "goals")], float)
            rg_, ra_ = real[pid]
            for pair, xd, xr in (("skater_pts_x_team_goals", pts, rg_ + ra_), ("skater_goals_x_team_goals", gls, rg_)):
                u = A.make_unit(pair, gm["gid"], xd, tg, xr, rg, xd >= 1, tg >= rl(tg), rng, w, f"{side}:{pid}")
                if u: us.append(u)
        for i, p1 in enumerate(order):
            for p2 in order[i + 1:]:
                x, y = np.asarray(g.players[(side, p1, "points")], float), np.asarray(g.players[(side, p2, "points")], float)
                u = A.make_unit("teammates_pts", gm["gid"], x, y, sum(real[p1]), sum(real[p2]), x >= 1, y >= 1, rng, w, f"{side}:{p1}|{p2}")
                if u: us.append(u)
        pr = gm["real_period"][side]
        for (a, b) in ((1, 2), (1, 3), (2, 3)):
            x = np.asarray(g.periods[a][0 if side == "home" else 1], float)
            y = np.asarray(g.periods[b][0 if side == "home" else 1], float)
            u = A.make_unit(f"team_goals_P{a}_x_P{b}", gm["gid"], x, y, pr[a - 1], pr[b - 1], x >= 1, y >= 1, rng, w, side)
            if u: us.append(u)
    u = A.make_unit("home_x_away_reg_goals", gm["gid"], reg["home"], reg["away"], gm["real_reg"]["home"], gm["real_reg"]["away"], reg["home"] >= rl(reg["home"]), reg["away"] >= rl(reg["away"]), rng, w, "game")
    if u: us.append(u)
    return us


def run(data, joint_version="base", n_boot=1000):
    units = []
    for gm in data["games"]:
        g = with_layer(gm, data["league"], joint_version)
        units += game_units(gm, g, None, np.random.default_rng(gm["gid"] % 100000))
    return dict(joint_version=joint_version, n_games=len(data["games"]), flags=data["flags"], pairs=A.summarize(units, n_boot)), units


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cache"); ap.add_argument("--joint", default="base"); ap.add_argument("--out")
    a = ap.parse_args()
    r, _ = run(pickle.load(open(a.cache, "rb")), a.joint)
    print(json.dumps(r, indent=1, default=float))
    if a.out: safe_out(a.out).write_text(json.dumps(r, indent=1, default=float))
