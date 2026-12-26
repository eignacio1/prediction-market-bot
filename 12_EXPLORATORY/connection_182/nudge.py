"""One game, one foundation input nudged: which prices move? (operator 2026-12-25 17:35 PT). Illustrative inputs (the test fixture's teams and rates), not a real MIN-OKC price.

    PYTHONPATH=src:tests python 12_EXPLORATORY/connection_182/nudge.py"""
import test_w160_2a_nba_board_draws as T
from prediction_market_bot.board_draws import price as PR
from prediction_market_bot.board_draws.legs import Leg
from prediction_market_bot.nba_engine import board_draws_nba as B

import dataclasses
import inspect


def leg(name, **kw):
    f = {x.name for x in dataclasses.fields(Leg)}
    base = {k: None for k, p in inspect.signature(Leg).parameters.items() if p.default is inspect._empty}
    base.update({k: v for k, v in dict(ticker=name, yes=True, **kw).items() if k in f})
    return Leg(**base)


P = dict(kind="player", side="home", player="JTATUM")
LEGS = {"winner": leg("ml", kind="ml", side="home"), "spread": leg("sp", kind="spread", side="home", line=5), "game total 245.5": leg("tot", kind="total", line=246),
        "game total 230.5": leg("tot2", kind="total", line=231), "team total": leg("tt", kind="team_total", side="home", line=118), "win margin 1-10": leg("wm", kind="winmargin", side="home", line=1, hi=10),
        "star points": leg("pts", stat="points", line=25, **P), "star rebounds": leg("reb", stat="rebounds", line=6, **P), "star assists": leg("ast", stat="assists", line=6, **P),
        "star threes": leg("3s", stat="threes", line=3, **P)}
JOINTS = {"over + star points": ("game total 230.5", "star points"), "winner + over": ("winner", "game total 230.5"), "winner + star points + team total": ("winner", "star points", "team total")}


def book(row):
    g = B.build_game_draws(T._inp(row=row, seed=7, usual_pts=(114.0, 114.0)), T._model(n=40000))
    out = {k: PR.price_leg(g, v)["p"] for k, v in LEGS.items()}
    for k, names in JOINTS.items():
        r = PR.price_joint(g, [LEGS[n] for n in names])
        out[k] = r["p_all"]
    return out


a, b = book(T.ROW), book(dict(T.ROW, mu_poss=T.ROW["mu_poss"] + 3))
print(f"{'pace +3 possessions a team':36} before  after  move")
for k in a:
    print(f"{k:36} {100 * a[k]:5.1f}c {100 * b[k]:5.1f}c {100 * (b[k] - a[k]):+5.1f}c")
print("moved by 0.5c or more:", sum(abs(b[k] - a[k]) >= .005 for k in a), "of", len(a))
