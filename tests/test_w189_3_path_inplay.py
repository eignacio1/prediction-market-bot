"""W189.3: the shared saved game played on from the score and clock. Fake feeds, a made-up saved game; no network."""
import json
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "tests"))

import run_nfl_inplay_shadow as NFL  # noqa: E402
import test_nfl_inplay_shadow as TF  # noqa: E402
import test_nhl_inplay_shadow as TH  # noqa: E402
from prediction_market_bot.board_draws import store  # noqa: E402
from prediction_market_bot.board_draws.contract import GameDraws  # noqa: E402
from prediction_market_bot.c5_execution.market_type_registry import MARKET_TYPE_REGISTRY  # noqa: E402
from prediction_market_bot.decision_trees import game_path as GP  # noqa: E402
from prediction_market_bot.decision_trees import line_answers as LA  # noqa: E402
from prediction_market_bot.decision_trees.game_path import inplay as IP  # noqa: E402
from prediction_market_bot.quant import inplay_nfl as q  # noqa: E402


def _save(root, key, home, away):
    sport, suffix = key.split(":")
    store.save(str(root), GameDraws(home=np.asarray(home), away=np.asarray(away), players={}, sport=sport, game_id=suffix,
                                    model_id="test", as_of="2026-11-20T07:05:00+00:00", inputs_stamp={}, seed=1))


def _hockey(seed=1, lam=(3.4, 2.7), n=20000):
    g = np.random.default_rng(seed)
    h, a = g.poisson(lam[0], n), g.poisson(lam[1], n)
    ot, tie = g.random(n) < 0.5, h == a
    return h + (tie & ot), a + (tie & ~ot)


def _football(seed=1, mean=4.0, n=20000):
    g = np.random.default_rng(seed)
    m = np.rint(g.normal(mean, 13.5, n)).astype(int)
    return 24 + np.maximum(m, -24), 24 + np.maximum(-m, -24)


@pytest.fixture(autouse=True)
def _fresh(monkeypatch, tmp_path):
    IP._STARTS.clear()
    monkeypatch.setattr(LA, "DRAWS", tmp_path / "draws")
    monkeypatch.delenv(GP.SWITCH, raising=False)
    monkeypatch.delenv(LA.LEAD_SWITCH, raising=False)


def test_the_variance_is_the_scripts_own():
    assert IP.NFL_SIGMA2_PM == NFL.S2_MARGIN_PM


def test_fifteen_real_cells_and_no_football_total():
    real = {f"{m.value}|{b.value}".lower(): f"{m.value.lower()}|{b.value}" for m, b in MARKET_TYPE_REGISTRY}
    assert len(IP.COVERS) == 15 and {c.lower() for c in IP.COVERS} <= set(real)
    assert not any(c.startswith("nfl_game_total") for c in IP.COVERS)


def test_hockey_start_reproduces_the_saved_games_winner_and_total(tmp_path):
    h, a = _hockey()
    _save(tmp_path, "nhl:26NOV25WPGBOS", h, a)
    got = IP.start_of("nhl:26NOV25WPGBOS", tmp_path)
    lh, la = got["start"]
    assert IP.NI.price_state(lh, la, IP._drop())["game_home"] == pytest.approx(float((h > a).mean()), abs=0.003)
    assert IP.nhl_total_over(lh, la, IP._drop(), 5.5) == pytest.approx(float((h + a >= 6).mean()), abs=0.003)


def test_football_kickoff_price_is_the_saved_games(tmp_path):
    h, a = _football()
    _save(tmp_path, "nfl:26NOV22ARIKC", h, a)
    got = IP.start_of("nfl:26NOV22ARIKC", tmp_path)
    assert q.p_home_win(0, 3600, got["start"], IP.NFL_SIGMA2_PM) == pytest.approx(got["p_home"], abs=0.005)


def test_a_total_counts_the_overtime_goal():
    state = {"minutes_left_reg": 0.0, "strength": "EV", "score_h": 3, "score_a": 3, "period_type": "REG"}
    assert IP.nhl_total_over(3.0, 3.0, state, 6.5) == pytest.approx(1.0, abs=2e-3)      # tied 3-3: Kalshi settles on 7
    assert IP.nhl_total_over(3.0, 3.0, state, 7.5) == pytest.approx(0.0, abs=2e-3)


