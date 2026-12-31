#!/usr/bin/env python3
"""The saved feeds the replays read: Kalshi's public live data for three finished games, kept in ``_raw/`` (not in git).
usage: pull.py"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / "src"))
from prediction_market_bot.c1_signal_ingestion import kalshi_live as kx  # noqa: E402

WANT = {"NBA": ("26DEC28CLEBOS", datetime(2026, 12, 29, 2, tzinfo=timezone.utc)),
        "NHL": ("26DEC28EDMWSH", datetime(2026, 12, 29, 2, tzinfo=timezone.utc)),
        "NFL": (None, datetime(2026, 12, 28, 2, tzinfo=timezone.utc))}

io = kx.KalshiLive()
for sport, (want, at) in WANT.items():
    games = io.games(sport, at, back_h=12.0, ahead_h=2.0)
    print(sport, [g.event_ticker for g in games])
    pick = [g for g in games if want is None or g.event_ticker.endswith(want)][:1 if want else 3]
    for g in pick:
        d = {"event_ticker": g.event_ticker, "milestone_id": g.milestone_id, "home_id": g.home_team_id, "away_id": g.away_team_id,
             "start": g.start.isoformat(), "stats": io.game_stats(g.milestone_id)}
        out = HERE / "_raw" / f"{sport}_{g.event_ticker.split('-', 1)[1]}.json"
        out.write_text(json.dumps(d))
        print(" ", out.name, out.stat().st_size, list(d["stats"].keys()), list((d["stats"].get("pbp") or {}).keys()))
