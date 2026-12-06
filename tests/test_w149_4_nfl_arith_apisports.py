"""W149.4: EXP-NFLINPLAY-003 runner change behind PM_NFL_INPLAY_ARITH_SOURCE (default OFF). Plan: OFF is byte-identical to the base runner
(golden written by commit bd5e52a), ON writes the four T4NFL-ARITH cells Q1-Q4 off the same single call, HT / OT write nothing."""
import json
import sys
from datetime import timedelta
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "src"))
sys.path.insert(0, str(REPO / "tests" / "fixtures" / "w149_4"))
import driver as drv  # noqa: E402
import nfl_t5_dryrun as dr  # noqa: E402
import run_nfl_inplay_shadow as r  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nfl_apisports as ap  # noqa: E402

GOLDEN = REPO / "tests" / "fixtures" / "w149_4" / "golden_off"
OFF = {r.ENV_FLAG: "1", ap.TIMER_ENV: "remaining"}
ON = {**OFF, r.ARITH_ENV: "apisports"}


def _rows(root, name):
    p = root / name
    return [json.loads(x) for x in p.read_text().splitlines()] if p.exists() else []


def _same(got: str, want: str, name: str) -> None:
    """Row for row, key for key: every non-float value exactly, floats to 1e-9 (the golden is from a Mac, CI's libm may differ in the last
    digit of a price; nothing in the runner touches that math). Strings are compared as text, so an extra / renamed / re-ordered field fails."""
    def eq(x, y):
        if isinstance(x, float) and isinstance(y, float):
            return x == y or abs(x - y) <= 1e-9 * max(1.0, abs(x), abs(y))
        if isinstance(x, dict) and isinstance(y, dict):
            return list(x) == list(y) and all(eq(x[k], y[k]) for k in x)
        if isinstance(x, list) and isinstance(y, list):
            return len(x) == len(y) and all(eq(i, j) for i, j in zip(x, y))
        return x == y and type(x) is type(y)
    gl = [json.loads(z) for z in got.splitlines()] if name.endswith(".jsonl") else [json.loads(got)]
    wl = [json.loads(z) for z in want.splitlines()] if name.endswith(".jsonl") else [json.loads(want)]
    assert len(gl) == len(wl), name
    for i, (x, y) in enumerate(zip(gl, wl)):
        assert eq(x, y), f"{name} line {i}: {x} != {y}"


@pytest.fixture(autouse=True)
def _sha(monkeypatch):
    monkeypatch.setattr(r, "_git_sha", lambda: "fixture")


# ------------------------------------------------------------------ OFF is byte-identical (the fixture proof)
@pytest.mark.parametrize("extra", [{}, {r.ARITH_ENV: ""}, {r.ARITH_ENV: "espn"}, {r.ARITH_ENV: "0"}, {r.ARITH_ENV: "on"}])
def test_off_output_is_byte_identical_to_the_base_runner(tmp_path, extra):
    drv.run_day(r, tmp_path, {**OFF, **extra})
    got = drv.snapshot(tmp_path)
    want = {k[:-len(".golden")]: v for k, v in drv.snapshot(GOLDEN).items()}      # *.jsonl is git-ignored: the golden files carry a suffix
    assert sorted(got) == sorted(want)
    for name in want:
        if name == "pass_log.jsonl" or name.endswith(".jsonl") or name.endswith(".json"):
            _same(got[name], want[name], name)
        assert got[name].count("\n") == want[name].count("\n"), name


def test_off_writes_no_arith_or_flow_file(tmp_path):
    drv.run_day(r, tmp_path, OFF)
    assert not list(tmp_path.glob("*T4NFL*"))


# ------------------------------------------------------------------ the switch
def test_switch_is_off_unless_exactly_apisports():
    assert not r.arith_on({}) and not r.arith_on({r.ARITH_ENV: "1"}) and not r.arith_on({r.ARITH_ENV: "espn"})
    assert r.arith_on({r.ARITH_ENV: "apisports"}) and r.arith_on({r.ARITH_ENV: " ApiSports "})


def test_switch_does_nothing_on_the_espn_path(monkeypatch, tmp_path, capsys):
    """main() reads the arith switch only inside run_pass_apisports: with SOURCE unset the ESPN pass runs as before."""
    seen = {}
    monkeypatch.setattr(r, "run_pass", lambda root, io: seen.setdefault("espn", {"ok": 1}))
    monkeypatch.setattr(r, "run_pass_apisports", lambda *a, **k: seen.setdefault("ap", {}))
    monkeypatch.setenv(r.ENV_FLAG, "1")
    monkeypatch.delenv(r.SOURCE_ENV, raising=False)
    monkeypatch.setenv(r.ARITH_ENV, "apisports")
    r.main(["--root", str(tmp_path)])
    assert "espn" in seen and "ap" not in seen


