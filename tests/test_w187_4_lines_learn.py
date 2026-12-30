"""W187.4: the game-line cells learn from their own nights (12_EXPLORATORY/lines_learn_187/SPEC.md). No network."""
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

import pytest

from prediction_market_bot.decision_trees import line_answers as LA
from prediction_market_bot.decision_trees import one_machine as OM
from prediction_market_bot.decision_trees.arm_costs import fresh as F

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import results_back as J  # noqa: E402

CELL = "nba_moneyline|T2"
TICKER = "KXNBAGAME-26DEC28BOSNYK-NYK"
LEAF = {"gap": [0.03, 1.01]}


def _doc(pick="NO_BET"):
    arms = {a: None for a in OM.ARMS if a != "NO_BET"}
    arms["RIDE"] = {"net": -0.02, "se": 0.01, "games": 900}
    return {"schema": 1, "as_of": "2026-12-26T00:00:00Z", "cells": {CELL: {"asks": ["gap", "ladder_gap"], "leaves": [
        {"when": LEAF, "arms": arms, "pick": pick}, {"when": {}, "arms": arms, "pick": "RIDE"}]}}}


def _row(**kw):
    return {**{"sport": "NBA", "market_type": "NBA_MONEYLINE", "band": "T2", "ticker": TICKER, "game_key": "nba:26DEC28BOSNYK", "outcome": 1,
               "yes_bid": 0.44, "yes_ask": 0.46, "ts": "2026-12-28T18:00:00+00:00", "engine_p": 0.60, "draws": {"model_id": "m", "as_of": "a"},
               "candidate_arms": {"ride": {"side": "YES", "price": 0.46}, "model": {"side": "NO", "price": 0.56}}}, **kw}


def _evidence(rows, lines, skipped=None):
    return F.evidence(rows, _doc(), lambda r: False, lambda r: datetime.fromisoformat("2026-12-29T00:00:00+00:00"),
                      lambda t: "2026-12-28", lines, skipped)


def test_a_line_row_is_one_lesson_per_arm_with_our_side_and_its_price_range():
    got = {r["name"]: r for r in _evidence([_row()], lambda need: {(TICKER, CELL): (0.60, None, None)})}
    assert set(got) == {"night:RIDE:gap=0.03-1.01", "night:MODEL_FADE:gap=0.03-1.01"}
    fade = got["night:MODEL_FADE:gap=0.03-1.01"]
    assert fade["value"] > 0.5 and fade["market"] == "nba_moneyline"          # OUR side (YES), not the candidate's NO
    assert fade["by_price"] == {"15c_to_84c": [fade["value"], 1]} and fade["games"] == 1


def test_no_price_is_counted_never_filled():
    skipped: dict = {}
    assert _evidence([_row()], lambda need: {(TICKER, CELL): (None, None, "no saved game")}, skipped) == []
    assert skipped == {"NBA: no saved game": 1}


def test_sealed_shapes_and_no_reader_teach_nothing():
    assert _evidence([_row()], None) == []
    assert _evidence([_row(market_type="NBA_SPREAD")], lambda need: {}) == []


def test_the_reader_answers_as_of_the_rows_own_time(tmp_path, monkeypatch):
    monkeypatch.setattr(LA, "our_price", lambda t, root=None: (0.7, "m", "a", None))
    ledger = tmp_path / "ledger.jsonl"
    rung = {"game_key": "nba:26DEC28BOSNYK", "band": "T2", "ticker": "KXNBASPREAD-26DEC28BOSNYK-NYK2", "leg": {"kind": "spread"},
            "yes_bid": 0.39, "yes_ask": 0.41, "ts": "2026-12-28T17:30:00+00:00"}
    later = {**rung, "yes_bid": 0.89, "yes_ask": 0.91, "ts": "2026-12-28T18:30:00+00:00"}
    ledger.write_text("".join(json.dumps(r) + "\n" for r in (rung, later)))
    need = {"ticker": TICKER, "cell": CELL, "band": "T2", "game_key": "nba:26DEC28BOSNYK", "sport": "NBA", "ts": "2026-12-28T18:00:00+00:00",
            "mid": 0.45, "engine_p": 0.6, "model_id": "m", "as_of": "a", "anchored": False}
    read = J.line_reader(ledger, tmp_path / "shadow")
    p, lg, why_none = read([need])[TICKER, CELL]
    assert p == 0.6 and why_none is None                                     # not market-centred: the row's own price
    assert lg == LA.ladder_gap_of(TICKER, 0.45, {rung["ticker"]: 0.40})      # the quote written after the row is not used
    assert read([{**need, "anchored": True}])[TICKER, CELL][0] == 0.7        # the same saved game
    rewritten = read([{**need, "anchored": True, "as_of": "older"}])[TICKER, CELL]
    assert rewritten[0] is None and rewritten[2] == "the saved game has been rewritten since"
    (tmp_path / "shadow").mkdir()
    (tmp_path / "shadow" / "nba_NBA_MONEYLINE_T2.jsonl").write_text(json.dumps(
        {"market_ticker": TICKER, "ts_utc": "2026-12-28T17:45:00+00:00", "router_one_machine": {"our_p": 0.52}}) + "\n")
    assert read([{**need, "anchored": True, "as_of": "older"}])[TICKER, CELL][0] == 0.52   # what was logged at the time


