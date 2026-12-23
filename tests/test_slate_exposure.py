"""W173.5: hand-built cases with known answers for c4_risk_engine.slate_exposure and the PM_SAME_GAME_DRAWS switch in row_sizing."""
import math
from datetime import datetime, timezone

import numpy as np
import pytest

from prediction_market_bot.c4_risk_engine import slate_exposure as sx
from prediction_market_bot.decision_trees import row_sizing as rs

ML = "KXNBAGAME-26DEC02TORSAS-SAS"      # SAS is home (game = date + away + home)
SPREAD = "KXNBASPREAD-26DEC02TORSAS-SAS4"
AWAY_ML = "KXNBAGAME-26DEC02TORSAS-TOR"
TOTAL = "KXNBATOTAL-26DEC02TORSAS-230"
OTHER = "KXNBAGAME-26DEC02LALBOS-BOS"
NOW = datetime(2026, 12, 2, 20, tzinfo=timezone.utc)


def leg(t, side="yes", p=0.5, stake=1.0):
    return {"ticker": t, "side": side, "price_yes": p, "stake_usd": stake}


def test_parse_and_loading_orientation():
    assert sx.parse(ML) == ("NBA", "GAME", "26DEC02TORSAS", "SAS", 0.0)
    assert sx.parse(TOTAL)[1:4:2] == ("TOTAL", "")
    assert sx.parse("KXNBAPTS-26DEC02TORSAS-TORX1-10") is None and sx.parse("KXMLBGAME-26JUL01NYYBOS-NYY") is None
    assert sx.loading("NBA", "GAME", "26DEC02TORSAS", "SAS") == (1.0, 0.0)
    assert sx.loading("NBA", "GAME", "26DEC02TORSAS", "TOR") == (-1.0, 0.0)
    a_m, a_t = sx.loading("NBA", "TEAMTOTAL", "26DEC02TORSAS", "SAS")
    rho = sx.GAME_SD["NBA"][2]
    assert a_m > 0 and a_t > a_m and a_m ** 2 + a_t ** 2 + 2 * rho * a_m * a_t == pytest.approx(1.0)


def test_nested_rungs_opposite_sides_and_other_games():
    ml, spread, away, total, other = (sx.draws(leg(t, p=p), 20000) for t, p in
                                      ((ML, 0.6), (SPREAD, 0.4), (AWAY_ML, 0.4), (TOTAL, 0.5), (OTHER, 0.5)))
    assert not (spread & ~ml).any()                      # covering a spread implies winning
    assert (ml ^ away).mean() > 0.999                    # one of the two teams wins
    assert ml.mean() == pytest.approx(0.6, abs=0.01)     # marginals stay the price
    assert abs(np.corrcoef(ml, total)[0, 1]) < 0.05 and abs(np.corrcoef(ml, other)[0, 1]) < 0.03
    # nested phi = sqrt(pa (1 - pb) / (pb (1 - pa))) with pa = 0.4 < pb = 0.6
    assert np.corrcoef(ml, spread)[0, 1] == pytest.approx(math.sqrt(0.4 * 0.4 / (0.6 * 0.6)), abs=0.01)


def test_variance_neutral_stake_known_answers():
    d = sx.draws(leg(ML), 2000)
    assert sx.variance_neutral_stake(1.0, 0.5, d, []) == 1.0
    assert sx.variance_neutral_stake(1.0, 0.5, d, [(1.0, 0.5, d)]) == pytest.approx(math.sqrt(2) - 1)   # same bet again
    assert sx.variance_neutral_stake(1.0, 0.5, d, [(1.0, 0.5, ~d)]) == 1.0                              # a hedge is never scaled up
    assert sx.dollar_sd(0.2) == pytest.approx(2.0)


def test_report_effective_bets():
    same = sx.report([leg(ML), leg(ML)])
    assert same["n_bets"] == 2 and same["effective_bets"] == pytest.approx(1.0, abs=0.05)
    apart = sx.report([leg(ML), leg(OTHER)], night_corr=0.0)
    assert apart["effective_bets"] == pytest.approx(2.0, abs=0.1)
    hundred = [leg(f"KXNBAGAME-26DEC02G{i:02d}SAS-SAS") for i in range(1)] + [leg("KXNBAPTS-26DEC02TORSAS-SASX1-10")]
    assert sx.report(hundred)["n_unmodelled"] == 1
    assert sx.report([])["n_bets"] == 0


def _order(t, side="yes"):
    return {"ticker": t, "event_ticker": t.rsplit("-", 1)[0], "side": side, "price_yes": 0.5, "stake_usd": 1.0,
            "ts": "2026-12-02T19:00:00Z", "arm": "RIDE", "order_id": "o1"}


def _decide(placed, mid=0.4):
    row = {"market_ticker": SPREAD, "event_ticker": SPREAD.rsplit("-", 1)[0], "mid": mid, "market_type": "NBA_SPREAD", "band": "T1"}
    return rs.order_decision(row, {"branch": "RIDE", "arm": "RIDE", "side": "yes"}, "yes", 1.0, placed, NOW)


def test_switch_off_is_the_old_sizing(monkeypatch):
    monkeypatch.delenv(sx.SWITCH_ENV, raising=False)
    monkeypatch.setattr(rs, "DRAWS_PROVIDER", None)
    base = _decide([])
    for v in (None, "", "off", "1", "true"):
        if v is not None:
            monkeypatch.setenv(sx.SWITCH_ENV, v)
        assert _decide([_order(ML)]) == base            # moneyline + spread on one game sized as unrelated, exactly as today
    import zlib
    assert (rs.leg_draws({"ticker": ML, "side": "yes"}) == (np.random.default_rng(zlib.crc32(ML.encode())).random(rs.N_DRAWS) < 0.5)).all()


def test_switch_on_cuts_the_second_leg_of_one_game_only(monkeypatch):
    monkeypatch.setattr(rs, "DRAWS_PROVIDER", None)
    monkeypatch.setenv(sx.SWITCH_ENV, "on")
    first, second, elsewhere = _decide([]), _decide([_order(ML)]), _decide([_order(OTHER)])
    assert elsewhere.stake_usd == first.stake_usd and "same_game_variance" not in elsewhere.binding_caps
    # nested phi at prices 0.4 / 0.5 = sqrt(.4*.5 / (.5*.6)) = 0.816 (< MERGE_PHI); b = 0.816 * 1.0 / sqrt(1.5) = 0.667; s = sqrt(b^2+1) - b = 0.535
    assert second.stake_usd == pytest.approx(0.535, abs=0.02) and "same_game_variance" in second.binding_caps
    assert second.kelly_placed is False and second.kelly_fraction_live == 0.0
    assert _decide([_order(ML, "no")]).stake_usd == first.stake_usd   # opposite direction: not cut, not raised

    # priced like the moneyline the spread is the same bet: phi >= MERGE_PHI, the existing cluster cap now binds and nothing more is staked
    same = _decide([_order(ML)], mid=0.5)
    assert same.stake_usd == 0.0 and "same_game_cluster" in same.binding_caps


def test_expected_shortfall_of_one_bet_is_the_stake():
    r = sx.report([{"ticker": "KXNBAGAME-26DEC01BOSNYK-NYK", "side": "yes", "price_yes": 0.5, "stake_usd": 10.0}], n=5000)
    assert abs(r["expected_shortfall_1pct_usd"] - 10.0) < 1e-9  # the worst 1% of one coin flip loses the whole stake
