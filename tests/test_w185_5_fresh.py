"""W185.5: today's worth = the frozen choices file plus the nights since (12_EXPLORATORY/learn_nightly_185/SPEC.md)."""
import copy
from datetime import date, datetime, timedelta, timezone

from prediction_market_bot.decision_trees import one_machine as OM
from prediction_market_bot.decision_trees.arm_costs import fresh as F

CELL = "NBA_PLAYER_POINTS|T2"
KEY = (CELL, "price=0.15-0.35", "RIDE")


def _day(i):
    return (date(2027, 1, 1) + timedelta(days=i)).isoformat()


def _doc(pick="RIDE", net=0.02):
    arms = {a: None for a in OM.ARMS if a != "NO_BET"}
    arms["RIDE"] = {"net": net, "se": 0.006, "games": 900}
    return {"schema": 1, "as_of": "joined", "cells": {CELL: {"asks": ["price"], "leaves": [{"when": {"price": [0.15, 0.35]}, "arms": arms, "pick": pick}]}}}


def _rows(n, x, games=6, start=0):
    return [{"layer": "execution", "name": "night:RIDE:price=0.15-0.35", "sport": "NBA", "market": "NBA_PLAYER_POINTS", "band": "T2", "value": x,
             "se": 0.02, "games": games, "through": _day(start + i), "source": "t", "tickers": [f"T{start + i}"]} for i in range(n)]


def test_no_nights_is_the_same_object():
    d = _doc()
    assert F.apply(d, []) is d
    assert F.apply(d, _rows(5, -0.2), {CELL: "2028-01-01"}) is d          # already in the prior


def test_dead_arm_goes_off_and_stays_unbet():
    d, frozen = _doc(), _doc()
    got = F.apply(d, _rows(60, -0.06))["cells"][CELL]["leaves"][0]
    assert got["pick"] == "NO_BET" and got["arms"]["RIDE"]["fresh"]["on"] is False
    assert d == frozen                                                     # the file's own objects are never edited
    assert OM.check_choices(F.apply(d, _rows(60, -0.06))) == []


def test_worth_moves_at_most_a_cent_a_week():
    st = F.walk({KEY: (0.02, 0.006, 900)}, {_day(i): {KEY: (-0.5, 6)} for i in range(21)})[KEY]
    seen = {d: v for d, v, _ in st["history"]}
    assert all(abs(seen[_day(i)] - seen[_day(i - 7)]) <= F.MAX_WEEK + 1e-12 for i in range(7, 21))
    assert abs(seen[_day(6)] - 0.02) <= F.MAX_WEEK + 1e-12


def test_on_again_is_harder_than_off():
    bad = {_day(i): {KEY: (-0.074, 6)} for i in range(12)}
    good = {_day(12 + i): {KEY: (0.074, 6)} for i in range(20)}
    assert F.walk({KEY: (0.02, 0.006, 900)}, bad)[KEY]["on"] is False
    assert F.walk({KEY: (0.02, 0.006, 900)}, {**bad, **good})[KEY]["on"] is False   # under ON_NIGHTS off, however good


def test_a_leaf_not_bet_needs_thirty_nights():
    d = _doc(pick="NO_BET", net=-0.001)
    assert F.apply(d, _rows(29, 0.15))["cells"][CELL]["leaves"][0]["pick"] == "NO_BET"
    assert F.apply(d, _rows(90, 0.15))["cells"][CELL]["leaves"][0]["pick"] == "RIDE"


def _ledger(ticker="KXNBAPTS-26DEC01AAABBB-X-20", ts="2027-01-01T10:00:00Z", outcome=1.0, **kw):
    return {"ticker": ticker, "ts": ts, "sport": "nba", "market_type": "NBA_PLAYER_POINTS", "band": "T2", "game_key": "nba:g1", "outcome": outcome,
            "yes_bid": 0.20, "yes_ask": 0.22, "candidate_arms": {"ride": {"side": "YES", "price": 0.22}, "fade": {"side": "NO", "price": 0.80},
                                                                 "momentum": {"side": None, "price": None}}, **kw}


def test_evidence_first_row_sealed_and_late_rows_out():
    tip = datetime(2027, 1, 1, 23, tzinfo=timezone.utc)
    rows = [_ledger(), _ledger(ts="2027-01-01T12:00:00Z", outcome=0.0),                      # later row of the same ticker: ignored
            _ledger(ticker="SEALED"), _ledger(ticker="LATE", ts="2027-01-02T00:00:00Z")]
    got = F.evidence(rows, _doc(), lambda r: r["ticker"] == "SEALED", lambda r: tip, lambda t: t.date().isoformat())
    by = {r["name"].split(":")[1]: r for r in got}
    assert set(by) == {"RIDE", "FADE"}
    assert by["RIDE"]["tickers"] == ["KXNBAPTS-26DEC01AAABBB-X-20"] and by["RIDE"]["games"] == 1
    assert 0.76 < by["RIDE"]["value"] < 0.78 and -0.82 < by["FADE"]["value"] < -0.80
    assert all(OM.check_lesson(r) == [] for r in got)


def test_why_lists_the_nights():
    rows = _rows(3, 0.01)
    assert [r["tickers"] for r in F.why(rows, "NBA_PLAYER_POINTS", "T2", "price=0.15-0.35", "RIDE")] == [["T0"], ["T1"], ["T2"]]


def test_neighbours_share_the_surprise():
    other = ("NBA_PLAYER_REBOUNDS|T2", KEY[1], KEY[2])
    priors = {KEY: (0.02, 0.006, 900), other: (0.02, 0.006, 900)}
    nights = {_day(i): {KEY: (-0.1, 6), other: (0.02, 6)} for i in range(5)}
    pooled, alone = F.walk(priors, copy.deepcopy(nights)), F.walk(priors, nights, pool=False)
    assert alone[KEY]["net"] <= pooled[KEY]["net"] <= pooled[other]["net"] <= alone[other]["net"]
