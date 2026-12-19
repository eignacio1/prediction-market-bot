"""W165.3: the four box keys that returned nothing on the 12-19 04Z run, each fixed at its cause. Fixtures only: no box, no network."""
import importlib.util
import json
import os
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "12_EXPLORATORY" / "props_parlays"))

import board_draws_produce as BDP  # noqa: E402
import box_keys_smoke as SM  # noqa: E402
import box_tasks as BT  # noqa: E402
from prediction_market_bot.board_draws import box_sources as BS, producers as PR  # noqa: E402

UTC = timezone.utc


def _load(path, name):
    sp = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


class Tips:
    def __init__(self, tips):
        self.tips = tips

    def tip_for(self, g):
        return self.tips.get(g.event)


# ------------------------------------------------------------------------------------------------ (a) next slate
def test_next_slate_takes_the_earliest_untipped_date_and_ignores_the_horizon():
    as_of = datetime(2026, 12, 19, 4, 8, tzinfo=UTC)
    src = Tips({"26DEC18BOSNYK": as_of - timedelta(hours=5), "26DEC18LALDEN": as_of - timedelta(hours=2),      # 12-18: tipped
                "26DEC19ATLMIA": as_of + timedelta(hours=14), "26DEC19CHIBOS": as_of + timedelta(hours=17),   # 12-19: the next slate
                "26DEC20DALDEN": as_of + timedelta(hours=40)})                                                 # a later date is not it
    skipped = Counter()
    gs = BDP.slate("nba", list(src.tips), src, as_of, 1.0, skipped, next_slate=True)       # horizon 1 h: next-slate must not care
    assert [g.event for g in gs] == ["26DEC19ATLMIA", "26DEC19CHIBOS"] and skipped["outside_next_slate"] == 3
    assert BDP.slate("nba", list(src.tips), src, as_of, 1.0, Counter()) == []                # the horizon mode, unchanged, sees nothing at 04Z + 1 h


def test_next_slate_passes_over_a_part_tipped_date_and_orders_dates_by_time_not_by_text():
    as_of = datetime(2026, 12, 31, 23, 0, tzinfo=UTC)
    src = Tips({"26DEC31BOSNYK": as_of - timedelta(hours=1), "26DEC31LALDEN": as_of + timedelta(hours=2),   # 12-31 has begun: passed over
                "27JAN01ATLMIA": as_of + timedelta(hours=20), "27JAN02CHIBOS": as_of + timedelta(hours=44)})
    gs = BDP.slate("nba", list(src.tips), src, as_of, 30, Counter(), next_slate=True)
    assert [g.event for g in gs] == ["27JAN01ATLMIA"]


def test_next_slate_with_nothing_untipped_is_a_named_skip_not_an_error():
    as_of = datetime(2026, 12, 19, 4, 8, tzinfo=UTC)
    sk = Counter()
    assert BDP.slate("nba", ["26DEC18BOSNYK"], Tips({"26DEC18BOSNYK": as_of - timedelta(hours=3)}), as_of, 30, sk, next_slate=True) == []
    assert sk["no_untipped_date"] == 1


def test_the_props_store_default_is_where_the_props_runner_writes_tips_json(monkeypatch, capsys):
    """The 04Z dry run said no_tip for all 31 NBA events: --props-raw pointed at exp_output/NBA_ENGINE_PROPS, a directory nothing writes."""
    seen = {}
    monkeypatch.setattr(BS, "build_source", lambda sport, **kw: seen.update(kw) or Tips({}))
    monkeypatch.setattr(BDP, "open_events", lambda sport: [])
    assert BDP.main(["--sport", "nba", "--dry-run", "--next-slate"]) == 0
    assert seen["props_raw"].endswith(os.path.join("data", "raw", "nba_props")) and seen["next_slate"] is True
    assert '"next_slate": true' in capsys.readouterr().out
    for f in ("scripts/run_nba_engine_props_shadow.py", "scripts/nba_combo_shadow.py"):         # the writers' own default is the same directory
        assert 'ROOT / "data" / "raw" / "nba_props"' in (ROOT / f).read_text()
    assert 'exp_output" / "NBA_ENGINE_PROPS' not in (ROOT / "12_EXPLORATORY/board_anchor/engine_draws.py").read_text()


