"""W183.1 step 5: the game's roster minutes beside the prop price's tonight minutes, same player, last ten games in a props box.json.
No injury feed on either side. Run: PYTHONPATH=src python minutes_ten.py <box.json>"""
import json, sys
from datetime import datetime, timezone
import numpy as np
from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name
from prediction_market_bot.nba_engine import player_credit as PC, who_plays as WP
from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2, nba_engine_props_forecaster as F

box = json.loads(open(sys.argv[1]).read())
games, pl = F.parse_box(box)
fc = C2.NBAEnginePropsC2(games, pl, {}, None, C2.parse_attempts(box))
fc.out_lookup = lambda *_a: ()
consts, rates = PC.load_consts(), WP.load_prior()["rates"]
diffs, only_game, only_prop = [], 0, 0
ten = sorted(games.values(), key=lambda g: (g["date"], g["home"]))[-10:]
for g in ten:
    for side in ("home", "away"):
        team = g[side]
        ros, _ = fc.team_means(team, g["date"], {"game_date": g["date"], "home": g["home"], "away": g["away"]}, datetime.now(timezone.utc))
        mine = {norm_name(n): float(m) for m, n, _ in ros}
        got, _n = PC.team_tonight(team, g["date"], pl, consts, None, None, rates)
        theirs = {norm_name(n): v for n, v in got.items()}
        both = mine.keys() & theirs.keys()
        diffs += [mine[n] - theirs[n]["min_if"] for n in both]
        only_game += len(mine.keys() - theirs.keys())
        only_prop += sum(1 for n in theirs.keys() - mine.keys() if theirs[n]["exp_min"] >= 10)
d = np.abs(diffs)
print(f"games {len(ten)} ({ten[0]['date']} to {ten[-1]['date']}); players in both {len(d)}")
print(f"mean gap {d.mean():.2f} min; 1+ min {int((d >= 1).sum())}; 3+ min {int((d >= 3).sum())}; 6+ min {int((d >= 6).sum())}")
print(f"mean signed (game - prop) {np.mean(diffs):+.2f}; only in the game roster {only_game}; only in the prop price with 10+ expected minutes {only_prop}")

# which one is nearer what he then played: every game from 2026-11-01, players in both who played
e1, e2 = {}, {}
for gid, g in games.items():
    if g["date"] < "2026-11-01":
        continue
    for side in ("home", "away"):
        team = g[side]
        ros, _ = fc.team_means(team, g["date"], {"game_date": g["date"], "home": g["home"], "away": g["away"]}, datetime.now(timezone.utc))
        got, _n = PC.team_tonight(team, g["date"], pl, consts, None, None, rates)
        theirs = {norm_name(n): v for n, v in got.items()}
        played = {norm_name(r["name"]): r["min"] for r in g["teams"][team]}
        for m, n, _ in ros:
            k = norm_name(n)
            if k in theirs and k in played:
                e1.setdefault(gid, []).append(abs(float(m) - played[k]))
                e2.setdefault(gid, []).append(abs(theirs[k]["min_if"] - played[k]))
a, b = np.concatenate([e1[g] for g in e1]), np.concatenate([e2[g] for g in e1])
per = np.array([sum(e2[g]) - sum(e1[g]) for g in e1]); cnt = np.array([len(e1[g]) for g in e1])
rng = np.random.default_rng(183); ix = rng.integers(0, len(per), (2000, len(per)))
lo, hi = np.percentile(per[ix].sum(1) / cnt[ix].sum(1), [10, 90])
print(f"from 2026-11-01: games {len(per)}, player games {len(a)}; miss vs minutes played: game roster {a.mean():.3f}, prop price {b.mean():.3f}; prop - game {b.mean()-a.mean():+.3f} [80% {lo:+.3f}, {hi:+.3f}]")
