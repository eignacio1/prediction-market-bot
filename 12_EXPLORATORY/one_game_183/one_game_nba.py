"""One real NBA game through the game's own player code, three ways: today, the new total (182.7) alone, the new total plus PM_NBA_PACE_FOLLOW.
The game is the last one on or before 2026-01-31 in the 182.7 file (a rule, not a pick: April rosters are not a normal night). The spread is the engine's margin, which none of this moves.
Run: PYTHONPATH=src python 12_EXPLORATORY/one_game_183/one_game_nba.py <player_box dir> <team_box dir>"""
import sys

import numpy as np
import pandas as pd

from prediction_market_bot.nba_engine import engine_v2 as V, engine_v4 as V4, joint as J, live_v3 as L3, rest_of_game as R
from prediction_market_bot.nba_engine import follow_game as FG
from tables import S, load

p, s, e = load(sys.argv[1], sys.argv[2])

p = p.drop(columns=["season"], errors="ignore").merge(e[["game_id", "team", "season", "date"]], on=["game_id", "team"])
art = L3.load_frozen(L3.FROZEN)
params, _ = V4.build_model(art, V4.load_frozen(L3.V4_FROZEN, art))
game = s[s.date <= "2026-01-31"].sort_values(["date", "game_id"]).iloc[-1]
m, today = float(game.eng_margin), float(game.eng_total)
new = today + float(game.full_blend - game.ship)
n, seed = 100000, 183
print(f"{game.game_id} {game.away} at {game.home} {game.date}: engine margin {m:+.1f}, total today {today:.1f}, new total {new:.1f}, possessions {game.pa:.1f}")


def side_roster(team):
    before = p[(p.season == game.season) & (p.date < game.date) & (p.team == team)]
    here = p[(p.game_id == game.game_id) & (p.team == team)].person_id            # who dressed: the availability the live path knows
    g = before[before.person_id.isin(here)].groupby("person_id")
    a = g[["min"] + S].mean()[g.size() >= FG.MIN_GAMES].sort_values("min", ascending=False).head(10)
    t = e[(e.game_id == game.game_id) & (e.team == team)].iloc[0]
    return a, t


def run(total, pace_on):
    h, a = V.simulate(params, m, total, n, seed=seed)
    rng = np.random.default_rng(seed + 1)
    halves = R.periods_from_final(R.load_table(), h, a, m, total, seed=seed + 3)
    out = {"total points": (h + a).mean(), "home team total": h.mean(), "away team total": a.mean(), "home win %": 100 * (h > a).mean()}
    jd = {}
    for side, team, pts, opp, mean, opp_mean in (("home", game.home, h, a, (total + m) / 2, (total - m) / 2),
                                                 ("away", game.away, a, h, (total - m) / 2, (total + m) / 2)):
        x, t = side_roster(team)
        ros = J.JointRoster(tuple(str(i) for i in x.index), list(x["min"]), {k: list(x[k]) for k in S}, mean)
        ros = FG.follow(ros, mean, float(t.usual), (float(t.pa), float(t.usual_pa)) if pace_on else None)
        d = J.simulate_team(pts.astype(int), np.abs(h - a), ros, rng, J.JointParams(), opp_pts=opp, opp_mean_pts=opp_mean)
        jd[side] = d
        for k in S:
            out[f"{side} {k} (all players)"] = d.stat[k].mean(0).sum()
        out[f"{side} top player points"] = d.stat["points"][:, 0].mean()
        out[f"{side} top player rebounds"] = d.stat["rebounds"][:, 0].mean()
    return out, h, a, jd, halves


runs = [run(today, False), run(new, False), run(new, True)]
cols = ["today", "new total", "new total + pace"]
base = runs[0]
line_total, line_pts = round(float(base[0]["total points"])) - .5, round(float(base[0]["home top player points"])) - .5
for o, h, a, jd, halves in runs:
    o[f"parlay % (over {line_total} and home star over {line_pts})"] = 100 * ((h + a > line_total) & (jd["home"].stat["points"][:, 0] > line_pts)).mean()
    for key in ("1H", "H1", "first_half"):
        if isinstance(halves, dict) and key in halves:
            o["first half total"] = float(np.mean(halves[key][0] + halves[key][1]))
            break
print("periods keys:", list(halves) if isinstance(halves, dict) else type(halves))
print(pd.DataFrame({c: r[0] for c, r in zip(cols, runs)}).round(2).to_string())
