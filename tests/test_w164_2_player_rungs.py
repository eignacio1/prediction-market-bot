"""W164.2: anchor(..., player_rungs=True): each quoted player's main rung lands inside its band, from one joint weight vector."""
import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(__file__))
from prediction_market_bot.board_draws import anchor as A, challenger as C, legs as L, price as P, quotes as Q
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.decision_trees.router import Evidence

EV = "26DEC18BOSNYK"                       # BOS away, NYK home
DEC = "2026-12-18T23:00:00Z"
T0 = "2026-12-18T22:50:00Z"
PTS = f"KXNBAPTS-{EV}-NYKJBRUNSON11-%d"
REB = f"KXNBAREB-{EV}-NYKJBRUNSON11-%d"
OTH = f"KXNBAPTS-{EV}-BOSJTATUM0-%d"


def _q(t, b, a, d=1000):
    return Q.Quote(t, b, a, T0, d, "stub")


def draws(n=20000, seed=3):
    r = np.random.default_rng(seed)
    z = r.standard_normal(n)
    home = np.rint(111 + 11 * z + 9 * r.standard_normal(n))
    away = np.rint(108 + 11 * z + 9 * r.standard_normal(n))
    pts = np.clip(np.rint(0.20 * home - 1 + 6 * r.standard_normal(n)), 0, None).astype(int)
    reb = np.clip(np.rint(4 + 0.5 * (pts - pts.mean()) / 6 * 2 + 2.5 * r.standard_normal(n)), 0, None).astype(int)      # correlated with pts
    oth = np.clip(np.rint(25 + 7 * r.standard_normal(n)), 0, None).astype(int)                                        # independent of the others
    pl = {("home", "JBRUNSON", "points"): pts, ("home", "JBRUNSON", "rebounds"): reb, ("away", "JTATUM", "points"): oth}
    return GameDraws(home, away, pl, None, seed, "t", "nba", EV, "2026-12-18T20:00:00Z", {"x": "y @ t"})


def _p(g, ticker, w=None):
    return P.price_leg(g, L.parse_ticker(ticker), w)["p"]


def _anch(g, qs, **k):
    return A.anchor(g, qs, decision_ts=DEC, ess_floor=A.default_ess_floor(g.n), max_age_s=5400, **k)


def test_false_is_byte_identical_and_player_quotes_are_ignored():
    g = draws()
    game = [_q(f"KXNBATOTAL-{EV}-225", 0.40, 0.44), _q(f"KXNBASPREAD-{EV}-NYK3", 0.50, 0.54), _q(f"KXNBAGAME-{EV}-NYK", 0.55, 0.59),
            _q(f"KXNBAGAME-{EV}-BOS", 0.41, 0.45)]
    pq = [_q(PTS % 20, 0.20, 0.24)]
    base = _anch(g, game)
    for r in (_anch(g, game + pq), _anch(g, game + pq, player_rungs=False), _anch(g, game, player_rungs=True)):
        assert r.status == base.status and np.array_equal(r.w, base.w) and r.anchored_on == base.anchored_on and dict(r.residuals) == dict(base.residuals)
    assert not any("JBRUNSON" in t for t in base.anchored_on)


def test_one_rung_point_band_is_the_two_bucket_rescale_to_1e9():
    g = draws()
    x = np.asarray(g.players[("home", "JBRUNSON", "points")])
    for line, pm in ((20, 0.30), (20, 0.62), (16, 0.80)):
        r = _anch(g, [_q(PTS % line, pm, pm)], player_rungs=True)
        assert r.status == "ok" and r.anchored_on == (PTS % line,)
        ind = x >= line
        p0 = ind.mean()
        ref = np.where(ind, pm / p0, (1 - pm) / (1 - p0)) / g.n
        assert np.abs(r.w - ref).max() < 1e-9 / g.n * g.n   # weights agree to 1e-9 absolute
        for l2 in (12, 18, 24, 30):
            # 1e-8: the L-BFGS-B dual (DUAL_TIGHT) converges to ~3e-9 on CI's BLAS vs ~1e-10 locally; 1e-8 is far below anchor.TOL (1e-3)
            assert abs(_p(g, PTS % l2, r.w) - float(((x >= l2) * ref).sum())) < 1e-8


def test_main_rung_lands_in_its_band_and_picks_the_tightest():
    g = draws()
    qs = [_q(PTS % 15, 0.60, 0.80), _q(PTS % 20, 0.20, 0.24), _q(PTS % 25, 0.02, 0.12)]
    assert A.select_player_mains(qs, g)[("home", "JBRUNSON", "points")].ticker == PTS % 20
    raw = _p(g, PTS % 20)
    r = _anch(g, qs, player_rungs=True)
    assert r.status == "ok" and r.anchored_on == (PTS % 20,)
    assert 0.20 - 1e-3 <= _p(g, PTS % 20, r.w) <= 0.24 + 1e-3 and abs(raw - 0.22) > 0.02    # the raw draws were outside the band
    assert r.residuals[PTS % 20] == pytest.approx(0.0, abs=1e-3)


def test_inside_band_is_identity():
    g = draws()
    raw = _p(g, PTS % 20)
    r = _anch(g, [_q(PTS % 20, raw - 0.01, raw + 0.01)], player_rungs=True)
    assert r.status == "ok" and np.allclose(r.w, 1.0 / g.n, atol=1e-15) and r.ess == pytest.approx(g.n)


