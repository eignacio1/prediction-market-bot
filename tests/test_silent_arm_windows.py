"""W142.4 / GG-2042: silent-arm windows follow the job's cron schedule (a once-a-day job is not SILENT for most of the day)."""
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

from prediction_market_bot.pregame_shadow import cron_schedule as cs
from prediction_market_bot.pregame_shadow.silent_arms import (
    CRON_BINDING, SPECS, ArmInput, evaluate_arm, scheduled_runs, window_sweep)

REPO = Path(__file__).resolve().parents[1]
U = lambda *a: datetime(*a, tzinfo=timezone.utc)

# 12-03: the combo RFQ job ran at 18:17Z and wrote at 18:29Z (the GG-2042 ledger). Tonight's NBA slate tips 00:00Z-03:30Z.
LAST_ROW = U(2026, 12, 3, 18, 29)
GAMES = [U(2026, 12, 4, 0, 0), U(2026, 12, 4, 2, 30), U(2026, 12, 4, 3, 30),
         U(2026, 12, 5, 0, 0), U(2026, 12, 5, 2, 30)]     # last two: the 12-04 evening slate, served by the 12-04 18:17Z run
EARLIER = [U(2026, 12, 3, 0, 0), U(2026, 12, 3, 2, 30)]


def _rfq(now, last):
    runs = scheduled_runs(REPO, "combo_rfq_demo", now)
    return evaluate_arm(ArmInput(SPECS["combo_rfq_demo"], EARLIER + GAMES, last, runs=runs), now)


def test_combo_rfq_at_1340z_is_not_silent():
    # the GG-2042 false positive: 19.2h after the last row, 3 games started in the last 12h, previous run wrote
    r = _rfq(U(2026, 12, 4, 13, 40), LAST_ROW)
    assert r["status"] == "ok", r["text"]


def test_combo_rfq_after_a_missed_1817z_run_is_silent():
    r = _rfq(U(2026, 12, 4, 20, 0), LAST_ROW)         # 18:17Z run came due (1h grace passed at 19:17), no new row
    assert r["status"] == "silent", r["text"]
    assert "12-04 18:17Z" in r["text"]


def test_combo_rfq_inside_the_grace_hour_is_not_silent_yet():
    assert _rfq(U(2026, 12, 4, 18, 40), LAST_ROW)["status"] == "ok"      # the 18:17 run is still finishing


def test_combo_rfq_run_that_wrote_is_ok():
    assert _rfq(U(2026, 12, 4, 20, 0), U(2026, 12, 4, 18, 29))["status"] == "ok"


def test_combo_rfq_run_with_no_games_ahead_is_idle():
    spec = SPECS["combo_rfq_demo"]
    now = U(2026, 12, 4, 20, 0)
    r = evaluate_arm(ArmInput(spec, [U(2026, 12, 7, 0, 0)], LAST_ROW, runs=scheduled_runs(REPO, "combo_rfq_demo", now)), now)
    assert r["status"] == "idle"


def test_per_run_arm_with_unreadable_cron_is_unknown_not_red():
    r = evaluate_arm(ArmInput(SPECS["combo_rfq_demo"], GAMES, LAST_ROW, runs=None), U(2026, 12, 4, 20, 0))
    assert r["status"] == "unknown"


def test_inplay_game_before_the_first_run_of_the_day_is_not_a_miss():
    # 17-06Z poller: an NFL game that started 13:30Z had no run to serve it before 17:00Z
    now = U(2026, 12, 6, 16, 30)
    runs = scheduled_runs(REPO, "nfl_inplay_shadow", now)
    r = evaluate_arm(ArmInput(SPECS["nfl_inplay_shadow"], [U(2026, 12, 6, 13, 30)], None, runs=runs), now)
    assert r["status"] == "idle", r["text"]
    # but a game that started inside the polling hours with no rows is still silent
    now = U(2026, 12, 6, 19, 0)
    runs = scheduled_runs(REPO, "nfl_inplay_shadow", now)
    r = evaluate_arm(ArmInput(SPECS["nfl_inplay_shadow"], [U(2026, 12, 6, 17, 30)], None, runs=runs), now)
    assert r["status"] == "silent"


def test_every_probe_has_a_cron_binding_or_a_stated_reason():
    assert set(CRON_BINDING) == set(SPECS), "a new probe must declare its cron line (or None with a reason in the comment)"


def test_no_probe_window_disagrees_with_its_schedule_today():
    """The sweep: a window shorter than the longest wait between scheduled runs reads SILENT on a healthy job."""
    bad = [r for r in window_sweep(REPO) if r["verdict"] in ("FALSE_ALARM_RISK", "unparsable")]
    assert not bad, bad


def test_sweep_would_have_caught_the_combo_rfq_window():
    spec = SPECS["combo_rfq_demo"]
    rows = {r["key"]: r for r in window_sweep(REPO)}
    assert rows["combo_rfq_demo"]["max_gap_h"] == 24.0 and spec.window_h + spec.lead_h < 24.0   # why a plain window was wrong
    assert rows["combo_rfq_demo"]["verdict"] == "per_run"


def test_cron_parser_basics():
    assert cs.parse_line("17 18 * * * cmd") == ({17}, {18}, set(range(7)))
    assert cs.parse_line("*/2 17-23,0-6 * * * cmd")[1] == set(range(0, 7)) | set(range(17, 24))
    assert cs.parse_line("3-58/5 0-5 * * * cmd")[0] == set(range(3, 59, 5))
    assert cs.parse_line("10 14 * 3-10 * cmd") is None          # month-restricted lines are not guessed
    assert cs.parse_line("# 17 18 * * * cmd") is None
    assert cs.parse_line("PATH=/usr/bin") is None
    runs = cs.runs_between([("f", "17 18 * * 1 cmd")], U(2026, 12, 1), U(2026, 12, 8))   # Mondays only
    assert runs == [U(2026, 12, 7, 18, 17)]


def test_draft_cron_files_are_not_installed_lines():
    assert all("draft" not in p.name.lower() for p in cs.cron_files(REPO))
