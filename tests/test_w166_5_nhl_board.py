"""W166.5: the NHL engine acceptance, coverage and family reader. Fixtures only: no box, no network, no archive."""
import importlib.util
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "12_EXPLORATORY" / "board_anchor"))

import board_challenger_family_read as FR  # noqa: E402
import box_tasks as BT  # noqa: E402
from prediction_market_bot.board_draws import quotes as Q  # noqa: E402

UTC = timezone.utc


def _load(path, name):
    sp = importlib.util.spec_from_file_location(name, ROOT / path)
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    return m


@pytest.fixture
def COV():
    return _load("12_EXPLORATORY/board_anchor/coverage.py", "cov166_5")


@pytest.fixture
def ACC():
    return _load("12_EXPLORATORY/board_anchor/acceptance.py", "acc166_5")


# ------------------------------------------------------------------------------------------------ coverage
def test_nhl_population_is_timed_by_the_schedule_and_stops_at_the_sealed_start(COV):
    tips = {"26DEC10BOSNYR": datetime(2026, 12, 11, 0, 0, tzinfo=UTC), "26DEC13CARCOL": datetime(2026, 12, 13, 23, 59, tzinfo=UTC),
            "26DEC14LAMIN": datetime(2026, 12, 14, 0, 0, tzinfo=UTC),       # the cap itself: H-POOLED-1's NHL_PUCK_LINE x MODEL_FADE positions start here
            "26DEC15SEANSH": datetime(2026, 12, 16, 0, 0, tzinfo=UTC)}
    games, skips = COV.nhl_games(list(tips) + ["26DEC12NOTATEAM", "26DEC09TORMTL"], lambda g: tips.get(g.event))
    assert [g["suffix"] for g in games] == ["26DEC10BOSNYR", "26DEC13CARCOL"]
    assert dict(skips) == {"at_or_after_cap": 2, "no_tip": 1, "bad_event": 1}        # the unscheduled game is a counted skip, never given a proxy tip
    assert COV.NHL_CAP == "2026-12-14T00:00:00Z"


def test_nhl_event_scan_keeps_only_the_four_game_line_series(COV, tmp_path, monkeypatch):
    lines = ['{"run_ts": "2026-12-10T22:00:00Z", "series_ticker": "KXNHLGAME", "ticker": "KXNHLGAME-26DEC10BOSNYR-BOS", "x": 1}',
             '{"run_ts": "2026-12-10T22:00:00Z", "series_ticker": "KXNHLGOAL", "ticker": "KXNHLGOAL-26DEC10BOSNYR-BOSPLAYER-1", "x": 1}',
             '{"run_ts": "2026-12-10T22:00:00Z", "series_ticker": "KXNBAGAME", "ticker": "KXNBAGAME-26DEC10LALDEN-LAL", "x": 1}',
             '{"run_ts": "2026-12-10T22:00:00Z", "series_ticker": "KXNHLTEAMTOTAL", "ticker": "KXNHLTEAMTOTAL-26DEC10BOSNYR-BOS3", "x": 1}']
    (tmp_path / "prices_2026-12-10.jsonl").write_text("\n".join(lines) + "\n")
    ev = COV.event_tickers(str(tmp_path), "2026-12-01", "2026-12-14", series=COV.NHL_SERIES)
    assert dict(ev) == {"26DEC10BOSNYR": {"KXNHLGAME-26DEC10BOSNYR-BOS", "KXNHLTEAMTOTAL-26DEC10BOSNYR-BOS3"}}
    assert set(COV.event_tickers(str(tmp_path), "2026-12-01", "2026-12-14")) == {"26DEC10BOSNYR", "26DEC10LALDEN"}      # NBA / NFL scan unchanged: any of the three sports


# ------------------------------------------------------------------------------------------------ the stand-in
def test_nhl_standin_is_nonnegative_integer_and_never_ties(ACC):
    g = ACC.standin({"sport": "nhl", "suffix": "26DEC10BOSNYR", "decision": "2026-12-10T23:00:00Z"})
    h, a = np.asarray(g.home), np.asarray(g.away)
    assert h.min() >= 0 and a.min() >= 0 and (h == np.rint(h)).all() and not (h == a).any()
    assert 5.5 < float((h + a).mean()) < 6.8 and g.sport == "nhl"
    again = ACC.standin({"sport": "nhl", "suffix": "26DEC10BOSNYR", "decision": "2026-12-10T23:00:00Z"})
    assert np.array_equal(g.home, again.home)                                           # seeded from the game only: a rerun is the same draws


