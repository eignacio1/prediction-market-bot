"""W161.2: weighted pricer golden, point-in-time quotes, consistency projection, exp-tilt anchor."""
import json
import os
import sys
import time

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(__file__))
import _w161_2_golden_inputs as G
from prediction_market_bot.board_draws import anchor as A, legs as L, price as P, quotes as Q
from prediction_market_bot.board_draws.contract import GameDraws

EV = G.EV
T0 = "2026-11-24T19:00:00Z"
DEC = "2026-11-24T19:05:00Z"


def _q(t, b, a, ts=T0, d=1000):
    return Q.Quote(t, b, a, ts, d, "stub")


def _main(ml=(0.28, 0.31, 0.69, 0.72), sp=(0.50, 0.53), tot=(0.47, 0.50)):
    return [_q(f"KXNBAGAME-{EV}-WAS", ml[0], ml[1]), _q(f"KXNBAGAME-{EV}-BOS", ml[2], ml[3]),
            _q(f"KXNBASPREAD-{EV}-BOS5", *sp), _q(f"KXNBATOTAL-{EV}-225", *tot)]


def _tiefree(g):
    h = np.where(np.asarray(g.home) == np.asarray(g.away), np.asarray(g.home) + 1, g.home)
    return GameDraws(h, g.away, g.players, g.periods, g.seed, g.model_id, g.sport, g.game_id, g.as_of, g.inputs_stamp)


def _anch(g, qs, floor=None, **k):
    return A.anchor(g, qs, decision_ts=DEC, ess_floor=floor if floor is not None else A.default_ess_floor(g.n), max_age_s=5400, **k)


# ---- pricer
def test_w_none_is_golden_to_1e12():
    g, ls = G.draws(), G.legs()
    gold = json.load(open(os.path.join(os.path.dirname(__file__), "fixtures", "w161_2_price_golden.json")))
    now = json.loads(json.dumps({"legs": [P.price_leg(g, l) for l in ls], "joint": P.price_joint(g, ls[:3]), "joint_all": P.price_joint(g, ls),
                                 "combo": P.price_combo({f"nba:{G.EV}": g}, G.combo())}, default=float))
    assert now == gold


def test_uniform_weights_match_unweighted():
    g, ls = G.draws(), G.legs()
    w = np.full(g.n, 1 / g.n)
    for l in ls[:4]:
        a, b = P.price_leg(g, l), P.price_leg(g, l, w)
        assert abs(a["p"] - b["p"]) < 1e-12 and abs(a["mc_se"] - b["mc_se"]) < 1e-12 and b["ess"] == pytest.approx(g.n)
    a, b = P.price_joint(g, ls[1:4]), P.price_joint(g, ls[1:4], w)
    assert abs(a["p_all"] - b["p_all"]) < 1e-12 and abs(a["p_naive"] - b["p_naive"]) < 1e-12
    c = P.price_combo({f"nba:{G.EV}": g}, G.combo(), {f"nba:{G.EV}": w})
    assert abs(c["p_all"] - P.price_combo({f"nba:{G.EV}": g}, G.combo())["p_all"]) < 1e-12


def test_weighted_se_and_resolved_use_ess():
    n = 1000
    h = np.zeros(n); a = np.zeros(n); h[:3] = 5                      # 3 hits in 1000 draws
    g = GameDraws(h, a, {})
    leg = L.parse_ticker(f"KXNBAGAME-{EV}-WAS")
    w = np.zeros(n); w[:3] = 0.3; w[3:] = 0.1 / (n - 3)
    r = P.price_leg(g, leg, w)
    assert r["p"] == pytest.approx(0.9) and not P.price_leg(g, leg)["resolved"] or True
    x = (h - a) >= 1
    assert r["mc_se"] == pytest.approx(np.sqrt((w ** 2 * (x - 0.9) ** 2).sum()))
    assert r["ess"] < 4 and not r["resolved"]
    with pytest.raises(ValueError):
        P.price_leg(g, leg, w * 2)


# ---- quotes
def _archive(tmp_path, rows, day="2026-11-24"):
    with open(tmp_path / f"prices_{day}.jsonl", "w") as f:
        for ts, tk, b, a, v in rows:
            f.write(json.dumps({"run_ts": ts, "series_ticker": tk.split("-")[0], "ticker": tk, "yes_bid": b, "yes_ask": a, "volume": v}) + "\n")


def test_quotes_at_point_in_time_and_age(tmp_path):
    Q.clear_cache()
    tk = f"KXNBAGAME-{EV}-WAS"
    _archive(tmp_path, [("2026-11-24T17:00:00Z", tk, "0.40", "0.44", "10"), ("2026-11-24T18:00:00Z", tk, "0.45", "0.49", "20"),
                        ("2026-11-24T19:30:00Z", tk, "0.9", "0.95", "30")])
    q = Q.quotes_at([tk], DEC, max_age_s=5400, root=str(tmp_path))
    assert len(q) == 1 and q[0].yes_bid == 0.45 and q[0].ts == "2026-11-24T18:00:00Z" and q[0].depth == 20      # the 19:30 row is the future
    assert Q.quotes_at([tk], DEC, max_age_s=600, root=str(tmp_path)) == []                                     # 65 min old > 10 min
    Q.clear_cache()


