"""The 30 teams as of the morning of a date, from this season's ESPN schedule file (scores only; no 2026-27 box release exists, so no
floor-time read is made). Every team under 50 games is PLAYING by rule. PYTHONPATH=src python3 .../tonight.py [2026-12-24]"""
import sys
from pathlib import Path

import pandas as pd

from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code
from prediction_market_bot.nba_engine import season_stakes as SS

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402


def main(day):
    e = pd.read_parquet("exp_output/NBA_EVENTS/raw/espn_schedule/espn_schedule_2027.parquet")
    e = e[(e.status_type_completed == True) & (e.season_type == 2)]  # noqa: E712
    et = pd.to_datetime(e.date, utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d")
    results = [(d, kalshi_code(h), kalshi_code(a), float(hs), float(as_)) for d, h, a, hs, as_ in
               zip(et, e.home_abbreviation, e.away_abbreviation, e.home_score, e.away_score)]
    s = SS.Season(SS.season_of(day), results, {}, {})
    lines = [f"Morning of {day}: state of all 30 teams ({len([r for r in s.results if r[0] < day])} games read).",
             "team record games_left state"]
    for t in sorted(SS.TEAMS):
        x = s.state(t, day)
        lines.append(f"{t} {x['w']}-{x['l']} {x['left']} {x['state']}")
    text = "\n".join(lines)
    print(text)
    safe_out("nba_season_stakes/teams_today.txt").write_text(text + "\n")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2026-12-24")
