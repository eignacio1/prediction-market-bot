"""W144.2: scripts/slate_gap_read.py. Fixture tree only; nothing touches a venue or the box."""
import json
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import slate_gap_read as sg  # noqa: E402


def _w(p: Path, rows):
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w") as fh:
        for r in rows:
            fh.write(json.dumps(r) + "\n")


def _tree(tmp: Path):
    arch = [{"series_ticker": "KXNBASPREAD", "event_ticker": "KXNBASPREAD-26NOV%02dAAABBB" % d, "ticker": "KXNBASPREAD-26NOV%02dAAABBB-AAA5" % d}
            for d in (8, 12, 13, 14, 15)]
    _w(tmp / "exp_output" / "PRICE_ARCHIVE" / "prices_2026-11-08.jsonl", arch)
    # shadow rows: 8, 12, 13, 14 (not 15)
    _w(tmp / "exp_output" / "PREGAME_SHADOW" / "NBA_NBA_SPREAD_T1.jsonl",
       [{"event_ticker": "KXNBASPREAD-26NOV%02dAAABBB" % d} for d in (8, 12, 13, 14)])
    # router log starts 11-12: events for 12 and 13 only
    _w(tmp / "logs" / "arm_orders" / "orders.jsonl",
       [{"event": "arm_skip", "ts": "2026-11-12T06:05:35Z", "event_ticker": "KXNBASPREAD-26NOV12AAABBB"},
        {"event": "arm_order", "ts": "2026-11-13T06:05:35Z", "event_ticker": "KXNBASPREAD-26NOV13AAABBB"}])


def test_causes_sum_to_gap_and_are_first_match(tmp_path):
    _tree(tmp_path)
    res = sg.build(tmp_path, date(2026, 11, 6), date(2026, 11, 18), {"espn_403": (date(2026, 11, 15), date(2026, 11, 15))})
    r = res["rows"][("NBA", "spread")]
    assert (r["archive"], r["shadow"], r["router"], r["gap"]) == (5, 4, 2, 3)
    assert r["causes"] == {"before_router_log": 1, "shadow_row_no_arm_event": 1, "no_shadow_espn_403": 1}
    assert sum(r["causes"].values()) == r["gap"]


def test_unknown_is_a_named_bucket_and_window_bounds(tmp_path):
    _tree(tmp_path)
    res = sg.build(tmp_path, date(2026, 11, 6), date(2026, 11, 14), {})   # 11-15 outside the window: not counted
    r = res["rows"][("NBA", "spread")]
    assert r["archive"] == 4 and r["causes"] == {"before_router_log": 1, "shadow_row_no_arm_event": 1}
    res = sg.build(tmp_path, date(2026, 11, 6), date(2026, 11, 18), {})
    assert res["rows"][("NBA", "spread")]["causes"]["no_shadow_unknown"] == 1


def test_runner_log_skips_summed_by_day(tmp_path):
    (tmp_path / "logs").mkdir()
    (tmp_path / "logs" / "nba_pregame_shadow_t2.log").write_text(
        "run_id=20261202T031600Z ledger_dir=x\nwritten: {}\nskipped: {'NBA_SPREAD:no_kickoff': 40, 'NBA_TOTAL:no_kickoff': 8, 'NBA_TOTAL:no_book': 1}\n")
    s = sg.skip_counts_by_day(tmp_path / "logs")
    assert s["2026-12-02"] == {"no_kickoff": 48, "no_book": 1}


def test_reader_writes_nothing(tmp_path, capsys):
    _tree(tmp_path)
    before = sorted(str(p) for p in tmp_path.rglob("*"))
    assert sg.main(["--root", str(tmp_path), "--from", "2026-11-06", "--to", "2026-11-18", "--list"]) == 0
    assert sorted(str(p) for p in tmp_path.rglob("*")) == before
    assert "before_router_log" in capsys.readouterr().out
