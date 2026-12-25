#!/usr/bin/env python3
"""W181.7 step 4: replay the football inactives through ``box_sources.nfl_availability`` with the switch on. No score is read.

    PYTHONPATH=src python3 12_EXPLORATORY/news_181/nfl_replay.py <dir holding the w*.parquet week stats and games.csv>
"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd

os.environ["PM_NFL_AVAILABILITY"] = "on"
from prediction_market_bot.board_draws import box_sources as B
from prediction_market_bot.nfl_engine import player_layer as PL
from prediction_market_bot.nfl_engine.draws_adapter import roster_asof

DAYS = ("2026-12-20", "2026-12-24", "2026-12-25")


def main(cache: Path, games_csv: Path) -> None:
    layer = PL.load_frozen(B.ROOT / "models")
    wk = PL.load_week_stats(cache, range(2018, 2027), columns=PL.RUNTIME_COLS)
    games = pd.read_csv(games_csv, usecols=["season", "week", "gameday", "gametime", "home_team", "away_team"])  # no score column is read
    games = games[games["season"] == 2026].copy()
    games.loc[games.home_team == "JAX", "home_team"] = "JAC"  # player_layer's code for Jacksonville
    games.loc[games.away_team == "JAX", "away_team"] = "JAC"
    rosters: dict = {}  # per week: roster_asof is slow
    for day in DAYS:
        rows = [json.loads(x) for x in (B.NFL_SNAPSHOTS / f"inactives-{day}.jsonl").read_text().splitlines() if x.strip()]  # ledger-read-ok: one day's file
        total = {"games": 0, "stamped": 0, "before_kickoff": 0, "names": 0, "matched": 0, "unmatched": 0}
        missed: list = []
        for r in rows:
            home, away = PL.TEAM_CODES[r["home_team"]], PL.TEAM_CODES[r["away_team"]]
            g = games[(games.home_team == home) & (games.away_team == away) & (games.gameday == day)]  # the file's day: Muse's game_id has had two formats
            if not len(g):
                print(f"  not in schedule: {r['game_id']}")
                continue
            g = g.iloc[0]
            kickoff = datetime.fromisoformat(f"{g.gameday}T{g.gametime}").replace(tzinfo=ZoneInfo("America/New_York")).astimezone(timezone.utc)
            seen = datetime.fromisoformat(r["snapshot_at_utc"].replace("Z", "+00:00"))
            week = int(g.week)
            if week not in rosters:
                rosters[week] = roster_asof(layer, wk, 2026, week)
            _, stamps = B.nfl_availability(rosters[week], seen + timedelta(seconds=1), home, away)
            note = dict(kv.split("=") for kv in stamps.get("availability", "").split(";")[1:])
            names = len(r.get("home_inactives") or []) + len(r.get("away_inactives") or [])
            total["games"] += 1
            total["names"] += names
            total["stamped"] += "availability_inactives" in stamps
            total["before_kickoff"] += seen < kickoff
            total["matched"] += int(note.get("matched", 0))
            total["unmatched"] += int(note.get("unmatched", 0))
            missed.append(f"{away}@{home} kickoff {kickoff:%m-%d %H:%MZ}, read {seen:%m-%d %H:%MZ}")
        print(day, json.dumps(total))
        for m in missed:
            print("  ", m)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
