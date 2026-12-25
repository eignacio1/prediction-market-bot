"""GG-2181 on real 2025-26 box scores: is Harden still on LAC and Davis on DAL on 1 March 2026, rule off and on?

Usage: PYTHONPATH=src python3 roster_2026_check.py   (needs _cache/build.pkl from repro_177.py)
"""
import os
import pickle
from pathlib import Path

from prediction_market_bot.nba_engine import who_plays as WP
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F

b = pickle.loads((Path(__file__).resolve().parent / "_cache" / "build.pkl").read_bytes())
pb = b["pb"][b["pb"].season == b["pb"].season.max()]
day = {str(g): d for g, d in zip(b["sid"].index, b["sid"].game_date)}
pl = {}
for r in pb.itertuples():
    mins = str(r.minutes)
    if mins in ("", "nan", "None"):
        continue
    m, _, s = mins.partition(":")
    val = float(m) + (float(s) if s else 0.0) / 60.0
    if val <= 0:
        continue
    d = str(day[str(r.game_id)])[:10]
    name = f"{r.first_name} {r.family_name}"
    pl.setdefault((r.team_tricode, name), []).append(
        (d, dict(name=name, min=val, points=float(r.points), rebounds=float(r.rebounds_total), assists=float(r.assists),
                 threes=float(r.three_pointers_made))))
for switch in ("off", "on"):
    os.environ[WP.ROSTER_SWITCH] = switch
    fc = WP.roster_rule(F.NBAEngineProps({}, pl, {}))
    for team, who in (("LAC", "James Harden"), ("DAL", "Anthony Davis")):
        print(f"rule {switch}: {who} on the {team} props roster on 2026-03-01: {who in [n for _, n, _ in fc.roster(team, '2026-03-01')]}")