# ------------------------------------------------------------------------------------------------ acceptance: admission, resume, tag
SFX = ["26DEC10BOSNYR", "26DEC10CARCOL", "26DEC11LAMIN"]


def _book(sfx, drop=None):
    def q(t, b, a):
        return Q.Quote(f"KX{t}-{sfx}", b, a, "2026-12-10T22:30:00Z", 10, "price_archive")
    qs = [q("NHLGAME-" + sfx[-6:-3], .44, .46) if False else Q.Quote(f"KXNHLGAME-{sfx}-{sfx[-3:]}", .54, .56, "2026-12-10T22:30:00Z", 10, "price_archive"),
          Q.Quote(f"KXNHLGAME-{sfx}-{sfx[-6:-3]}", .44, .46, "2026-12-10T22:30:00Z", 10, "price_archive"),
          Q.Quote(f"KXNHLSPREAD-{sfx}-{sfx[-3:]}2", .30, .34, "2026-12-10T22:30:00Z", 10, "price_archive"),
          Q.Quote(f"KXNHLSPREAD-{sfx}-{sfx[-3:]}3", .12, .16, "2026-12-10T22:30:00Z", 5, "price_archive"),       # held out
          Q.Quote(f"KXNHLTOTAL-{sfx}-6", .48, .52, "2026-12-10T22:30:00Z", 10, "price_archive"),
          Q.Quote(f"KXNHLTOTAL-{sfx}-7", .30, .34, "2026-12-10T22:30:00Z", 5, "price_archive")]                   # held out
    return [x for x in qs if not (drop and x.ticker.startswith(drop))]


def _setup(ACC, monkeypatch, tmp_path, drop_total_for=None):
    import engine_draws as ED
    settled = []
    monkeypatch.setattr(ACC, "RSS_LIMIT_MB", 1e9)                                     # the full suite's process is already past the box's 340 MB self-limit

    def fake_quotes(tickers, decision, **k):
        sfx = next(iter(tickers)).split("-")[1]
        return _book(sfx, drop="KXNHLTOTAL" if sfx == drop_total_for else None)

    def fake_settle(gm, cache, fetch):
        settled.append(gm["suffix"])
        for fam in ACC.SERIES["nhl"]:
            ev = f"KXNHL{fam}-{gm['suffix']}"
            cache[ev] = {q.ticker: ("yes" if int(gm["suffix"][5:7]) % 2 else "no") for q in _book(gm["suffix"]) if q.ticker.startswith(ev)}

    monkeypatch.setattr(ACC.Q, "quotes_at", fake_quotes)
    monkeypatch.setattr(ACC, "settle_one", fake_settle)
    monkeypatch.setattr(ACC, "make_fetch", lambda **k: None)
    built = []

    def make(sport, joint_version="base", *, source=None, **k):
        def fn(gm):
            built.append(gm["suffix"])
            g = ACC.standin(gm)
            return g
        fn.skips = Counter()
        return fn
    monkeypatch.setattr(ED, "make", make)
    games = [dict(sport="nhl", suffix=s, tip="2026-12-11T00:00:00Z", decision=f"2026-12-10T23:0{i}:00Z", tickers=[f"KXNHLGAME-{s}-x"]) for i, s in enumerate(SFX)]
    cov = tmp_path / "cov.json"
    cov.write_text(json.dumps(dict(floor="2026-12-14T00:00:00Z", admit_in_loop=True, games=games)))
    return cov, settled, built


def _args(tmp_path, cov, name, *more):
    return [str(tmp_path), str(cov), "--out", str(ROOT / "12_EXPLORATORY" / "board_anchor" / f"_w166_5_{name}.json"), "--cache", str(ROOT / "12_EXPLORATORY" / "board_anchor" / f"_w166_5_{name}_settle.json"),
            "--draws", "engine", "--sport", "nhl", "--alt", "standin", "--rows-cache", str(ROOT / "12_EXPLORATORY" / "board_anchor" / f"_w166_5_{name}.jsonl"), *more]


