"""W162.2: props / parlays scorer (12_EXPLORATORY/props_parlays). Fixtures only: no network, no box store, no outcome from a real game."""
import importlib.util
import math
import os
import sys
import urllib.parse

import numpy as np
import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
PP = os.path.join(HERE, "..", "12_EXPLORATORY", "props_parlays")
sys.path.insert(0, PP)
import ppl  # noqa: E402
import run  # noqa: E402
from prediction_market_bot.board_draws import quotes as Q  # noqa: E402

TIP = "2026-10-21T01:50:00Z"          # a pre-floor tip
DEC = "2026-10-21T00:50:00Z"
T = int(Q.parse_ts(DEC))


# ------------------------------------------------------------------------------------------------ fake Kalshi
class FakeAPI:
    """/markets?event_ticker=, /historical/markets?event_ticker=, /markets/candlesticks?market_tickers=. ``batch_limit``: more tickers than that
    in one call -> None (what the real endpoint does with long prop tickers)."""

    def __init__(self, markets, candles, batch_limit=10):
        self.markets, self.candles, self.batch_limit, self.calls = markets, candles, batch_limit, []

    def __call__(self, path):
        self.calls.append(path)
        u = urllib.parse.urlparse(path)
        q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
        if u.path == "/markets" and "event_ticker" in q:
            return {"markets": self.markets.get(q["event_ticker"], [])}
        if u.path == "/historical/markets":
            return {"markets": []}
        if u.path == "/markets/candlesticks":
            ts = q["market_tickers"].split(",")
            if len(ts) > self.batch_limit:
                return None
            return {"markets": [{"market_ticker": t, "candlesticks": self.candles.get(t, [])} for t in ts]}
        return None


def candle(end, bid, ask, trade=None):
    return {"end_period_ts": end, "yes_bid": {"close_dollars": f"{bid:.4f}"}, "yes_ask": {"close_dollars": f"{ask:.4f}"},
            "price": {"close_dollars": None if trade is None else f"{trade:.4f}"}}


def mk(ticker, result):
    return {"ticker": ticker, "result": result}


# ------------------------------------------------------------------------------------------------ fetch layer
def test_batch_candles_survives_the_endpoint_that_answers_empty_for_big_batches():
    ts = [f"KXNBAPTS-26OCT20OKCSAS-OKCSGILGEOUSALEXANDER2-{i}" for i in range(43)]
    api = FakeAPI({}, {t: [candle(T - 60, 0.4, 0.5)] for t in ts})
    out, failed = ppl.batch_candles(api, ts, T - 3600, T)
    assert failed == [] and set(out) == set(ts) and all(len(v) == 1 for v in out.values())
    assert max(len(urllib.parse.parse_qs(urllib.parse.urlparse(c).query)["market_tickers"][0].split(",")) for c in api.calls) <= 10


def test_a_ticker_whose_calls_fail_is_reported_failed_not_unquoted():
    api = FakeAPI({}, {}, batch_limit=0)                 # every call answers None
    out, failed = ppl.batch_candles(api, ["A-1", "A-2", "A-3"], 0, 10)
    assert failed == ["A-1", "A-2", "A-3"] and out == {}


# ------------------------------------------------------------------------------------------------ admissibility
def test_admissible_and_decision():
    assert ppl.admissible("2026-11-06T01:02:59Z") and not ppl.admissible("2026-11-06T01:03:00Z")
    assert ppl.decision_ts(TIP) == DEC


def test_collect_game_refuses_an_inadmissible_game():
    with pytest.raises(AssertionError):
        run.collect_game(FakeAPI({}, {}), dict(sport="nba", suffix="26NOV10ABCDEF", tip="2026-11-11T00:00:00Z"))


