"""W142.3 (GG-2044): build the dated NFL matchup book for the v3 challenger from the nflverse event store. OFF THE BOX ONLY.

usage: python3 -E scripts/nfl_build_matchup_book_v3.py [--store exp_output/NFL_EVENTS] [--out data/nfl/matchup_book_v3] [--schedule games.parquet|csv]

Reads raw/pbp/pbp_<season>.parquet for 2022..now (needs RAM a 1 GB box does not have) and the latest schedule snapshot, writes one CSV per
COMPLETE (season, week) plus manifest.json. Rewrites only files whose bytes changed. Inputs are downloaded data: read only, never executed.
Run by .github/workflows/nfl_event_store.yml; the live book (filter_data/nfl_team_games.csv) is not read or written.
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.nfl_engine import matchup_book_v3 as mb  # noqa: E402


def read_schedule(path: Path) -> pd.DataFrame:
    # ledger-read-ok: nflverse schedule snapshot (~2 MB), off-box build input, not a ledger
    return pd.read_parquet(path) if path.suffix == ".parquet" else pd.read_csv(path)


def run(store: Path, out: Path, schedule: Path, now: datetime) -> dict:
    pbp_files = sorted((store / "raw" / "pbp").glob("pbp_*.parquet")) or sorted((store / "raw" / "pbp").glob("play_by_play_*.parquet"))
    pbp_files = [p for p in pbp_files if int(p.stem.rsplit("_", 1)[1]) >= mb.FIRST_SEASON]
    if not pbp_files:
        raise SystemExit(f"no pbp files under {store}/raw/pbp")
    # ledger-read-ok: nflverse pbp, column-pruned, read only by the off-box workflow build (never the 1 GB box), not a ledger
    pbp = pd.concat([pd.read_parquet(p, columns=mb.PBP_COLS) for p in pbp_files], ignore_index=True)
    sched = read_schedule(schedule)
    games = pbp.groupby("game_id").agg(season=("season", "first"), week=("week", "first"), game_date=("game_date", "max")).reset_index()
    ok, why = mb.complete_weeks(games, sched, now)
    frames = mb.build_weeks(pbp, ok)
    src = {"pbp_files": [p.name for p in pbp_files], "schedule_file": schedule.name, "license": "nflverse CC-BY-4.0",
           "pbp_last_game_date": str(pbp.game_date.max())}
    res = mb.write_weeks(frames, out, source=src, built_utc=now.strftime("%Y-%m-%dT%H:%M:%SZ"))
    res["incomplete_weeks"] = {f"{s}_w{w:02d}": r for (s, w), r in sorted(why.items())}
    res["weeks"] = len(frames)
    return res


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--store", default="exp_output/NFL_EVENTS")
    ap.add_argument("--out", default=str(mb.BOOK_DIR))
    ap.add_argument("--schedule", default=None, help="games.parquet/csv; default: newest raw/schedules snapshot in the store")
    a = ap.parse_args(argv)
    store = Path(a.store)
    sched = Path(a.schedule) if a.schedule else (sorted((store / "raw" / "schedules").glob("schedules_*.parquet")) or [None])[-1]
    if sched is None:
        raise SystemExit("no schedule snapshot: refusing to guess which weeks are complete")
    res = run(store, Path(a.out), sched, datetime.now(timezone.utc))
    print(json.dumps({k: (v if k != "written" else f"{len(v)} files") for k, v in res.items()}, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
