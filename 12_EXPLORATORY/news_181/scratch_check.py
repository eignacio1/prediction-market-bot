#!/usr/bin/env python3
"""W181.7: read the scratch lists of ten finished games and count how many absent recent skaters they name. No score is read.

    PYTHONPATH=src python3 12_EXPLORATORY/news_181/scratch_check.py
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from prediction_market_bot.nhl_engine import who_plays_nhl as W

DAY, N_GAMES, BACK_DAYS = "2026-12-22", 10, 12


def dressed(game_id: int) -> dict:
    """{team abbrev: {skater id}} from one box score."""
    b = W._get(f"{W.NHL_API}/gamecenter/{game_id}/boxscore")
    return {b[f"{s}Team"]["abbrev"]: {p["playerId"] for g in ("forwards", "defense") for p in b["playerByGameStats"][f"{s}Team"][g]}
            for s in ("home", "away")}


def main() -> None:
    now = datetime.now(timezone.utc)
    games = [g for g in W._get(f"{W.NHL_API}/score/{DAY}")["games"] if g["gameState"] == "OFF"][:N_GAMES]
    ids = {g["id"] for g in games}
    rows = [r for r in W.scratch_rows(DAY, now) if r["game_id"] in ids]
    previous: dict = {}
    for k in range(1, BACK_DAYS + 1):
        day = (datetime.fromisoformat(DAY) - timedelta(days=k)).strftime("%Y-%m-%d")
        for g in W._get(f"{W.NHL_API}/score/{day}")["games"]:
            if g["gameState"] == "OFF":
                for team, who in dressed(g["id"]).items():
                    if len(previous.setdefault(team, [])) < 5:
                        previous[team].append(who)
    absent = named = 0
    for g in games:
        listed = {r["player_id"] for r in rows if r["game_id"] == g["id"]}
        for team, tonight in dressed(g["id"]).items():
            gone = set().union(*previous.get(team, [set()])) - tonight
            absent += len(gone)
            named += len(gone & listed)
    both = sum(1 for g in games if len({r["team"] for r in rows if r["game_id"] == g["id"]}) == 2)
    print(f"games={len(games)} scratch_rows={len(rows)} games_with_a_list_for_both_sides={both}")
    print(f"skaters who dressed in the last 5 games and not tonight={absent}; named on the scratch list={named}")


if __name__ == "__main__":
    main()