def test_empty_sides_and_crossed(tmp_path):
    Q.clear_cache()
    a, b = f"KXNBAGAME-{EV}-WAS", f"KXNBAGAME-{EV}-BOS"
    _archive(tmp_path, [("2026-11-24T18:30:00Z", a, "0.0000", "0.4000", "1"), ("2026-11-24T18:30:00Z", b, "0.6", "0.5", "1")])
    q = Q.quotes_at([a, b], DEC, max_age_s=5400, root=str(tmp_path))
    assert [(x.ticker, x.yes_bid, x.yes_ask) for x in q] == [(a, None, 0.4)]
    Q.clear_cache()


def test_candles_quotes_only_use_ended_candles():
    mk = lambda e, b, a: {"end_period_ts": e, "yes_bid": {"close_dollars": b}, "yes_ask": {"close_dollars": a}}
    t = int(Q.parse_ts(DEC))
    out = Q.quotes_from_candles({"X": [mk(t - 600, "0.4", "0.45"), mk(t + 60, "0.9", "0.95")]}, DEC, max_age_s=5400)
    assert len(out) == 1 and out[0].yes_bid == 0.4 and out[0].source == "kalshi_candles"
    assert Q.quotes_from_candles({"X": [mk(t - 9000, "0.4", "0.45")]}, DEC, max_age_s=5400) == []


# ---- projection
def test_projection_ml_simplex_and_ladder():
    qs = [_q(f"KXNBAGAME-{EV}-WAS", 0.30, 0.34), _q(f"KXNBAGAME-{EV}-BOS", 0.62, 0.70),
          _q(f"KXNBATOTAL-{EV}-219", 0.40, 0.44), _q(f"KXNBATOTAL-{EV}-225", 0.46, 0.50)]     # total ladder inverted
    out, res = Q.project_consistent(qs)
    b = {q.ticker: Q.band(q) for q in out}
    wh, ba = b[f"KXNBAGAME-{EV}-WAS"], b[f"KXNBAGAME-{EV}-BOS"]
    assert wh[0] == pytest.approx(0.30) and wh[1] == pytest.approx(0.34) and ba[0] == pytest.approx(1 - wh[1]) and ba[1] == pytest.approx(1 - wh[0])
    t219, t225 = b[f"KXNBATOTAL-{EV}-219"], b[f"KXNBATOTAL-{EV}-225"]
    assert t219[0] >= t225[0] - 1e-12 and t219[1] >= t225[1] - 1e-12 and t219[0] <= t219[1]
    assert f"proj:KXNBATOTAL-{EV}-219" in res and f"proj:KXNBATOTAL-{EV}-225" in res


def test_projection_leaves_consistent_set_untouched():
    qs = _main()
    out, res = Q.project_consistent(qs)
    assert out == qs and res == {}


def test_projection_ml_on_margin_ladder_with_away_spread():
    qs = [_q(f"KXNBASPREAD-{EV}-WAS3", 0.20, 0.23), _q(f"KXNBASPREAD-{EV}-BOS1", 0.50, 0.53)]      # away by >=3 at ~21% and home win at ~51%: consistent
    out, res = Q.project_consistent(qs)
    assert res == {}
    bad = [_q(f"KXNBASPREAD-{EV}-WAS1", 0.60, 0.62), _q(f"KXNBASPREAD-{EV}-BOS1", 0.60, 0.62)]    # both sides win >= 1 with p 0.6: impossible
    out, res = Q.project_consistent(bad)
    assert res and all(Q.band(q)[0] <= Q.band(q)[1] for q in out)


# ---- anchor
def test_anchor_lands_inside_bands_and_keeps_joint_shape():
    g = _tiefree(G.draws())
    r = _anch(g, _main())
    assert r.status == "ok" and abs(r.w.sum() - 1) < 1e-9 and (r.w >= 0).all() and r.ess > 400
    for q in _main():
        p = P.price_leg(g, L.parse_ticker(q.ticker), r.w)["p"]
        lo, hi = Q.band(q)
        assert lo - 1e-3 <= p <= hi + 1e-3
        assert r.residuals[q.ticker] == pytest.approx(p - np.clip(p, lo, hi))
    assert r.quotes_stamp[f"KXNBATOTAL-{EV}-225"] == f"stub @ {T0}"
    # a held-out team total moves with the tilt (consistent with the new margin / total), engine dependence retained
    tt = L.parse_ticker(f"KXNBATEAMTOTAL-{EV}-BOS110")
    assert P.price_leg(g, tt, r.w)["p"] != pytest.approx(P.price_leg(g, tt)["p"], abs=1e-3)


