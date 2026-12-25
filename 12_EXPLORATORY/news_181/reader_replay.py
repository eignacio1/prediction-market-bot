"""W181.7: one real day per sport through the normal reader, printing the news time stamp the price would carry. Reader stamps, not prices:
the NBA and NHL engines need the server's event stores. NFL is nfl_replay.py. Run: python3.11 12_EXPLORATORY/news_181/reader_replay.py"""
import json, os, sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
os.environ.update(PM_MUSE_SNAPSHOT_VENDOR="on", PM_MUSE_SNAPSHOT_FAMILIES="nba:lineups")
from prediction_market_bot.archive_intake import snapshots as S  # noqa: E402
from prediction_market_bot.nba_engine import availability as AV  # noqa: E402
from prediction_market_bot.nhl_engine import board_draws_v1 as B  # noqa: E402


def nba(day="2026-12-25", as_of=datetime(2026, 12, 25, 19, 15, tzinfo=timezone.utc)):
    games = AV.lineup_rows(day)
    print("NBA", day, "games read:", None if games is None else len(games))
    for g in games or []:
        away, home = g["game_id"].rsplit("-", 3)[0].split("@")
        snap = AV.game_snapshot(games, away, home, day, as_of)
        if snap is None:
            print(" ", away, "@", home, "no row before as_of")
            continue
        out = sum(v == "out" for side in ("home", "away") for v in AV.statuses(snap, side, as_of).values())
        print(" ", away, "@", home, "lineup_at", snap["snapshot_at_utc"], "players out", out)


def nhl(day="2026-12-22"):
    d = S.vendored_dir("nhl", kind="goalies")
    f = None if d is None else d / f"goalies-{day}.jsonl"
    rows = [json.loads(x) for x in f.read_text().splitlines() if x.strip()] if f and f.is_file() else []
    print("NHL", day, "goalie rows:", len(rows), "stamps:", sorted({str(r.get("snapshot_at_utc")) for r in rows}))
    as_of = datetime(2026, 12, 22, 23, 0, tzinfo=timezone.utc)
    got = [B.starter_from_snapshot(rows, str(r.get("game_id")), as_of) for r in rows]
    print("  games with a goalie read before", as_of.strftime("%H:%MZ"), sum(x["present"] for x in got), "of", len(rows))


nba()
nhl()
