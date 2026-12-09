"""W156.3: EXP-NFLINPLAY-002 excludes and counts "a poll whose Q4 timer does not parse". The one finished game read had timer null, and the
unit during play has never been seen live (no key off the box, no live game to fetch), so this pins the exclusion as fixtures: a declared
unit with an unparseable timer writes no price, is counted `clock_unparseable` (not `clock_unverified`), still captures the raw timer, and
never voids a good game in the same poll. Mocked only: no network, no key, no box."""
import json
import sys
from datetime import timedelta
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import test_w142_6_nfl_apisports as base  # noqa: E402

r, ap, KO, _g, _pre_then = base.r, base.ap, base.KO, base._g, base._pre_then
T = KO + timedelta(hours=2, minutes=30)
BAD = [None, "", "abc", "7 min", "-1", "16", "99", "7:75", "1:2:3", "NaN"]


@pytest.mark.parametrize("sem", ["remaining", "elapsed"])
@pytest.mark.parametrize("timer", BAD)
def test_unparsed_q4_timer_is_excluded_and_counted(tmp_path, timer, sem):
    _, out = _pre_then(tmp_path, T, [_g(timer=timer)], env={"PM_NFL_INPLAY_TIMER": sem})
    assert out["rows"] == 0 and out["skips"] == {"clock_unparseable": 1}
    assert not list(tmp_path.glob("*_T5.jsonl"))
    assert out["recency"] != "CLOCK_UNVERIFIED"                      # the unit WAS declared; this is a payload problem


def test_bad_timer_game_does_not_void_a_good_game_in_the_same_poll(tmp_path):
    games = [_g(timer=None, gid=1), _g(timer="7", gid=2, home="Los Angeles Rams", away="Seattle Seahawks")]
    _, out = _pre_then(tmp_path, T, games)
    assert out["skips"].get("clock_unparseable") == 1 and out["rows"] > 0


def test_capture_keeps_the_raw_unparsed_timer(tmp_path):
    _pre_then(tmp_path, T, [_g(timer="garbage")])
    cap = [json.loads(x) for x in (tmp_path / "apisports_capture.jsonl").read_text().splitlines()]
    assert len(cap) == 1 and cap[0]["timer_raw"] == "garbage" and cap[0]["status"] == "Q4"


def test_finished_game_with_null_timer_is_not_a_poll_problem(tmp_path):
    _, out = _pre_then(tmp_path, T, [_g(status="FT", timer=None)])
    assert out["rows"] == 0 and "clock_unparseable" not in out["skips"]


def test_undeclared_unit_is_still_clock_unverified_not_unparseable(tmp_path):
    _, out = _pre_then(tmp_path, T, [_g(timer=None)], env={})
    assert out["recency"] == "CLOCK_UNVERIFIED" and out["skips"] == {"clock_unverified": 1}


@pytest.mark.parametrize("timer", BAD)
def test_secs_left_helpers_return_none_never_a_guess(timer):
    for sem in ("remaining", "elapsed"):
        assert ap.secs_left_q4("Q4", timer, sem) is None
        assert ap.secs_left_regulation("Q2", timer, sem) is None
