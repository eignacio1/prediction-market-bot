"""One real NFL game through the game's own player layer, PM_NFL_TEAM_FOLLOW off and on. Real players from games before the week, the market's
own spread and total; weather is a mild outdoor day. The game is the last completed one in the schedule file (a rule, not a pick).
Run: PYTHONPATH=src:tests python 12_EXPLORATORY/one_game_183/one_game_nfl.py <repo root holding exp_output>"""
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from test_nfl_v3_players import DA, StandInDraws, cond
from prediction_market_bot.nfl_engine import player_layer as PL

root = Path(sys.argv[1])
cache = root / "exp_output" / "NFL" / "passyds_cache"
sched = pd.read_parquet(cache / "games.parquet")
done = sched[sched.home_score.notna() & sched.spread_line.notna()].sort_values(["season", "week", "gameday", "game_id"])
g = done.iloc[-1]
season, week, home, away = int(g.season), int(g.week), g.home_team, g.away_team
line, total = float(g.spread_line), float(g.total_line)
usual = DA.usual_points(sched, home, away, season, week)
wk = PL.load_week_stats(cache, range(2018, season + 1), columns=PL.RUNTIME_COLS)
roster = DA.roster_asof(PL.load_frozen(Path("models")), wk, season, week)
dr = DA.nfl_game_draws(cond(wind_mph=5, temp_f=60, precip_mm=0), line, total, home, away, roster, "g", datetime.now(timezone.utc), n=60000,
                       seed=183, contract_cls=StandInDraws)
import os  # noqa: E402
os.environ[DA.TEAM_FOLLOW_SWITCH] = "1"
on = DA.team_follow(dr, line, total, usual)
exp = ((total + line) / 2, (total - line) / 2)
print(f"{season} week {week} {away} at {home}: line {line:+.1f} total {total}; expected points {exp[0]:.2f}/{exp[1]:.2f}, usual {usual and tuple(round(u, 2) for u in usual)}")
rows = {"total points": [float((x.home + x.away).mean()) for x in (dr, on)], "home team total": [float(x.home.mean()) for x in (dr, on)],
        "away team total": [float(x.away.mean()) for x in (dr, on)], "home win %": [100 * float((x.home > x.away).mean()) for x in (dr, on)]}
for stat in sorted({k[2] for k in dr.players}):
    for side in ("home", "away"):
        keys = [k for k in dr.players if k[0] == side and k[2] == stat]
        lead = max(keys, key=lambda k: dr.players[k].mean())
        rows[f"{side} lead {stat}"] = [float(x.players[lead].mean()) for x in (dr, on)]
rb = max((k for k in dr.players if k[0] == "home" and k[2] == "RSHYDS"), key=lambda k: dr.players[k].mean())
ov = np.floor(total)
rows["parlay % (over total and home lead rusher over his median)"] = [100 * float(((x.home + x.away > ov) & (x.players[rb] > np.median(dr.players[rb]))).mean())
                                                                     for x in (dr, on)]
print(pd.DataFrame(rows, index=["off", "on"]).T.round(3).to_string())
