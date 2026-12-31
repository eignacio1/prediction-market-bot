"""W204 to W206: three repeats that written rules did not stop, now refused or alarmed by code. No network."""
import datetime as dt
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _c(when, msg):
    return {"commit": {"committer": {"date": when}, "message": msg}}


def test_muse_idle_sees_through_daily_reads():
    m, now = _load("muse_check"), dt.datetime(2026, 12, 31, 1, 30, tzinfo=dt.timezone.utc)
    reads = [_c("2026-12-30T23:01:00Z", "JOB T NBA read 3 2026-12-30 changed=yes games=6"), _c("2026-12-30T21:24:49Z", "BOARD 13 check 2026-12-30 13:22 PT: no unowned lane"),
             _c("2026-12-30T15:50:38Z", "BOARD EMPTY board v12 complete"), _c("2026-12-31T01:24:35Z", "board check 17:22 PT fetch flagged lanes to main board 14")]
    work = _c("2026-12-30T15:46:59Z", "BOARD JOB S-NFL DONE lane6 (board v12)")
    assert m.idle_finding(reads + [work], now).startswith("RED MUSE IDLE") and "15:46:59" in m.idle_finding(reads + [work], now)
    assert m.idle_finding(reads, now).startswith("RED MUSE IDLE")
    assert m.idle_finding(reads + [_c("2026-12-31T00:10:00Z", "BOARD 14 W1 nba rows=400")], now) is None


def test_a_wiring_block_names_the_number_it_moves_and_what_was_already_answered():
    p = _load("wave_preflight_check")
    now = json.loads((ROOT / "02_ARCHITECTURE_DESIGN/CONNECTION_MAP.json").read_text())["numbers"]["cells"][0]
    good = f"MAP: cells {now} to {now + 20}\nPRIOR: `scripts/connection_map.py` reads the cells\n"
    assert p.wiring_findings("W189.1", good) == []
    assert len(p.wiring_findings("W189.1", "SUBJECT: x\n")) == 2
    assert "the map says" in p.wiring_findings("W189.1", good.replace(f"cells {now} to", f"cells {now + 7} to"))[0]
    assert "does not raise" in p.wiring_findings("W189.1", good.replace(f"to {now + 20}", f"to {now}"))[0]
    assert "does not exist" in p.wiring_findings("W189.1", good.replace("scripts/connection_map.py", "scripts/no_such.py"))[0]


def test_the_short_scan_keeps_a_red_line_written_in_capitals():
    b = _load("scan_brief")
    rows = b.brief("MUSE WORK (idle = no job work for 3h; alarm-only):\nRED MUSE IDLE: no job work since 2026-12-30T15:49:45Z\n")
    assert rows == ["[MUSE WORK] RED MUSE IDLE: no job work since 2026-12-30T15:49:45Z"]
    assert b.brief("MUSE WORK (idle = no job work for 3h; alarm-only):\nmuse working\n") == []


def test_a_red_main_is_said_out_loud_and_a_cancelled_run_hides_nothing():
    m = _load("main_ci")
    r = lambda name, c, at, st="completed": dict(name=name, conclusion=c, status=st, created_at=at, head_sha="8e81020900")
    runs = [r("Test Suite", None, "4", "in_progress"), r("Test Suite", "cancelled", "3"), r("Test Suite", "failure", "2"), r("Test Suite", "success", "1"), r("Docs Guard", "success", "2")]
    assert m.verdict(runs).startswith("RED MAIN TESTS: Test Suite failure")
    assert m.verdict(runs[3:]) == "main tests green" and m.verdict([]).startswith("NOT CHECKED")