# ------------------------------------------------------------------------------------------------ stand-in and engine columns
@pytest.mark.parametrize("stat,line,p", [("points", 20, 0.55), ("rebounds", 8, 0.4), ("assists", 6, 0.62), ("threes", 3, 0.35),
                                          ("PASSYDS", 250, 0.5), ("RECYDS", 60, 0.45), ("RSHYDS", 55, 0.3), ("goals", 1, 0.3)])
def test_standin_reproduces_its_anchor_rung_and_decreases_with_the_line(stat, line, p):
    assert ppl.standin_p(stat, line, p, line) == pytest.approx(p, abs=1e-4)
    ps = [ppl.standin_p(stat, line, p, line + d) for d in (0, 1, 3, 6)]
    assert all(a >= b for a, b in zip(ps, ps[1:])) and ps[-1] < ps[0]


def test_standin_has_no_shape_for_a_derived_stat_and_cv_scale_moves_it():
    assert ppl.standin_p("pra", 30, 0.5, 35) is None
    lo, hi = ppl.standin_p("points", 20, 0.5, 30, 0.8), ppl.standin_p("points", 20, 0.5, 30, 1.25)
    assert lo < hi                                       # a wider shape puts more mass far from the anchor rung


def test_engine_rung_is_exact_at_the_anchor_and_none_when_one_sided():
    x = np.random.default_rng(0).poisson(18, 5000).astype(float)
    assert ppl.engine_rung_p(x, 18, 0.62, 18) == pytest.approx(0.62, abs=1e-9)
    assert ppl.engine_rung_p(x, 18, 0.62, 25) < ppl.engine_rung_p(x, 18, 0.62, 20) < 0.62
    assert ppl.engine_rung_p(np.full(100, 5.0), 10, 0.5, 12) is None        # the draws never reach the rung
    w = np.zeros(5000); w[:10] = 0.1
    assert ppl.engine_p(x, 18, w) == pytest.approx(0.1 * float((x[:10] >= 18).sum()))


# ------------------------------------------------------------------------------------------------ ladders
def _q(t, bid, ask, ts="2026-10-21T00:40:00Z"):
    return Q.Quote(t, bid, ask, ts, None, "kalshi_candles")


def test_ladder_main_rung_is_nearest_half_and_unsettled_rungs_are_left_out():
    base = "KXNBAPTS-26OCT20OKCSAS-SASDFOX4"
    qs = [_q(f"{base}-{n}", b, a) for n, b, a in ((10, .9, .92), (15, .6, .62), (20, .3, .32), (25, .08, .1), (30, .02, .03))]
    res = {f"{base}-{n}": r for n, r in ((10, "yes"), (15, "yes"), (20, "no"), (25, "no"))}      # 30 has no result
    lad = ppl.ladders(qs, res)
    (key, rungs), = lad.items()
    assert key == ("home", "DFOX", "points") and [r["line"] for r in rungs] == [10, 15, 20, 25]
    assert ppl.pick_main(rungs)["line"] == 15


# ------------------------------------------------------------------------------------------------ scoring
def _rows(n_games=30, better=True, drop=0):
    rng = np.random.default_rng(1)
    rows = []
    for g in range(n_games):
        for k in range(4):
            p = rng.uniform(0.15, 0.85)
            y = float(rng.random() < p)
            rows.append(dict(game=f"g{g}", y=y, a=(p if better else 0.5), c=0.5, extra=None if (g < drop) else p))
    return rows


def test_table_scores_paired_and_counts_dropped_rows():
    t = ppl.table(_rows(better=True), ["a", "c"], [("a", "c")])
    m, lo, hi = t["logloss_diff_a_minus_c"]
    assert lo <= m <= hi and m < 0 and hi < 0.0          # the informed column is better, interval below zero
    t2 = ppl.table(_rows(drop=5), ["a", "extra"], [("a", "extra")])
    assert t2["rows_dropped_missing_column"] == 5 * 4 and t2["rows"] == (30 - 5) * 4