# ------------------------------------------------------------------------------------------------ (b) NFL ladder age
def _archive(tmp_path, run_ts):
    d = tmp_path / "PRICE_ARCHIVE"
    d.mkdir()
    rows = [{"run_ts": run_ts, "series_ticker": s, "ticker": f"{s}-26DEC19SEAPHI-{k}", "floor_strike": v, "yes_bid_dollars": "0.48", "yes_ask_dollars": "0.52"}
            for s, k, v in (("KXNFLSPREAD", "SEA3", 3.5), ("KXNFLTOTAL", "44", 44.5))]
    (d / "prices_2026-12-18.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return d


def test_nfl_ladder_age_bound_is_45_min_live_and_36_h_for_the_next_slate(tmp_path):
    d = _archive(tmp_path, "2026-12-18T03:45:00Z")                                              # the archiver's last Friday 0-3Z pull
    as_of = datetime(2026, 12, 19, 4, 8, tzinfo=UTC)
    game = PR.Game("nfl", "26DEC19SEAPHI", "SEA", "PHI", as_of + timedelta(hours=14))
    live = BS.build_source("nfl", archive_dir=str(d)).ladders_at(game, as_of)
    assert live["KXNFLSPREAD"] == [] and live["KXNFLTOTAL"] == [] and live["_newest"] is None   # the cause of no_ladder: 24 h old, bound 45 min
    nxt = BS.build_source("nfl", archive_dir=str(d), next_slate=True).ladders_at(game, as_of)
    assert len(nxt["KXNFLSPREAD"]) == 1 and len(nxt["KXNFLTOTAL"]) == 1 and nxt["_newest"] == datetime(2026, 12, 18, 3, 45, tzinfo=UTC)
    assert BS.build_source("nfl", archive_dir=str(d), next_slate=True).max_quote_age_s == BS.MAX_QUOTE_AGE_NEXT_SLATE_S > BS.MAX_QUOTE_AGE_S


def test_nfl_ladder_never_reads_a_row_after_as_of(tmp_path):
    d = _archive(tmp_path, "2026-12-19T05:00:00Z")                                              # in the 12-18 file but stamped after as_of: refused
    game = PR.Game("nfl", "26DEC19SEAPHI", "SEA", "PHI", datetime(2026, 12, 19, 18, tzinfo=UTC))
    lad = BS.build_source("nfl", archive_dir=str(d), next_slate=True).ladders_at(game, datetime(2026, 12, 19, 4, 8, tzinfo=UTC))
    assert lad["KXNFLSPREAD"] == []


# ------------------------------------------------------------------------------------------------ (c) board_anchor
def test_coverage_walks_days_in_order_and_drops_the_archive_day_cache_at_each_new_day(tmp_path, monkeypatch):
    COV = _load("12_EXPLORATORY/board_anchor/coverage.py", "cov165")
    games = [dict(sport="nba", suffix="26OCT20CCCDDD", tip="2026-10-21T03:00:00Z"), dict(sport="nba", suffix="26NOV02AAABBB", tip="2026-11-03T00:00:00Z"),
             dict(sport="nba", suffix="26OCT20EEEFFF", tip="2026-10-21T05:00:00Z")]
    monkeypatch.setattr(COV, "nba_games", lambda repo: games)
    monkeypatch.setattr(COV, "nfl_games", lambda repo: [])
    monkeypatch.setattr(COV, "event_tickers", lambda *a, **k: {g["suffix"]: {f"KXNBAGAME-{g['suffix']}-X"} for g in games})
    order, clears = [], []
    monkeypatch.setattr(COV.Q, "quotes_at", lambda tk, dec, **k: order.append(dec[:10]) or [])
    monkeypatch.setattr(COV.Q, "clear_cache", lambda: clears.append(1))
    COV.main([str(tmp_path), "--repo", str(ROOT)])
    assert order == sorted(order) and len(clears) == 2                                           # two distinct decision days, two clears


def test_acceptance_with_no_built_game_reports_instead_of_crashing(tmp_path):
    ACC = _load("12_EXPLORATORY/board_anchor/acceptance.py", "acc165")
    cov = tmp_path / "cov.json"
    cov.write_text(json.dumps(dict(floor="2026-11-06T01:03:00Z", games=[])))
    out = ROOT / "12_EXPLORATORY" / "board_anchor" / "_w165_3_test_out.json"
    try:
        ACC.main([str(tmp_path), str(cov), "--out", str(out)])                                   # was ValueError: zero-size array to reduction np.max
        r = json.loads(out.read_text())
    finally:
        out.unlink(missing_ok=True)
    assert r["n_games"] == 0 and r["anchor_seconds_max"] is None and r["maxrss_mb"] > 0


def test_acceptance_stops_loudly_before_the_scope_would_kill_it(tmp_path, monkeypatch):
    ACC = _load("12_EXPLORATORY/board_anchor/acceptance.py", "acc165b")
    monkeypatch.setattr(ACC, "RSS_LIMIT_MB", 0.0)
    monkeypatch.setattr(ACC, "settlements", lambda g, c: {})
    cov = tmp_path / "cov.json"
    cov.write_text(json.dumps(dict(floor="2026-11-06T01:03:00Z", games=[dict(sport="nba", suffix="26OCT20CCCDDD", tip="2026-10-21T00:00:00Z",
                                                                             decision="2026-10-20T23:00:00Z", tickers=[])])))
    with pytest.raises(MemoryError, match="self-limit"):
        ACC.main([str(tmp_path), str(cov), "--out", str(tmp_path / "unused.json")])


def test_run_accept_prints_its_failures(tmp_path):
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    r = subprocess.run([sys.executable, str(ROOT / "12_EXPLORATORY/board_anchor/run_accept.py"), "mlb"], capture_output=True, text=True, env=env, cwd=tmp_path)
    assert r.returncode == 1 and "[run_accept] FAILED in stage" in r.stdout and "Traceback" in r.stdout        # an exception is printed to stdout, not silent


# ------------------------------------------------------------------------------------------------ (d) props / parlays
@pytest.fixture
def fenced():
    """A scratch dir inside 12_EXPLORATORY (the fence refuses writes anywhere else)."""
    import shutil
    d = ROOT / "12_EXPLORATORY" / "props_parlays" / "out" / "_w165_3_test"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir(parents=True)
    yield d
    shutil.rmtree(d, ignore_errors=True)


@pytest.fixture
def PRUN():
    import run as PRUN_
    PRUN_.STOP_AT[0] = None
    yield PRUN_
    PRUN_.STOP_AT[0] = None


def test_collect_stops_at_the_whole_run_deadline_and_reports_what_is_left(fenced, PRUN):
    PRUN.STOP_AT[0] = time.time() - 1
    recs, prog = PRUN.collect(lambda p: None, [dict(sport="nba", suffix="26OCT20CCCDDD", tip="2026-10-21T00:00:00Z")], str(fenced / "nba.jsonl"), 3300, 0)
    assert recs == [] and prog == dict(universe=1, collected_now=0, not_collected=1)


def test_combo_listing_is_checkpointed_and_a_rerun_skips_it(fenced, monkeypatch, PRUN):
    calls = []
    monkeypatch.setattr(PRUN.PC, "paged", lambda fetch, path, params, max_pages=0: calls.append(params["series_ticker"]) or [])
    a = PRUN.combo_survey(None, {}, 5, 10, cache_dir=str(fenced))
    n = len(calls)
    assert n == len(PRUN.ppl.COMBO_SERIES) and a["incomplete"] == []
    PRUN.combo_survey(None, {}, 5, 10, cache_dir=str(fenced))
    assert len(calls) == n                                                                         # the listing came from the cache
    PRUN.combo_survey(None, {"x": 1}, 5, 10, cache_dir=str(fenced))                              # a different universe is a different key
    assert len(calls) == 2 * n


def test_combo_listing_defers_to_the_next_night_when_the_deadline_is_near(fenced, monkeypatch, PRUN):
    PRUN.STOP_AT[0] = time.time() + 10
    monkeypatch.setattr(PRUN.PC, "paged", lambda *a, **k: pytest.fail("must not start a listing with 10 s left"))
    r = PRUN.combo_survey(None, {}, 5, 10, cache_dir=str(fenced))
    assert r["incomplete"] and all(x.startswith("listing:") for x in r["incomplete"])


# ------------------------------------------------------------------------------------------------ the keys
def test_props_score_key_fits_inside_the_box_timeout():
    c = BT.TASKS["props_parlays_score_read"]
    assert "--budget-s 3300" not in c and "--deadline-s 720" in c and 720 + 120 < BT.TIMEOUT_S


@pytest.mark.parametrize("sport", ["nba", "nfl", "nhl"])
def test_dry_keys_take_the_next_slate(sport):
    assert BT.TASKS[f"board_draws_{sport}_dry"].endswith("--dry-run --next-slate")


def test_smoke_key_is_allowlisted_and_covers_the_four_dead_keys():
    assert "box_keys_smoke" in BT.TASKS and ">" not in BT.TASKS["box_keys_smoke"]
    assert set(SM.SMOKE) <= set(BT.TASKS) and {"board_draws_nba_dry", "board_draws_nfl_dry", "board_anchor_accept_nba", "props_parlays_score_read"} <= set(SM.SMOKE)
    assert not any(w in k for k in SM.SMOKE for w in ("install", "uninstall"))


def test_smoke_classifies_exit_codes_and_reports_bytes():
    assert SM.classify(124).startswith("alive") and SM.classify(137).startswith("SIGKILL") and SM.classify(255) == "DEAD (exit 255)" and SM.classify(0) == "done"
    dead = lambda argv, **kw: subprocess.CompletedProcess(argv, 255, stdout="", stderr="")
    r = SM.run_key("board_anchor_accept_nba", "true", 5, runner=dead)
    assert r["rc"] == 255 and r["stdout_bytes"] == 0 and r["meaning"].startswith("DEAD")
    ok = lambda argv, **kw: subprocess.CompletedProcess(argv, 0, stdout='{"games": 2}\n', stderr="")
    assert SM.run_key("x", "true", 5, runner=ok)["last"] == '{"games": 2}'


def test_smoke_refuses_a_key_outside_its_list():
    assert SM.main(["--keys", "disk_retention_install"]) == 2