@pytest.fixture
def cleanup():
    d = ROOT / "12_EXPLORATORY" / "board_anchor"
    yield
    for f in d.glob("_w166_5_*"):
        f.unlink()


def test_a_game_without_three_main_lines_is_counted_and_its_outcome_is_never_read(ACC, monkeypatch, tmp_path, cleanup):
    cov, settled, built = _setup(ACC, monkeypatch, tmp_path, drop_total_for="26DEC10CARCOL")
    assert ACC.main(_args(tmp_path, cov, "adm")) == "COMPLETE"
    r = json.loads((ROOT / "12_EXPLORATORY/board_anchor/_w166_5_adm.json").read_text())
    assert r["admission"]["nhl"] == {"admitted": 2, "missing_main_line": 1}
    assert "26DEC10CARCOL" not in settled and "26DEC10CARCOL" not in built                # no settlement read, no engine built, for a game the population does not contain
    assert r["status"] == "COMPLETE" and r["alt"] == "standin" and r["n_legs"] > 0
    t = r["tables"]["nhl/all"]
    assert {"logloss_anchored", "logloss_raw", "logloss_mid", "logloss_anchored_standin"} <= set(t)
    assert "logloss_diff_anchored_minus_anchored_standin" in t and "logloss_diff_anchored_standin_minus_mid" in t


def test_a_stopped_run_resumes_and_gives_the_same_table_as_one_run(ACC, monkeypatch, tmp_path, cleanup):
    cov, settled, built = _setup(ACC, monkeypatch, tmp_path)
    one = ACC.main(_args(tmp_path, cov, "one"))
    assert one == "COMPLETE"
    whole = json.loads((ROOT / "12_EXPLORATORY/board_anchor/_w166_5_one.json").read_text())["tables"]
    # a fake clock: every reading is 60 s later, so the 150 s deadline lands after the first game
    class Clock:
        n = 0

        @classmethod
        def time(cls):
            cls.n += 60
            return float(cls.n)
    real = ACC.time
    monkeypatch.setattr(ACC, "time", Clock)
    first = ACC.main(_args(tmp_path, cov, "two", "--deadline-s", "150"))
    monkeypatch.setattr(ACC, "time", real)
    assert first == "INCOMPLETE" and not (ROOT / "12_EXPLORATORY/board_anchor/_w166_5_two.json").exists()      # no partial table is ever written
    done = (ROOT / "12_EXPLORATORY/board_anchor/_w166_5_two.jsonl").read_text().strip().splitlines()
    assert 1 <= len(done) - 1 < 3                                                       # the tag line + fewer than all three games
    built.clear()
    assert ACC.main(_args(tmp_path, cov, "two")) == "COMPLETE"
    assert len(built) == 3 - (len(done) - 1)                                            # only the games not yet done were built again
    resumed = json.loads((ROOT / "12_EXPLORATORY/board_anchor/_w166_5_two.json").read_text())["tables"]
    assert resumed == whole


def test_a_checkpoint_made_by_other_code_is_not_reused(ACC, tmp_path):
    f = tmp_path / "rows.jsonl"
    f.write_text(json.dumps({"tag": "old"}) + "\n" + json.dumps({"suffix": "26DEC10BOSNYR", "sport": "nhl", "outcome": "scored", "rows": []}) + "\n")
    assert ACC.load_records(str(f), "old") != {} and ACC.load_records(str(f), ACC.code_tag()) == {}
    f.write_text(json.dumps({"tag": "t"}) + "\n" + json.dumps({"suffix": "A", "sport": "nhl", "outcome": "scored", "rows": []}) + "\n" + '{"suffix": "B", "sp')   # torn last line
    assert set(ACC.load_records(str(f), "t")) == {"A"}


