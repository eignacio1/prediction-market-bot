"""W186.1 step 3: the stale-week check goes red on December 2026's real stop (the book held week 12 while weeks 13-15 finished)."""
import importlib.util
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("nfl_store_staleness", ROOT / "scripts" / "nfl_store_staleness.py")
S = importlib.util.module_from_spec(spec)
spec.loader.exec_module(S)

SCHEDULE = (ROOT / S.SCHEDULE).read_text()
STOPPED_BOOK = {"files": {f"2026_w{w:02d}.csv": {} for w in range(1, 13)}}   # manifest of 12-04, unchanged until 12-26


def _at(day: str) -> datetime:
    return datetime.fromisoformat(day + "T12:00:00+00:00").astimezone(timezone.utc)


def _book_line(day: str) -> str:
    ends = S.week_ends(SCHEDULE, 2026)
    return S.verdict("matchup book", S.book_weeks(STOPPED_BOOK, 2026), ends, _at(day))


def test_red_on_decembers_real_stop():
    assert "RED" not in _book_line("2026-12-09")          # week 13 just over: the Tuesday build may still be coming
    for day in ("2026-12-19", "2026-12-23", "2026-12-26"):
        line = _book_line(day)
        assert "RED" in line and "13" in line, line


def test_current_book_is_quiet_and_off_season_prints_nothing(tmp_path):
    ends = S.week_ends(SCHEDULE, 2026)
    assert S.verdict("matchup book", set(range(1, 19)), ends, _at("2026-12-26")).endswith("current")
    assert S.report(_at("2026-07-01"), SCHEDULE, STOPPED_BOOK, {}, tmp_path) == []


def test_old_store_is_red_and_an_absent_cache_is_said(tmp_path):
    lines = S.report(_at("2026-12-26"), SCHEDULE, STOPPED_BOOK, {"build_as_of": "2026-12-01T09:00:00Z"}, tmp_path)
    assert any(line.startswith("  RED event store") for line in lines)
    assert any("no live copy" in line for line in lines)
