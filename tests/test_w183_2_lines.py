"""W183.2: the game-line choice logged beside the router (PM_ONE_MACHINE). No network."""
import json
from datetime import datetime, timezone

import numpy as np
import pytest

from prediction_market_bot.board_draws import store
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.decision_trees import line_answers as LA
from prediction_market_bot.decision_trees import one_machine as OM
from prediction_market_bot.decision_trees import shadow_route as SR

TICKER = "KXNBASPREAD-26DEC27BOSNYK-NYK5"
ROW = {"sport": "NBA", "market_type": "NBA_SPREAD", "band": "T3", "market_ticker": TICKER, "event_ticker": "KXNBASPREAD-26DEC27BOSNYK",
       "yes_bid": 0.44, "yes_ask": 0.46, "mid": 0.45, "half_spread": 0.01, "p_yes": 0.99, "horizon_hours_to_start": 1.0,
       "ts_utc": "2026-12-27T17:00:00+00:00"}


def _choices(tmp_path, arm="NO_BET"):
    arms = {a: None for a in OM.ARMS if a != "NO_BET"}
    leaves = [{"id": "high", "when": {"gap": [0.03, 1.01]}, "pick": "MODEL_FADE", "arms": arms}, {"id": "gap_unknown", "when": {}, "pick": arm, "arms": arms}]
    (tmp_path / "nba_lines.json").write_text(json.dumps({"schema": 1, "as_of": "t", "cells": {"nba_spread|T3": {"asks": ["gap"], "leaves": leaves}}}))
    return tmp_path


def _draws(tmp_path, home_by=10):
    r = np.random.default_rng(0)
    away = r.integers(95, 115, 2000)
    g = GameDraws(sport="nba", game_id="26DEC27BOSNYK", home=away + home_by + r.integers(-8, 9, 2000), away=away, players={},
                  model_id="m", as_of=datetime(2026, 12, 27, 14, tzinfo=timezone.utc), inputs_stamp={})
    store.save(str(tmp_path / "draws"), g)
    return tmp_path / "draws"


def test_off_is_byte_identical(tmp_path, monkeypatch):
    monkeypatch.delenv(LA.SWITCH, raising=False)
    monkeypatch.setattr(LA, "live", lambda *a, **k: pytest.fail("read with the switch off"))
    SR._SEEN.clear()
    a = SR.router_fields(dict(ROW), "KXNBASPREAD", ledger_path="/nonexistent")
    monkeypatch.setattr(SR, "_one_machine", lambda *a, **k: {})
    SR._SEEN.clear()
    assert json.dumps(a, sort_keys=True) == json.dumps(SR.router_fields(dict(ROW), "KXNBASPREAD", ledger_path="/nonexistent"), sort_keys=True)
    assert "router_one_machine" not in a


def test_our_price_is_the_saved_game_never_the_rows(tmp_path):
    got = LA.live(ROW, draws_root=_draws(tmp_path), choices_root=_choices(tmp_path))
    assert got["price_model"] == "m" and got["our_p"] < 0.99
    assert got["answers"]["gap"] == pytest.approx(got["our_p"] - 0.45, abs=1e-3)
    assert got["pick"] == "MODEL_FADE" and got["leaf"] == 0


def test_no_saved_game_leaves_the_question_unanswered(tmp_path):
    got = LA.live(ROW, draws_root=tmp_path / "none", choices_root=_choices(tmp_path))
    assert got["answers"]["gap"] is None and got["our_p"] is None and got["no_price"] == "no saved game"
    assert got["leaf"] == 1 and got["pick"] == "NO_BET"


def test_market_centred_football_game_without_our_margin_is_not_our_price(tmp_path):
    g = GameDraws(sport="nfl", game_id="26DEC27BUFNE", home=np.arange(100) % 30, away=np.arange(100) % 27, players={}, model_id="m",
                  as_of=datetime(2026, 12, 27, tzinfo=timezone.utc), inputs_stamp={"market_anchor": "line=3;total=44"})
    store.save(str(tmp_path), g)
    p, *_, why = LA.our_price("KXNFLSPREAD-26DEC27BUFNE-NE3", tmp_path)
    assert p is None and "market line" in why


def test_ladder_gap_reads_other_lines_and_drops_old_ones(tmp_path):
    led = tmp_path / "c.jsonl"
    other = [("NYK2", 0.55, "16:30"), ("NYK8", 0.35, "16:30"), ("NYK11", 0.90, "09:00")]
    led.write_text("".join(json.dumps({"market_ticker": f"KXNBASPREAD-26DEC27BOSNYK-{t}", "mid": m, "ts_utc": f"2026-12-27T{h}:00+00:00"}) + "\n" for t, m, h in other))
    want = 0.45 - LA.implied([(1.5, 0.55), (7.5, 0.35)], 4.5)
    assert LA.ladder_gap(ROW, str(led)) == pytest.approx(want)


def test_a_bad_choices_file_keeps_the_router_block(tmp_path, monkeypatch):
    monkeypatch.setenv(LA.SWITCH, "on")

    def boom(*a, **k):
        raise ValueError("bad file")

    monkeypatch.setattr(LA, "live", boom)
    SR._SEEN.clear()
    out = SR.router_fields(dict(ROW), "KXNBASPREAD", ledger_path="/nonexistent")
    assert out["router"]["branch"] != "ERROR"
    assert out["router_one_machine"] == {"pick": None, "error": "ValueError:bad file", "orders": "off"}


def test_committed_choices_files_are_clean():
    for sport in ("nba", "nfl", "nhl"):
        d = json.loads((LA.CHOICES / f"{sport}_lines.json").read_text())
        assert OM.check_choices(d) == []