# ------------------------------------------------------------------------------------------------ the family reader
def test_family_reader_counts_priced_and_unpriced_by_reason():
    rows = [{"ts": "T1", "family": "KXNHLTOTAL", "game_key": "nhl:a", "engine_p": 0.4, "engine_route_basis": "raw_engine", "anchor_status": "no_quotes", "dual": {"engine": {"side": "no"}}},
            {"ts": "T1", "family": "KXNHLTOTAL", "game_key": "nhl:a", "engine_p": None, "engine_unpriced_reason": "line_not_in_draws", "dual": {"engine": None}},
            {"ts": "T1", "family": "KXNHL1PTOTAL", "game_key": "nhl:a", "engine_p": 0.7, "engine_route_basis": "raw_engine", "dual": {"engine": {"side": None}}},
            {"ts": "T0", "family": "KXNHLTOTAL", "game_key": "nhl:old", "engine_p": 0.9},
            {"ts": "T1", "error": "KeyError: x"}]
    s = FR.summarize([json.dumps(r) for r in rows], only_ts="T1")
    t = s["KXNHLTOTAL"]
    assert t["rows"] == 2 and t["engine_priced"] == 1 and t["unpriced"] == {"line_not_in_draws": 1} and t["engine_route_side"] == {"no": 1, "None": 1}
    assert s["KXNHL1PTOTAL"]["engine_priced"] == 1 and s["error"]["errors"] == 1
    assert FR.summarize([json.dumps(r) for r in rows])["KXNHLTOTAL"]["rows"] == 3          # without --last-run every run is counted


# ------------------------------------------------------------------------------------------------ the keys
def test_nhl_keys_write_only_scratch_and_the_accept_key_is_the_nhl_run():
    for k in ("board_draws_nhl_scratch_run", "board_draws_nhl_scratch_challenger", "board_draws_nhl_scratch_read"):
        c = BT.TASKS[k]
        assert "BOARD_DRAWS_SCRATCH_NHL" in c and "exp_output/BOARD_DRAWS " not in c and ">" not in c.replace("->", "")
    assert "--next-slate" in BT.TASKS["board_draws_nhl_scratch_run"] and "--sport nhl" in BT.TASKS["board_draws_nhl_scratch_run"]
    assert "PM_BOARD_CHALLENGER=on" in BT.TASKS["board_draws_nhl_scratch_challenger"] and "--sport nhl" in BT.TASKS["board_draws_nhl_scratch_challenger"]
    assert BT.TASKS["board_anchor_accept_nhl"].endswith("run_accept.py nhl") and "MemoryMax=400M" in BT.TASKS["board_anchor_accept_nhl"]
    assert BT.TASKS["board_draws_nhl_dry"].count("--next-slate") == 1                       # 163.5's key is untouched


def test_run_accept_nhl_deadline_leaves_room_under_the_box_limit():
    ra = _load("12_EXPLORATORY/board_anchor/run_accept.py", "ra166_5")
    assert ra.DEADLINE_NHL_S + 60 <= BT.TIMEOUT_S


# ------------------------------------------------------------------------------------------------ board rows get a horizon
def test_board_rows_take_their_horizon_from_the_tip_the_producer_stamped(tmp_path, monkeypatch):
    from datetime import timedelta
    from prediction_market_bot.board_draws import store
    from prediction_market_bot.board_draws.contract import GameDraws
    import run_board_challenger as RB
    n = 400
    r = np.random.default_rng(1)
    tip = (datetime.now(UTC) + timedelta(hours=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
    sfx = "26DEC19BOSNYR"
    g = GameDraws(home=r.poisson(3, n), away=r.poisson(3, n), players={}, sport="nhl", game_id=f"nhl:{sfx}", as_of="2026-12-19T00:00:00Z", model_id="t", seed=1,
                  inputs_stamp={"tip_utc": tip})
    store.save(str(tmp_path / "draws"), g)
    mk = tmp_path / "m.json"
    mk.write_text(json.dumps([{"ticker": f"KXNHLTOTAL-{sfx}-6", "event_ticker": f"KXNHLTOTAL-{sfx}", "yes_bid": 0.4, "yes_ask": 0.44}]))
    out = tmp_path / "l.jsonl"
    monkeypatch.setenv("PM_BOARD_CHALLENGER", "on")
    RB.main(["--board", "--sport", "nhl", "--draws-root", str(tmp_path / "draws"), "--markets", str(mk), "--no-anchor", "--out", str(out)])
    row = json.loads(out.read_text().splitlines()[0])
    assert row["band"] is not None and row["dual"]["engine"]["reasons"] != ["started_or_unparseable"]