def _nights(n, x, when="gap=0.03-1.01"):
    return [{"layer": "execution", "name": f"night:RIDE:{when}", "sport": "NBA", "market": "nba_moneyline", "band": "T2", "value": x,
             "se": 0.02, "games": 6, "through": (date(2027, 1, 1) + timedelta(days=i)).isoformat(), "source": "t"} for i in range(n)]


def test_live_reads_todays_worth_only_behind_the_switch(tmp_path, monkeypatch):
    (tmp_path / "nba_lines.json").write_text(json.dumps(_doc()))
    nights = tmp_path / "nights"
    nights.mkdir()
    (nights / "night.jsonl").write_text("".join(json.dumps(r) + "\n" for r in _nights(120, 0.3)))
    monkeypatch.setattr(F, "NIGHTS_DIR", nights)
    monkeypatch.setattr(LA, "our_price", lambda t, root=None: (0.55, "m", "a", None))
    monkeypatch.delenv(F.SWITCH, raising=False)
    row = {"sport": "NBA", "market_type": "NBA_MONEYLINE", "band": "T2", "market_ticker": TICKER, "mid": 0.45, "half_spread": 0.01, "yes_bid": 0.44, "yes_ask": 0.46,
           "ts_utc": "2027-05-01T18:00:00+00:00"}
    LA._TODAY.clear()
    off = LA.live(row, ledger_path=str(tmp_path / "none"), choices_root=tmp_path)
    assert off["pick"] == "NO_BET" and "worth" not in off
    monkeypatch.setenv(F.SWITCH, "on")
    on = LA.live(row, ledger_path=str(tmp_path / "none"), choices_root=tmp_path)
    ride = on["worth"]["arms"]["RIDE"]
    assert on["pick"] == "RIDE" and on["worth"]["frozen_pick"] == "NO_BET"
    assert ride["frozen"] == -0.02 and ride["today"] > 0 and ride["nights"] == 120 and ride["on"]


def test_a_leaf_with_no_price_never_bets(tmp_path, monkeypatch):
    (tmp_path / "nba_lines.json").write_text(json.dumps(_doc()))
    monkeypatch.delenv(F.SWITCH, raising=False)
    monkeypatch.setattr(LA, "our_price", lambda t, root=None: (None, None, None, "no saved game"))
    row = {"sport": "NBA", "market_type": "NBA_MONEYLINE", "band": "T2", "market_ticker": TICKER, "mid": 0.45, "yes_bid": 0.44, "yes_ask": 0.46}
    got = LA.live(row, ledger_path=str(tmp_path / "none"), choices_root=tmp_path)
    assert got["leaf"] == 1 and got["pick"] == "NO_BET"


def test_a_line_leafs_pooled_error_is_not_read_as_its_games_noise():
    arm = {"RIDE": {"net": 0.02, "se": 0.005, "games": 4}}     # se*sqrt(games) = 1c a game: real games move 45c
    doc = {"cells": {"nba_moneyline|T1": {"asks": F.LINE_ASKS, "leaves": [{"when": {"gap": [-1.01, 1.01]}, "pick": "RIDE", "arms": arm}]}}}
    night = [{"market": "nba_moneyline", "band": "T1", "name": "night:RIDE:gap=-1.01-1.01", "value": -0.40, "games": 1, "through": "2026-11-01"}]
    got = F.apply(doc, night)["cells"]["nba_moneyline|T1"]["leaves"][0]
    assert got["arms"]["RIDE"]["fresh"]["on"]                   # one lost game is not evidence against an arm