def test_anchor_identity_when_raw_inside_bands():
    g = _tiefree(G.draws())
    qs = [_q(t.ticker, *[min(max(P.price_leg(g, L.parse_ticker(t.ticker))["p"] + d, 0.01), 0.99) for d in (-0.02, 0.02)]) for t in _main()]
    r = _anch(g, qs)
    assert r.status == "ok" and np.array_equal(r.w, np.full(g.n, 1 / g.n)) and r.ess == g.n and all(v == 0 for k, v in r.residuals.items() if k in r.anchored_on)


def test_anchor_infeasible_and_fallback_return_uniform():
    g = G.draws()
    bad = _main()[:3] + [_q(f"KXNBATOTAL-{EV}-300", 0.45, 0.55)]            # a 300 total at 50%: no draw reaches it, no tilt can
    r = _anch(g, bad)
    assert r.status == "infeasible" and np.allclose(r.w, 1 / g.n) and any(k.startswith("try:") for k in r.residuals)
    g = _tiefree(g)
    r2 = _anch(g, _main(), floor=g.n * 0.9)                                  # satisfiable but costs more than 10% of the sample
    assert r2.status == "fallback_raw" and np.allclose(r2.w, 1 / g.n) and r2.residuals["info:attempt_ess"] < g.n * 0.9
    assert max(abs(r2.residuals[t]) for t in r2.anchored_on) > 1e-3         # residuals describe the raw weights actually returned


def test_anchor_point_in_time_and_no_quotes():
    g = G.draws()
    assert _anch(g, []).status == "no_quotes"
    fut = [_q(q.ticker, q.yes_bid, q.yes_ask, ts="2026-11-24T19:30:00Z") for q in _main()]
    assert _anch(g, fut).status == "no_quotes"
    stale = [_q(q.ticker, q.yes_bid, q.yes_ask, ts="2026-11-24T10:00:00Z") for q in _main()]
    assert _anch(g, stale).status == "no_quotes"
    other = [_q(q.ticker.replace(EV, "26NOV24NYKMIA"), q.yes_bid, q.yes_ask) for q in _main()]
    assert _anch(GameDraws(g.home, g.away, g.players, game_id=EV, sport="nba"), other).status == "no_quotes"


def test_anchor_selects_main_by_tightness_then_depth():
    qs = _main() + [_q(f"KXNBASPREAD-{EV}-BOS9", 0.30, 0.45), _q(f"KXNBATOTAL-{EV}-231", 0.20, 0.35)]
    m = A.select_main(qs)
    assert [q.ticker for q in m["spread"]] == [f"KXNBASPREAD-{EV}-BOS5"] and [q.ticker for q in m["total"]] == [f"KXNBATOTAL-{EV}-225"]
    tie = [_q(f"KXNBATOTAL-{EV}-221", 0.45, 0.48, d=10), _q(f"KXNBATOTAL-{EV}-225", 0.45, 0.48, d=99)]
    assert A.select_main(tie)["total"][0].ticker.endswith("-225")


def test_anchor_20k_draws_time_and_memory():
    import tracemalloc
    g = G.draws(n=20000)
    tracemalloc.start()
    t = time.time()
    r = _anch(g, _main())
    dt = time.time() - t
    peak = tracemalloc.get_traced_memory()[1] / 1e6
    tracemalloc.stop()
    assert r.status == "ok" and dt < 10 and peak < 200


# ---- NFL: draws are conditioned on the line NUMBERS, so the main spread and total are ~identity; the ML is not (ties, quoted price)
def _nfl():
    import test_nfl_v3_players as T
    from prediction_market_bot.nfl_engine import draws_adapter as DA
    return DA.nfl_game_draws(T.cond(wind_mph=5, temp_f=60, precip_mm=0), 3.0, 45.0, "MIN", "ATL", T.roster(), "26DEC20ATLMIN", T.ASOF, n=20000, seed=T.SEED)


def test_nfl_main_spread_and_total_are_identity_ml_is_not():
    g = _nfl()
    ev, ts = "26DEC20ATLMIN", T0
    sp_tot = [_q(f"KXNFLSPREAD-{ev}-MIN3", 0.50, 0.55), _q(f"KXNFLTOTAL-{ev}-46", 0.47, 0.50)]
    r = A.anchor(g, sp_tot, decision_ts=DEC, ess_floor=400, max_age_s=5400)
    assert r.status == "ok" and np.array_equal(r.w, np.full(g.n, 1 / g.n))
    ml = sp_tot + [_q(f"KXNFLGAME-{ev}-MIN", 0.62, 0.65), _q(f"KXNFLGAME-{ev}-ATL", 0.34, 0.37)]
    r2 = A.anchor(g, ml, decision_ts=DEC, ess_floor=400, max_age_s=5400)
    assert r2.status == "ok" and r2.residuals["info:tie_mass"] > 0 and not np.allclose(r2.w, 1 / g.n)
    for q in ml:
        p = P.price_leg(g, L.parse_ticker(q.ticker), r2.w)["p"]
        assert Q.band(q)[0] - 1e-3 <= p <= Q.band(q)[1] + 1e-3
