"""The live call on ``parse_box``-shaped inputs against the offline states, every 2024-25 and 2025-26 game, plus its memory and imports.
PYTHONPATH=src python3 12_EXPLORATORY/nba_season_stakes/parity.py"""
import resource
import sys
import time
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build as B  # noqa: E402
from prediction_market_bot.nba_engine import season_stakes as SS  # noqa: E402

offline = pd.read_csv(B.HERE / "states.csv.gz")
for season in (2025, 2026):
    floor, _, results = B.box(season)
    _, prev, _ = B.box(season - 1)
    rows = {}
    for team, games in floor.items():
        for d, g in games:
            for n, m in g.items():
                rows.setdefault((team, n), []).append((d, {"min": m}))
    games = {i: dict(date=d, home=h, away=a, pts={h: hp, a: ap}) for i, (d, h, a, hp, ap) in enumerate(results)}
    inp = dict(games=games, player_rows=rows, prev_season={n: {"min": v[0], "games": v[1]} for n, v in prev.items()})
    bad = n = 0
    cache = {}
    for r in offline[offline.season == season].itertuples():
        if r.date not in cache:
            cache[r.date] = SS.from_inputs(inp, r.date)
        s = cache[r.date]
        n += 1
        bad += (s.state(r.home, r.date)["state"], s.state(r.away, r.date)["state"]) != (r.home_state, r.away_state)
    t = time.time()
    SS.shift("WAS", "BOS", f"{season}-04-01", None, inp)
    print(f"season {season}: {n} games, {bad} state mismatches, one live call {time.time() - t:.2f}s")