def test_lift_summary_matches_a_model_whose_joint_is_right():
    rng = np.random.default_rng(2)
    rows = []
    for i in range(600):
        prod = 0.2
        joint_true = 0.3                                  # true lift 1.5
        rows.append(dict(game=f"g{i % 60}", y=float(rng.random() < joint_true), good_joint=joint_true, good_prod=prod, indep_joint=prod, indep_prod=prod))
    s = ppl.lift_summary(rows, ["good", "indep"], b=400)
    assert s["good"]["model_lift"] == pytest.approx(1.5) and s["indep"]["model_lift"] == pytest.approx(1.0)
    assert s["good"]["realised_lift"] == pytest.approx(s["indep"]["realised_lift"])
    lo, hi = s["good"]["log_ratio_model_over_realised_ci90"]
    assert lo < 0 < hi or abs(lo) < 0.1                   # the right model's ratio interval covers ~0
    assert s["indep"]["log_ratio_model_over_realised_ci90"][1] < 0       # independence under-states the realised lift


def test_last_trade_is_not_a_quote_and_respects_age_and_time():
    cs = [candle(T - 7200, 0.4, 0.5, trade=0.45), candle(T - 600, 0.4, 0.5, trade=0.5), candle(T + 60, 0.4, 0.5, trade=0.9)]
    assert ppl.last_trade_at(cs, T)["price"] == 0.5 and ppl.last_trade_at(cs, T)["age_s"] == 600
    assert ppl.last_trade_at(cs, T - 3000)["price"] == 0.45
    assert ppl.last_trade_at(cs, T - 20000) is None


# ------------------------------------------------------------------------------------------------ end to end on a fake game
SUF = "26OCT20OKCSAS"


def _fake_game():
    markets, candles = {}, {}
    def add(series, rows):
        markets[f"{series}-{SUF}"] = [mk(t, r) for t, r, _ in rows]
        for t, _, qd in rows:
            if qd:
                candles[t] = [candle(T - 300, *qd)]
    add("KXNBAGAME", [(f"KXNBAGAME-{SUF}-SAS", "yes", (.5, .52)), (f"KXNBAGAME-{SUF}-OKC", "no", (.47, .49))])
    add("KXNBASPREAD", [(f"KXNBASPREAD-{SUF}-SAS3", "yes", (.55, .57)), (f"KXNBASPREAD-{SUF}-SAS8", "no", (.30, .32))])
    add("KXNBATOTAL", [(f"KXNBATOTAL-{SUF}-221", "yes", (.52, .54)), (f"KXNBATOTAL-{SUF}-231", "no", (.30, .32))])
    base = f"KXNBAPTS-{SUF}-SASDFOX4"
    add("KXNBAPTS", [(f"{base}-10", "yes", (.9, .92)), (f"{base}-15", "yes", (.6, .62)), (f"{base}-20", "no", (.3, .32)), (f"{base}-25", "no", None)])
    add("KXNBAREB", [(f"KXNBAREB-{SUF}-SASDFOX4-4", "yes", (.5, .52))])               # one rung only: no held-out rung
    return FakeAPI(markets, candles)


def test_collect_coverage_and_rows_on_a_fake_game():
    api = _fake_game()
    rec = run.collect_game(api, dict(sport="nba", suffix=SUF, tip=TIP, season="2026-27"))
    assert rec["decision"] == DEC and rec["failed"] == []
    cov = run.coverage([rec])["nba"]
    pts = cov["families"]["KXNBAPTS"]
    assert cov["games_with_main_ml_spread_total"] == 1
    assert pts["markets"] == 4 and pts["markets_two_sided_at_tip-1h"] == 3 and pts["ladders_scoreable(>=2 rungs)"] == 1 and pts["heldout_rungs"] == 2
    assert pts["games_scoreable_and_game_anchorable"] == 1
    assert cov["families"]["KXNBAREB"]["ladders_scoreable(>=2 rungs)"] == 0
    rows, status = run.prop_rows([rec])
    assert status == {} and len(rows) == 2 and {r["line"] for r in rows} == {10, 20} and all(r["main_line"] == 15 for r in rows)
    assert all(r["engine"] is None and r["standin"] is not None for r in rows)
    t = run.score_tables(rows)["all"]
    assert t["standin_vs_mid"]["rows"] == 2 and "engine_set" not in t


