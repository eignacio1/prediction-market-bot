"""Does a better team price reach the players in hockey, football and baseball? Illustrative inputs through each sport's real player code.

    PYTHONPATH=src:tests python 12_EXPLORATORY/connection_182/nudge_other_sports.py"""
import glob
import json

import numpy as np

import test_w160_4a_nhl_player_layer as H
from prediction_market_bot.mlb_engine.sim import simulate
from prediction_market_bot.nfl_engine import player_layer as PL
from prediction_market_bot.nhl_engine import board_draws_v1 as B


def show(name, team, player):
    print(f"{name:34} team {100 * (team[1] / team[0] - 1):+5.1f}%  player {100 * (player[1] / player[0] - 1):+5.1f}%  passes on {(player[1] / player[0] - 1) / (team[1] / team[0] - 1):.2f}")


def nhl(mult):
    r = H._row()
    r["f5_h"] *= mult
    d = B.emit_game_draws(H.FIT, r, game_id="TOR-COL-2026-12-10", as_of=H.AS_OF, features_as_of=H.FEAT, n=200000, seed=7, snapshot_rows=H.SNAP)
    e = H._lay(d)
    return d.home.mean(), {s: e.players[("home", "h0", s)].mean() for s in ("goals", "assists", "shots") if ("home", "h0", s) in e.players}


a, b = nhl(1.0), nhl(1.1)
for s in a[1]:
    show(f"NHL top skater {s}", (a[0], b[0]), (a[1][s], b[1][s]))

fs = sorted(glob.glob("models/**/*nfl*player*layer*.json", recursive=True) + glob.glob("src/prediction_market_bot/nfl_engine/*player*.json"))
for f in fs:
    art = json.load(open(f))
    for k, m in (art.get("stats") or {}).items():
        c = m.get("coef")
        if c and len(c) >= 3:
            up = (24.2 + 3) / (22.0 + 3)
            print(f"NFL {k:12} passes on {(up ** c[2] - 1) / .1:.2f}  enabled {m.get('enabled')}  ({f.split('/')[-1]})")

LG = np.array([.22, .085, .14, .043, .004, .03, .478])
up = LG.copy(); up[1:6] *= 1.05; up[6] = 1 - up[:6].sum()
x, y = (simulate(np.tile(r, (2, 2, 9, 1)), np.array([22., 22.]), 60000, 5) for r in (LG, up))
print({k: v.shape for k, v in x.items()})
for k in ("hits", "tb", "rbi", "hrs"):
    show(f"MLB leadoff {k}", (x["home_runs"].mean(), y["home_runs"].mean()), (x[k][..., 0].mean(), y[k][..., 0].mean()))
