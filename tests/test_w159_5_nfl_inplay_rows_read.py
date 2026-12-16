"""W159.5 (GG-2037): scripts/nfl_inplay_rows_read.py -- the read-only box task `nfl_inplay_rows_read`.

It must (1) count rows per cell per game day split by source, (2) put a Sunday slate that runs past 00:00Z on ONE game day, (3) read the
installed crontab's PM_NFL_INPLAY* settings and flag a duplicate in-play line, (4) print the raw timer values the clock unit is read from,
(5) print NO price, score or outcome, and (6) be an allowlisted task that writes nothing.
"""
from __future__ import annotations

import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str, rel: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


rr = _load("nfl_inplay_rows_read", "scripts/nfl_inplay_rows_read.py")
SECRET_PRICE = 0.987654321    # a value that would show up if a price or score were printed


def _row(ts, source="apisports", quarter="Q2", game=7, market="nfl_spread", band="T4NFL-ARITH"):
    r = {"ts_utc": ts, "market_type": market, "band": band, "p_yes": SECRET_PRICE, "score_h": 31, "score_a": 28, "api_game_id": game}
    if source:
        r["source"] = source
    if quarter:
        r["quarter"] = quarter
    return r


def _write(root: Path, name: str, rows):
    root.mkdir(parents=True, exist_ok=True)
    (root / name).write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_game_day_puts_a_late_slate_on_one_day():
    assert rr.game_day("2026-12-13T17:00:00+00:00") == "2026-12-13"
    assert rr.game_day("2026-12-14T06:59:00+00:00") == "2026-12-13"      # end of the cron window: still Sunday's slate
    assert rr.game_day("2026-12-14T17:00:00+00:00") == "2026-12-14"
    assert rr.game_day("not a time") == ""


def test_counts_per_cell_day_and_source(tmp_path):
    root = tmp_path / "shadow"
    _write(root, "nfl_spread_T4NFL-ARITH.jsonl",
           [_row("2026-12-13T18:10:00+00:00", quarter="Q1", game=1), _row("2026-12-13T19:10:00+00:00", quarter="Q2", game=2),
            _row("2026-12-14T02:30:00+00:00", quarter="Q4", game=3), _row("2026-12-14T18:10:00+00:00", quarter="Q1", game=4),
            _row("2026-12-14T18:12:00+00:00", source=None, quarter=None, game=5)])
    _write(root, "nfl_spread_T5.jsonl", [_row("2026-12-14T02:31:00+00:00", quarter=None, band="T5", game=3)])
    _write(root, "apisports_capture.jsonl", [{"ts_utc": "2026-12-14T02:30:00+00:00", "api_id": 3, "status": "Q4", "timer_raw": "7",
                                              "home_total": 31, "away_total": 28}])
    _write(root, "pass_log.jsonl", [{"ts_utc": "2026-12-14T02:30:00+00:00", "recency": "OK", "rows": 2, "skips": {"clock_unverified": 3}, "arith_switch": "on"}])
    cells = rr.read_cells(root)
    c = cells[("nfl_spread", "T4NFL-ARITH", "2026-12-13")]
    assert (c["rows"], c["apisports"], c["other"], len(c["games"])) == (3, 3, 0, 3)     # the 02:30Z row is still 12-13's slate
    assert dict(c["quarters"]) == {"Q1": 1, "Q2": 1, "Q4": 1}
    d = cells[("nfl_spread", "T4NFL-ARITH", "2026-12-14")]
    assert (d["rows"], d["apisports"], d["other"]) == (2, 1, 1)                          # the ESPN-era row has no source key
    assert cells[("nfl_spread", "T5", "2026-12-13")]["rows"] == 1
    assert ("nfl_moneyline", "T4NFL-ARITH", "2026-12-13") not in cells
    assert rr.read_capture(root)["2026-12-13"]["timers"] == {"7": 1}
    p = rr.read_passes(root)["2026-12-13"]
    assert p["skips"]["clock_unverified"] == 3 and p["arith_switch"] == 1


def test_report_has_no_price_or_score_and_summarises_the_last_day(tmp_path):
    root = tmp_path / "shadow"
    _write(root, "nfl_spread_T4NFL-ARITH.jsonl", [_row("2026-12-20T19:00:00+00:00")])
    _write(root, "nfl_moneyline_T4NFL-ARITH.jsonl", [_row("2026-12-20T19:00:00+00:00", market="nfl_moneyline", source=None, quarter=None)])
    _write(root, "apisports_capture.jsonl", [{"ts_utc": "2026-12-20T19:00:00+00:00", "api_id": 1, "status": "Q1", "timer_raw": "14", "home_total": 7, "away_total": 3}])
    out = rr.report(root, 3, "", tmp_path / "missing_budget.json")
    assert "14(x1)" in out
    assert "T4NFL-ARITH  1/4 cells with an apisports row, 2/4 with any row" in out
    assert "T4NFL-FLOW   0/4" in out and "NO SCORE" in out
    assert "0.987" not in out and "31" not in out.replace("2026-12-20", "") .replace("T4NFL", "")   # neither the price nor the score leaks
    assert "budget.json: not found" in out


def test_crontab_env_and_duplicate_line_flag():
    one = "*/2 17-23,0-6 * * * ( flock -n 9 || exit 0; cd /opt/x && PM_NFL_INPLAY=1 PM_NFL_INPLAY_SOURCE=apisports BOT_ENV=paper python scripts/run_nfl_inplay_shadow.py ) 9>/tmp/l"
    env = rr.installed_env("# comment run_nfl_inplay_shadow.py\n" + one + "\n")
    assert env["_lines"] == 1 and env["PM_NFL_INPLAY_SOURCE"] == {"apisports"} and "PM_NFL_INPLAY_TIMER" not in env
    two = rr.installed_env(one + "\n" + one.replace("PM_NFL_INPLAY_SOURCE=apisports ", "") + "\n")
    assert two["_lines"] == 2
    out = rr.report(Path("/nonexistent_root_w159_5"), 3, one, Path("/nonexistent_budget.json"))
    assert "PM_NFL_INPLAY_TIMER: not set" in out and "PM_NFL_INPLAY_SOURCE = apisports" in out


def test_budget_line(tmp_path):
    b = tmp_path / "budget.json"
    b.write_text(json.dumps({"day_utc": "2026-12-20", "used": 60, "log": ["live=all"] * 5}))
    assert "used 60 of plan 100" in rr.read_budget(b)


def test_is_an_allowlisted_read_only_task():
    bt = _load("box_tasks", "scripts/box_tasks.py")
    cmd = bt.TASKS["nfl_inplay_rows_read"]
    assert cmd.endswith("scripts/nfl_inplay_rows_read.py")
    assert not any(w in cmd for w in (">", " install", " uninstall", "rm ", "crontab -"))
    src = (ROOT / "scripts" / "nfl_inplay_rows_read.py").read_text()
    assert not re.search(r"open\([^)]*['\"][wa]b?['\"]", src) and "write_text" not in src and "kelly" not in src.lower()