def test_coverage_reads_no_outcome():
    rec = run.collect_game(_fake_game(), dict(sport="nba", suffix=SUF, tip=TIP))
    for fam in rec["families"].values():
        for q in fam["quotes"]:
            q["result"] = "BOOM"                          # corrupt every settlement: coverage must not care
    assert run.coverage([rec])["nba"]["families"]["KXNBAPTS"]["markets_two_sided_at_tip-1h"] == 3


def test_combo_rows_price_same_game_legs_and_say_why_others_are_not_scored():
    rec = run.collect_game(_fake_game(), dict(sport="nba", suffix=SUF, tip=TIP))
    legs = lambda *ts: [dict(market_ticker=t, side="yes") for t in ts]
    sample = [
        dict(ticker="C1", same_game=True, suffixes=[SUF], result="yes", trade=dict(price=0.3, age_s=100), legs=legs(f"KXNBASPREAD-{SUF}-SAS3", f"KXNBATOTAL-{SUF}-221")),
        dict(ticker="C2", same_game=True, suffixes=[SUF], result="no", trade=None, legs=legs(f"KXNBATOTAL-{SUF}-221")),
        dict(ticker="C3", same_game=True, suffixes=[SUF], result="no", trade=dict(price=0.2, age_s=5), legs=legs(f"KXNBAPTS-{SUF}-SASDFOX4-20", f"KXNBATOTAL-{SUF}-221")),
        dict(ticker="C4", same_game=False, suffixes=[SUF, "26OCT21AAABBB"], result="no", trade=dict(price=0.2, age_s=5), legs=legs(f"KXNBATOTAL-{SUF}-221")),
        dict(ticker="C5", same_game=True, suffixes=[SUF], result="no", trade=dict(price=0.2, age_s=5), legs=legs(f"KXNBAREB-{SUF}-SASDFOX4-4")),   # one-rung ladder: no main rung to anchor?
        dict(ticker="C6", same_game=True, suffixes=[SUF], result="no", trade=dict(price=0.2, age_s=5), legs=legs(f"KXNBA1HSPREAD-{SUF}-SAS3")),
    ]
    rows, why = run.combo_rows(sample, {SUF: rec})
    by = {r["ticker"]: r for r in rows}
    assert set(by) == {"C1", "C3", "C5"} and by["C1"]["bar"] == 0.3
    assert why == {"no_trade_price_or_result": 1, "not_same_game": 1, "has_period_or_unmodelled_leg": 1}
    # full-game legs only: the stand-in's margin and total are independent, so a spread leg and a total leg have lift ~ 1
    assert by["C1"]["standin_joint"] / by["C1"]["standin_prod"] == pytest.approx(1.0, abs=0.05)
    # a player leg is an independent generic-shape marginal anchored at the player's main rung (points 15 @ mid 0.61): joint = game leg x that marginal
    p20 = ppl.standin_p("points", 15, 0.61, 20)
    g_only = run.combo_rows([dict(sample[0], ticker="G", legs=legs(f"KXNBATOTAL-{SUF}-221"))], {SUF: rec})[0][0]["standin_joint"]
    assert by["C3"]["standin_joint"] == pytest.approx(g_only * p20, rel=1e-9) and by["C3"]["n_player_legs"] == 1
    assert by["C5"]["standin_joint"] == pytest.approx(0.51, abs=1e-9)          # its own single rung: the ladder's main rung, so p = its mid
    assert all("engine" not in r for r in rows)


def test_universe_is_pre_floor_only():
    for sp in ("nba", "nfl"):
        u = run.universe(sp)
        assert u and all(ppl.admissible(g["tip"]) for g in u)