# ------------------------------------------------------------------ ON: rows
@pytest.fixture(scope="module")
def on_day(tmp_path_factory):
    root = tmp_path_factory.mktemp("on")
    import run_nfl_inplay_shadow as rr
    rr._git_sha = lambda: "fixture"
    res = drv.run_day(rr, root, ON)
    return root, res


CELLS = ["nfl_moneyline", "nfl_spread", "nfl_game_total", "nfl_team_total"]


def test_on_writes_all_four_arith_cells_and_never_flow(on_day):
    root, _ = on_day
    for c in CELLS:
        assert _rows(root, f"{c}_T4NFL-ARITH.jsonl"), c
    assert not list(root.glob("*FLOW*"))


def test_on_arith_rows_cover_q1_to_q4_tagged_with_source_and_mode(on_day):
    root, _ = on_day
    rows = _rows(root, "nfl_moneyline_T4NFL-ARITH.jsonl")
    assert {x["quarter"] for x in rows} == {"Q1", "Q2", "Q3", "Q4"}
    for x in rows:
        assert x["source"] == "apisports" and x["mode"] == "arith_no_drive" and x["band"] == "T4NFL-ARITH"
        assert x["experiment"] == "EXP-NFLINPLAY-003" and x["drive_term"] == "off" and x["timer_semantics"] == "remaining"
        assert (x["possession"], x["yards_to_endzone"], x["down"]) == ("", None, 0)
        assert x["q4_overlaps_t5"] is (x["quarter"] == "Q4") and x["period"] == int(x["quarter"][1])
        assert x["line_pre_kickoff"] is True and x["pregame_margin"] == 6.5 and x["pregame_total"] == 47.5
        assert not any(k for k in x if "kelly" in k or "stake" in k or "order" in k)
    q1 = next(x for x in rows if x["quarter"] == "Q1")
    assert q1["secs_left_reg"] > 2700 and q1["q4_overlaps_t5"] is False


def test_on_team_total_keeps_its_declared_extension_mode(on_day):
    root, _ = on_day
    assert {x["mode"] for x in _rows(root, "nfl_team_total_T4NFL-ARITH.jsonl")} == {"team_total_ext_unvalidated_no_drive"}


def test_on_halftime_and_overtime_write_no_row_and_are_counted(on_day):
    root, _ = on_day
    passes = [json.loads(x) for x in (root / r.PASS_LOG).read_text().splitlines()]
    skips = {}
    for p in passes:
        for k, v in p["skips"].items():
            skips[k] = skips.get(k, 0) + v
    assert skips.get("halftime_abstain", 0) >= 1 and skips.get("overtime_abstain", 0) >= 1
    assert "not_q4" not in skips
    for c in CELLS:      # no ARITH row carries an HT / OT quarter
        assert {x["quarter"] for x in _rows(root, f"{c}_T4NFL-ARITH.jsonl")} <= {"Q1", "Q2", "Q3", "Q4"}


def test_on_q4_t5_rows_are_the_same_rows_the_off_run_writes(tmp_path):
    """T5 under the switch is the same test as without it: one Q4 poll, switch OFF vs ON, the T5 files are byte-identical."""
    out = {}
    for name, env in (("off", OFF), ("on", ON)):
        root = tmp_path / name
        tick = {"now": drv.KO + timedelta(minutes=160)}
        io = drv.make_io(r, tick)
        s = r.run_pass_apisports(root, io, run_id="ONE", env=env)
        assert s["live_games"] == 1 and io.live_calls == 1
        out[name] = root
    for c in CELLS:
        assert (out["off"] / f"{c}_T5.jsonl").read_bytes() == (out["on"] / f"{c}_T5.jsonl").read_bytes()
        assert not (out["off"] / f"{c}_T4NFL-ARITH.jsonl").exists() and _rows(out["on"], f"{c}_T4NFL-ARITH.jsonl")


def test_on_one_call_serves_both_experiments(on_day):
    root, res = on_day
    q4 = [x for x in _rows(root, "nfl_moneyline_T4NFL-ARITH.jsonl") if x["quarter"] == "Q4"]
    t5 = _rows(root, "nfl_moneyline_T5.jsonl")
    assert {x["ts_utc"] for x in q4} == {x["ts_utc"] for x in t5}          # same poll, same state: Q4 is one population
    polls = [json.loads(x) for x in (root / r.PASS_LOG).read_text().splitlines()]
    assert len(polls) == res["calls"]                                       # every polled pass spent exactly one API call


