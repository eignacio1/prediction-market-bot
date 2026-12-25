"""W175.1: an NFL player-prop row carries its band, quote, price, arm and candidate arms, and settles on what it paid."""
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from prediction_market_bot.board_draws import challenger as C
from prediction_market_bot.pregame_shadow.bands import band_for_horizon

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("board_ledger_settle", ROOT / "scripts" / "board_ledger_settle.py")
S = importlib.util.module_from_spec(_spec)
sys.modules["board_ledger_settle"] = S
_spec.loader.exec_module(S)

TD = "KXNFLTD-26DEC27BUFMIA-BUFJCOOK4-1"
REC = "KXNFLREC-26DEC27BUFMIA-BUFJCOOK4-3"


def _leg(ticker=TD):
    return C.L.parse_ticker(ticker)


def _row(bid=0.60, ask=0.64, band="T2", h=6.0):
    return {"sport": "nfl", "yes_bid": bid, "yes_ask": ask, "band": band, "horizon_hours_to_start": h}


def test_arm_is_no_bet_and_each_candidate_names_the_price_it_would_pay():
    d = C.prop_decision(_row(), _leg(), 0.55)
    assert (d["mid"], d["arm"], d["arm_reason"], d["band_reason"]) == (0.62, "NO_BET", "no_tested_rule", None)
    c = d["candidate_arms"]
    assert c["ride"] == {"side": "YES", "price": 0.64}
    assert c["fade"] == {"side": "NO", "price": 0.40}
    assert c["model"] == {"side": "NO", "price": 0.40}
    assert c["rest"] == {"side": "NO", "price": 0.36, "fill": "not_assumed"}


def test_no_price_and_one_sided_quotes_say_why():
    no_price = C.prop_decision(_row(), _leg(), None)["candidate_arms"]
    assert no_price["model"] == {"side": None, "price": None, "reason": "no_shape_price"} and no_price["ride"]["side"] == "YES"
    for bid, ask in ((0.0, 0.10), (0.90, 1.0), (None, 0.5)):
        d = C.prop_decision(_row(bid=bid, ask=ask), _leg(), 0.5)
        assert d["mid"] is None and d["arm"] == "NO_BET"
        assert {v["reason"] for v in d["candidate_arms"].values()} == {"no_two_sided_quote"}


def test_band_reason_and_nfl_kickoff_windows():
    # the chain runs 11:00Z: Sunday 18:00Z is T2, 20:25Z falls between windows, Sunday night (01:20Z next day) is T1
    assert [band_for_horizon(h) for h in (7.0, 9.4, 14.3)] == ["T2", None, "T1"]
    for h, why in ((None, "no_tip"), (-1.0, "started"), (9.4, "outside_band_windows")):
        assert C.prop_decision(_row(band=None, h=h), _leg(), None)["band_reason"] == why


def test_every_live_sport_market_carries_a_decision_and_no_other():
    assert C.prop_decision(_row(), _leg("KXNFLTOTAL-26DEC27BUFMIA-44"), 0.5)["arm"] == "NO_BET"           # W180.6: game lines take the same path
    assert set(C.prop_decision(_row(), _leg("KXMLBGAME-26JUL04NYYBOS-NYY"), 0.5).values()) == {None}
    assert set(C.DECISION_KEYS) <= set(C.FIELDS) and set(C.DECISION_KEYS) <= set(C.V2_ONLY)


class _Cache:
    calls = capped = 0

    def __init__(self, markets):
        self.markets = markets

    def get(self, ticker):
        return self.markets.get(ticker, {"status": "active", "result": ""})


def test_a_player_row_settles_on_the_value_it_paid(tmp_path):
    rows = [{"ticker": t, "ts": "2026-10-04T12:00:00Z", "sport": "nfl", "family": t.split("-")[0], "leg": {"kind": "player", "stat": s},
             "band": "T2", "row_source": "board", "draws": {"inputs_stamp": {"tip_utc": "2026-10-04T17:00:00Z"}}} for t, s in ((TD, "TD"), (REC, "REC"))]
    led = tmp_path / "BOARD_CHALLENGER.jsonl"
    led.write_text("".join(json.dumps(r) + "\n" for r in rows))
    cache = _Cache({TD: {"status": "finalized", "result": "scalar", "settlement_value_dollars": "0.0700"},
                    REC: {"status": "finalized", "result": "yes", "settlement_value_dollars": "1.0000"}})
    assert S.run(led, cache, now=datetime(2026, 10, 6, tzinfo=timezone.utc))["newly_settled"] == 2
    got = {r["ticker"]: r for r in S.rows_of(S.settled_path(led))}
    assert got[TD]["outcome"] == 0.07 and got[REC]["outcome"] == 1
    assert {r["settlement_source"] for r in got.values()} == {"kalshi_settlement_value"}
    counts = S.counts(led)["player_stat_band"]
    assert counts["nfl|TD|T2"] == {"logged": 1, "settled": 1, "unsettled": 0, "sealed": 0}
    assert "outcome" not in json.dumps(counts)


def test_value_cache_keeps_the_value_across_runs(tmp_path):
    market = {"status": "finalized", "result": "scalar", "settlement_value_dollars": "0.0700"}
    first = S.ValueCache(tmp_path / "v.jsonl", fetch=lambda t: market, sleep=lambda s: None)
    assert S.paid_value(first.get(TD)) == 0.07
    again = S.ValueCache(tmp_path / "v.jsonl", fetch=lambda t: 1 / 0, sleep=lambda s: None)
    assert S.paid_value(again.get(TD)) == 0.07


def test_no_player_rates_still_draws_the_game():
    """roster None used to raise AttributeError in team_slots, losing the game lines with the props."""
    from datetime import datetime, timezone

    from prediction_market_bot.nfl_engine import board_v3 as B3
    from prediction_market_bot.nfl_engine import draws_adapter as A
    from prediction_market_bot.nfl_engine.weather_factor import WeatherContext
    g = A.nfl_game_draws(B3.GameConditions(WeatherContext(source="none")), 2.5, 44.5, "PHI", "HOU", None, "nfl:26DEC24HOUPHI", datetime(2026, 12, 23, tzinfo=timezone.utc), n=400)
    assert g.players == {} and len(g.home) == 400 and g.inputs_stamp["player_rates"] == "none"
