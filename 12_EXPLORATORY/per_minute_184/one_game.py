"""W184.4: one real matchup through the shared game's player code, PM_NBA_TRIES off then on: ``box_sources._tries`` on the props
forecaster's rosters, ``follow_game``, ``joint.simulate_team``. The same random draws both times. The engine's margin and total are a
STAND-IN (the two teams' season points for and against from box.json; this Mac has no current team store), identical both times.
Nobody is ruled out. PYTHONPATH=../../src:../../scripts python one_game.py <dir holding box.json> > ONE_GAME.txt"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from prediction_market_bot.board_draws import box_sources as BS
from prediction_market_bot.board_draws.producers import parse_game
from prediction_market_bot.nba_engine import engine_v2 as V, follow_game as FG, joint as J, live_v3 as L3, engine_v4 as V4
from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2

DATE, AS_OF, HOME, AWAY, N = "2026-12-23", datetime(2026, 12, 23, 18, tzinfo=timezone.utc), "TOR", "WAS", 100000


def main(props_raw: Path) -> None:
    os.environ.pop("PM_NBA_TRIES", None)
    box = json.loads((props_raw / "box.json").read_text())
    games = V2.season_rows(box)

    def avg(team: str, own: bool) -> float:
        return float(np.mean([sum(r["points"] for r in x["rows"]) for x in games if x["team" if own else "opp"] == team]))

    exp = {HOME: (avg(HOME, True) + avg(AWAY, False)) / 2, AWAY: (avg(AWAY, True) + avg(HOME, False)) / 2}
    margin, total = exp[HOME] - exp[AWAY], exp[HOME] + exp[AWAY]
    art = L3.load_frozen(L3.FROZEN)
    params, _ = V4.build_model(art, V4.load_frozen(L3.V4_FROZEN, art))
    src = BS.NbaBoxSource("x", str(props_raw))
    fc = src._forecaster(AS_OF)
    game = parse_game("nba", f"26DEC23{AWAY}{HOME}", None)
    parsed = {"game_date": DATE, "home": HOME, "away": AWAY}
    sides = {}
    for side, team in (("home", HOME), ("away", AWAY)):
        ros, mu = fc.team_means(team, DATE, parsed, AS_OF)
        sides[side] = (tuple(n for _, n, _ in ros), [m for m, _, _ in ros], {s: list(mu[s]) for s in J.STATS})
    assert src._tries(game, DATE, AS_OF, fc, sides) is None
    os.environ["PM_NBA_TRIES"] = "1"
    on, stamp = src._tries(game, DATE, AS_OF, fc, sides)
    after = {s: (sides[s][0], on[s][0], on[s][1]) for s in sides}

    def run(players):
        h, a = V.simulate(params, margin, total, N, seed=184)
        rng = np.random.default_rng(185)
        out = {}
        for side, team, pts, opp in (("home", HOME, h, a), ("away", AWAY, a, h)):
            names, mpg, mu = players[side]
            own = float(np.mean([sum(r["points"] for r in x["rows"]) for x in games if x["team"] == team]))
            ros = FG.follow(J.JointRoster(names, mpg, mu, own), exp[team], own, None)
            opp_team = AWAY if side == "home" else HOME
            out[side] = J.simulate_team(pts.astype(int), np.abs(h - a), ros, rng, J.JointParams(), opp_pts=opp, opp_mean_pts=exp[opp_team])
        return h, a, out

    h0, a0, before = run(sides)
    h1, a1, then = run(after)
    print(f"{AWAY} at {HOME} {DATE}. box.json to {max(x['date'] for x in games)}. stamp: {stamp}")
    print(f"team margin {margin:+.1f} and total {total:.1f} (stand-in); game draws identical off and on: {bool((h0 == h1).all() and (a0 == a1).all())}")
    for side, team in (("away", AWAY), ("home", HOME)):
        print(f"\n{team}: player, expected points / rebounds / assists / threes, off -> on; then chance of his points line")
        for j, name in enumerate(sides[side][0]):
            x, y = before[side].stat, then[side].stat
            line = max(int(round(x["points"][:, j].mean())), 1)
            cells = "  ".join(f"{s[:3]} {x[s][:, j].mean():5.1f}->{y[s][:, j].mean():5.1f}" for s in J.STATS)
            print(f"  {name:24s} {cells}   {line}+ pts {100 * (x['points'][:, j] >= line).mean():4.1f}%->{100 * (y['points'][:, j] >= line).mean():4.1f}%")
    i = int(np.argmax(before["home"].stat["points"].mean(0)))
    k = int(np.argmax(then["home"].stat["assists"].mean(0)))
    star, passer = sides["home"][0][i], sides["home"][0][k]
    pl, al = int(round(before["home"].stat["points"][:, i].mean())), int(round(before["home"].stat["assists"][:, k].mean()))
    over = round(total)
    for label, run_ in (("off", (h0, a0, before)), ("on", (h1, a1, then))):
        h, a, d = run_
        legs = (h + a >= over) & (d["home"].stat["points"][:, i] >= pl) & (d["home"].stat["assists"][:, k] >= al)
        print(f"\nparlay {label}: total {over}+ AND {star} {pl}+ points AND {passer} {al}+ assists: {100 * legs.mean():.2f}%", end="")
    print()


if __name__ == "__main__":
    main(Path(sys.argv[1]))