# ------------------------------------------------------------------ no price while the timer is undeclared
def test_on_without_a_declared_timer_writes_no_price(tmp_path):
    drv.run_day(r, tmp_path, {r.ENV_FLAG: "1", r.ARITH_ENV: "apisports"})
    assert not list(tmp_path.glob("*_T4NFL-ARITH.jsonl")) and not list(tmp_path.glob("*_T5.jsonl"))
    skips = {}
    for x in (tmp_path / r.PASS_LOG).read_text().splitlines():
        for k, v in json.loads(x)["skips"].items():
            skips[k] = skips.get(k, 0) + v
    assert skips.get("clock_unverified", 0) > 0
    assert (tmp_path / "apisports_capture.jsonl").exists()                   # the capture still records the raw timer


# ------------------------------------------------------------------ clock and cadence (pure)
@pytest.mark.parametrize("status,timer,sem,want", [
    ("Q1", "5", "remaining", 3000.0), ("Q2", "15", "remaining", 1800.0 + 900.0),
    ("Q3", "3:30", "remaining", 900.0 + 210.0), ("Q3", "3:30", "elapsed", 900.0 + 690.0), ("Q4", "7", "remaining", 420.0),
    ("Q4", "0", "remaining", 0.0), ("Q1", "7", "", None), ("Q1", "7", None, None), ("HT", "7", "remaining", None),
    ("OT", "7", "remaining", None), ("Q2", None, "remaining", None), ("Q2", "16", "remaining", None), ("Q2", "x", "remaining", None)])
def test_secs_left_regulation(status, timer, sem, want):
    assert ap.secs_left_regulation(status, timer, sem) == want


def test_secs_left_q4_unchanged():
    assert ap.secs_left_q4("Q4", "7", "remaining") == 420.0 and ap.secs_left_q4("Q3", "7", "remaining") is None


def test_poll_due_arith_is_six_minutes_across_the_window_and_off_is_unchanged():
    slate = [{"kickoff_utc": drv.KO.isoformat()}]
    t = drv.KO + timedelta(minutes=40)                       # Q1-Q2: COARSE (30 min) with the switch off
    last = t - timedelta(minutes=6)
    assert ap.poll_due(t, slate, last, [])[0] is False
    due, why, gap = ap.poll_due(t, slate, last, [], arith=True)
    assert (due, why, gap) == (True, "arith_six_min", 360.0)
    assert ap.poll_due(t, slate, t - timedelta(minutes=4), [], arith=True)[0] is False
    assert ap.poll_due(drv.KO - timedelta(minutes=1), slate, None, [], arith=True)[0] is False
    assert ap.poll_due(drv.KO + timedelta(hours=4.3), slate, None, [], arith=True)[0] is False
    assert ap.poll_due(drv.KO + timedelta(hours=4.2), slate, None, [], arith=True)[0] is True
    assert ap.poll_due(t, slate, last, [], arith=False) == ap.poll_due(t, slate, last, [])


def test_on_calls_are_exactly_six_minutes_apart_across_the_window(tmp_path):
    from datetime import datetime
    drv.run_day(r, tmp_path, ON)
    ts = [datetime.fromisoformat(json.loads(x)["ts_utc"]) for x in (tmp_path / r.PASS_LOG).read_text().splitlines()]
    assert ts[0] == drv.KO and ts[-1] <= drv.KO + timedelta(hours=4.25 + 3.4)      # window of game 1, then game 2 (16:25 ET) to its end
    assert {(b - a).total_seconds() for a, b in zip(ts, ts[1:])} == {360.0}


# ------------------------------------------------------------------ one budget (arithmetic is in the handoff; the test pins it)
def test_budget_simulation_with_both_on_fits_the_caps_on_a_13_game_sunday():
    # 13 games: 8 at 13:00 ET, 1 at 16:05, 3 at 16:25, 1 at 20:20 (UTC 18:00 / 21:05 / 21:25 / 01:20)
    from datetime import datetime, timezone
    u = timezone.utc
    ks = [datetime(2026, 12, 6, 18, 0, tzinfo=u)] * 8 + [datetime(2026, 12, 6, 21, 5, tzinfo=u)] + \
         [datetime(2026, 12, 6, 21, 25, tzinfo=u)] * 3 + [datetime(2026, 12, 7, 1, 20, tzinfo=u)]
    d0 = datetime(2026, 12, 6, 17, 0, tzinfo=u)
    both = dr.simulate_union(ks, d0, d0 + timedelta(hours=14), None, arith=True)
    t5 = dr.simulate_union(ks, d0, d0 + timedelta(hours=14), None)
    assert max(both.values()) <= ap.SOFT_CAP < ap.HARD_CAP
    assert max(both.values()) > max(t5.values())
    assert sum(both.values()) <= 120