def test_an_old_quote_carries_no_lean():
    base = {"quote_fetched_at_utc": "2026-11-25T23:30:05+00:00", "state_fetched_at_utc": "2026-11-25T23:30:00Z", "score_h": 1, "score_a": 0}
    assert IP.quote_age_problem(base) is None
    assert IP.quote_age_problem({**base, "play_wallclock_utc": "2026-11-25T23:30:10Z"})
    assert IP.quote_age_problem({**base, "state_fetched_at_utc": "2026-11-25T23:32:00Z"})
    before = {**base, "quote_fetched_at_utc": "2026-11-25T23:29:50+00:00"}      # quote first, no play time (hockey)
    assert IP.quote_age_problem(before) and IP.quote_age_problem(before, (0, 0)) and IP.quote_age_problem(before, (1, 0)) is None


def test_hockey_rows_are_the_same_but_for_the_new_field(tmp_path, monkeypatch):
    _save(tmp_path / "draws", "nhl:26NOV25WPGBOS", *_hockey())
    TH._run(tmp_path / "off")
    monkeypatch.setenv(GP.SWITCH, "inplay")
    TH._run(tmp_path / "on")
    name = "NHL_MONEYLINE_T4NHL-ARITH.jsonl"
    off, on = (json.loads((tmp_path / d / name).read_text().splitlines()[0]) for d in ("off", "on"))
    new = on.pop(GP.KEY)
    timing = ("code_sha", "feed_latency_ms")                                    # measured, differs run to run
    assert set(on) == set(off) and all(on[k] == off[k] for k in off if k not in timing)
    assert new["part"] == "inplay" and new["no_price"] is None and 0 < new["our_p"] < 1 and new["orders"] == "off" and new["pick"] == "NO_BET"


def test_football_rows_are_the_same_but_for_the_new_field(tmp_path, monkeypatch):
    monkeypatch.setattr(TF.feed, "normalise", lambda p: p)
    _save(tmp_path / "draws", "nfl:26NOV22ARIKC", *_football())
    NFL.run_pass(tmp_path / "off", TF.FakeIo(), run_id="T")
    monkeypatch.setenv(GP.SWITCH, "inplay")
    NFL.run_pass(tmp_path / "on", TF.FakeIo(), run_id="T")
    seen = 0
    for path in sorted((tmp_path / "on").glob("*_T4NFL-*.jsonl")):
        offs = [json.loads(x) for x in (tmp_path / "off" / path.name).read_text().splitlines()]
        for off, on in zip(offs, (json.loads(x) for x in path.read_text().splitlines())):
            new = on.pop(GP.KEY, None)
            assert on == off
            if path.name.startswith("nfl_game_total"):
                assert new is None
            else:
                seen += 1
                assert new["no_price"] is None and 0 < new["our_p"] < 1
    assert seen == 2 * 5


def test_no_saved_game_is_a_said_no_bet():
    got = GP.decide({"market_type": "NHL_MONEYLINE", "band": "T4NHL-ARITH", "market_ticker": TH.TICK, "yes_bid": 0.3, "yes_ask": 0.34},
                    {}, env={GP.SWITCH: "inplay"})[GP.KEY]
    assert got["pick"] == "NO_BET" and got["no_price"] == "no saved game" and got["lean"]["side"] is None


def test_a_saved_game_made_during_the_game_is_refused():
    row = {"state_fetched_at_utc": "2026-11-25T23:30:00Z", "minutes_left_reg": 45.0}
    assert IP.made_after_start(row, "2026-11-25T23:20:00+00:00") and not IP.made_after_start(row, "2026-11-25T07:05:00+00:00")


def test_the_next_pass_reads_the_solved_start_and_not_the_saved_game(tmp_path, monkeypatch):
    _save(tmp_path, "nhl:26NOV25WPGBOS", *_hockey())
    first = IP.start_of("nhl:26NOV25WPGBOS", tmp_path)
    IP._STARTS.clear()                                  # a new process
    with monkeypatch.context() as m:
        m.setattr(LA, "_game", lambda *a: pytest.fail("loaded the draws again"))
        assert IP.start_of("nhl:26NOV25WPGBOS", tmp_path) == first
    IP._STARTS.clear()
    _save(tmp_path, "nhl:26NOV25WPGBOS", *_hockey(seed=2, lam=(2.5, 3.5)))        # a later saved game is solved again
    assert IP.start_of("nhl:26NOV25WPGBOS", tmp_path)["p_home"] < first["p_home"]