def test_same_player_two_leg_combo_moves_with_the_tilt_and_stays_in_bounds():
    g = draws()
    a, b = L.parse_ticker(PTS % 18), L.parse_ticker(REB % 5)
    raw = P.price_joint(g, [a, b])
    for pm, direction in ((0.80, +1), (0.15, -1)):
        r = _anch(g, [_q(PTS % 18, pm, pm)], player_rungs=True)
        j = P.price_joint(g, [a, b], r.w)
        pa, pb = j["p_marginals"]
        assert max(0.0, pa + pb - 1) - 1e-12 <= j["p_all"] <= min(pa, pb) + 1e-12             # Frechet bounds under the tilted weights
        assert (j["p_all"] - raw["p_all"]) * direction > 0.02                                 # the joint moved the way the quoted leg moved
        assert abs(pa - pm) < 1e-6
        assert pb * direction > raw["p_marginals"][1] * direction                             # the correlated leg followed (engine dependence kept)


def test_unquoted_independent_player_is_not_moved_materially_and_absent_player_is_ignored():
    g = draws()
    raw_o = _p(g, OTH % 28)
    ghost = _q(f"KXNBAPTS-{EV}-NYKXNOBODY9-10", 0.40, 0.44)               # a player the draws do not carry
    r = _anch(g, [_q(PTS % 20, 0.50, 0.50), ghost], player_rungs=True)
    assert r.status == "ok" and r.anchored_on == (PTS % 20,)
    assert abs(_p(g, OTH % 28, r.w) - raw_o) < 0.012


def test_several_players_one_solve_all_inside_their_bands():
    g = draws()
    qs = [_q(PTS % 20, 0.45, 0.49), _q(REB % 5, 0.50, 0.54), _q(OTH % 28, 0.30, 0.34), _q(f"KXNBATOTAL-{EV}-225", 0.40, 0.44)]
    r = _anch(g, qs, player_rungs=True)
    assert r.status == "ok" and set(r.anchored_on) == {PTS % 20, REB % 5, OTH % 28, f"KXNBATOTAL-{EV}-225"}
    for tk, lo, hi in ((PTS % 20, 0.45, 0.49), (REB % 5, 0.50, 0.54), (OTH % 28, 0.30, 0.34)):
        assert lo - 1e-3 <= _p(g, tk, r.w) <= hi + 1e-3
    assert 0.40 - 1e-3 <= _p(g, f"KXNBATOTAL-{EV}-225", r.w) <= 0.44 + 1e-3
    assert r.ess < g.n and r.ess >= A.default_ess_floor(g.n)


def test_a_rung_the_draws_cannot_reach_is_skipped_not_infeasible():
    g = draws()
    r = _anch(g, [_q(PTS % 80, 0.30, 0.34), _q(f"KXNBATOTAL-{EV}-225", 0.40, 0.44)], player_rungs=True)
    assert r.status == "ok" and r.anchored_on == (f"KXNBATOTAL-{EV}-225",) and r.residuals[f"skip_player:{PTS % 80}"] == 1.0
    only = _anch(g, [_q(PTS % 80, 0.30, 0.34)], player_rungs=True)
    assert only.status == "no_quotes" and np.allclose(only.w, 1.0 / g.n)


def test_ess_floor_fallback_applies_to_the_joint():
    g = draws()
    r = A.anchor(g, [_q(PTS % 20, 0.90, 0.92)], decision_ts=DEC, ess_floor=0.99 * g.n, max_age_s=5400, player_rungs=True)
    assert r.status == "fallback_raw" and np.allclose(r.w, 1.0 / g.n) and r.residuals["info:attempt_ess"] < 0.99 * g.n


def test_quotes_after_the_decision_are_never_read():
    g = draws()
    late = Q.Quote(PTS % 20, 0.5, 0.5, "2026-12-18T23:00:01Z", 10, "stub")
    assert _anch(g, [late], player_rungs=True).status == "no_quotes"


# ---- challenger: board-mode prop rows
def _board_row(tk):
    return {"market_ticker": tk, "event_ticker": tk.rsplit("-", 1)[0], "sport": "nba", "yes_bid": 0.20, "yes_ask": 0.24, "p_yes": None, "series_ticker": tk.split("-")[0]}


def _board(g, fn):
    out = []
    C.run([_board_row(PTS % 20), _board_row(PTS % 25)], lambda gk: g, Evidence(ride=None, leaf_map=None), tier_for=lambda r: "T2", now_iso=DEC,
          append=out.append, force=True, anchor_fn=fn, row_source="board")
    return out


def test_board_rows_use_player_rungs_only_when_the_anchor_fn_is_configured_that_way(monkeypatch):
    g = draws()
    qs = [_q(PTS % 20, 0.20, 0.24), _q(PTS % 25, 0.05, 0.09)]
    monkeypatch.delenv(C.PLAYER_RUNGS_SWITCH, raising=False)
    off = _board(g, C.anchor_fn_from(lambda gk, ts: qs))
    on = _board(g, C.anchor_fn_from(lambda gk, ts: qs, player_rungs=True))
    env = None
    monkeypatch.setenv(C.PLAYER_RUNGS_SWITCH, "on")
    env = _board(g, C.anchor_fn_from(lambda gk, ts: qs))
    assert all(r["anchor_status"] == "no_quotes" and r["anchor_on"] == [] and r["anchored_p"] is None for r in off)
    for r in on:
        assert r["schema"] == "board_challenger.v2" and r["row_source"] == "board" and r["orders"] is False and r["kelly_fraction"] == 0
        assert r["anchor_status"] == "ok" and r["anchor_on"] == [PTS % 20]              # tightest band of the ladder; the other rung is held out
        assert set(r) == set(C.FIELDS)                                                   # ledger v2 fields unchanged
    assert 0.20 - 1e-3 <= on[0]["anchored_p"] <= 0.24 + 1e-3 and on[0]["engine_route_basis"] == "anchored"
    assert [r["anchored_p"] for r in env] == [r["anchored_p"] for r in on]
    assert off[0]["engine_p"] == on[0]["engine_p"]
