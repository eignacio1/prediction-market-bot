"""W165.5: the frozen prop-shape route table, the selector, and the challenger's shape columns."""
import glob
import hashlib
import json
import os
import sys

import numpy as np
import pytest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))
from prediction_market_bot.board_draws import challenger as C, legs as L, prop_shapes as PS, quotes as Q  # noqa: E402
from prediction_market_bot.board_draws.contract import GameDraws  # noqa: E402
from prediction_market_bot.decision_trees.router import Evidence  # noqa: E402

TS = "2026-12-18T20:00:00Z"
GAME = "26DEC18NYGPHI"


def _tk(series, code, n, game=GAME):
    return f"{series}-{game}-{code}-{n}"


def _q(ticker, bid, ask):
    return Q.Quote(ticker, bid, ask, TS, None, "test")


def _ladder(series, code, rungs):
    """rungs = [(line, bid, ask)] -> [Quote]"""
    return [_q(_tk(series, code, n), b, a) for n, b, a in rungs]


# ---------------------------------------------------------------------------------------------------------------- the frozen table
def test_every_route_row_has_a_measured_evidence_id_and_a_known_shape():
    assert set(PS.ROUTES) == {("nfl", "TD"), ("nfl", "RECYDS"), ("nfl", "REC"), ("nfl", "RSHYDS"), ("nfl", "PASSYDS"), ("nhl", "goals"), ("nhl", "points"),
                              ("nba", "points"), ("nba", "rebounds"), ("nba", "assists"), ("nba", "threes")}
    for (sport, stat), r in PS.ROUTES.items():
        assert r["shape"] in PS.SHAPES and r["measured"] is True
        assert r["evidence"]["id"] in ("W163.2", "W164.4", "W165.4", "W175.1") and r["evidence"]["games"] > 0 and r["evidence"]["logloss"]
        assert r["routing"] and r["status"] in PS.STATUSES and r["status"] != "unmeasured"
        v = r["vs_mid"]
        assert v["lo"] <= v["delta"] <= v["hi"], (sport, stat)                                            # the stored point sits inside its own interval
        assert (L.PLAYER_SERIES[sport] and stat in L.PLAYER_SERIES[sport].values()), (sport, stat)      # the key is the leg's own stat name
        if r["shape"] == "engine_rung":
            assert r["fallback"] and r["fallback"]["shape"] in PS.SHAPES and r["fallback"]["shape"] != "engine_rung"
        else:
            assert r["fallback"] is None


def test_the_measured_routes_are_the_ones_the_waves_found():
    R = PS.ROUTES
    assert R[("nfl", "RECYDS")]["shape"] == "engine_rung" and R[("nfl", "REC")]["shape"] == "engine_rung"             # 163.2
    assert (R[("nfl", "RSHYDS")]["shape"], R[("nfl", "RSHYDS")]["params"]) == ("hurdle_lognormal", dict(pi0=0.0, sigma=1.1))
    assert R[("nfl", "PASSYDS")]["shape"] == "hurdle_gamma"
    assert R[("nhl", "goals")]["shape"] == R[("nhl", "points")]["shape"] == "poisson"                                  # 164.4
    assert R[("nba", "rebounds")]["shape"] == "engine_rung" and R[("nba", "rebounds")]["fallback"]["params"] == dict(pi0=0.05, alpha=0.05)   # 165.4
    assert (R[("nba", "points")]["shape"], R[("nba", "points")]["params"]) == ("hurdle_lognormal", dict(pi0=0.08, sigma=0.35))
    assert (R[("nba", "assists")]["shape"], R[("nba", "assists")]["params"]) == ("nb", dict(pi0=0.0, alpha=0.05))
    assert R[("nba", "threes")]["shape"] == "poisson"
    assert {R[("nba", s)]["evidence"]["id"] for s in ("points", "rebounds", "assists", "threes")} == {"W165.4"}        # 162.2's stand-ins are superseded


def test_status_rule_routed_means_a_separated_win_or_a_large_matching_generic():
    """The STATUS RULE in prop_shapes: ROUTED = interval off zero vs the best alternative, or the market-matching generic on >= 100 games; else PROVISIONAL."""
    got = {k: r["status"] for k, r in PS.ROUTES.items()}
    assert got == {("nfl", "TD"): "provisional", ("nfl", "RECYDS"): "routed", ("nfl", "REC"): "routed", ("nfl", "RSHYDS"): "provisional", ("nfl", "PASSYDS"): "provisional",
                   ("nhl", "goals"): "routed", ("nhl", "points"): "routed", ("nba", "points"): "provisional", ("nba", "rebounds"): "provisional",
                   ("nba", "assists"): "provisional", ("nba", "threes"): "provisional"}
    for k, r in PS.ROUTES.items():
        if r["status"] == "routed" and r["evidence"]["games"] < 100:
            assert r["shape"] == "engine_rung", k                                      # a thin-sample routed row is one whose engine_rung interval is off zero
    assert PS.route_for("nba", "steals")["status"] == "unmeasured" and PS.route_for("nba", "steals")["vs_mid"] is None


def test_the_table_is_frozen_a_changed_row_changes_the_digest():
    """Pin. Editing any row (shape, params, evidence) changes this digest: update it only together with a NEW evidence id on the row."""
    assert PS.table_digest() == "9ba0c2c49568b477a72d923dcd48db3f71f4d3aac414137be772ffd7acbc7fd6"


ROWS_BEFORE_W175_1 = {
    "nba|assists": "af648f967c51fec5",
    "nba|points": "02793fb92701ea7f",
    "nba|rebounds": "367acfa9a566e031",
    "nba|threes": "6f4116804c58b489",
    "nfl|PASSYDS": "251405581f023c8f",
    "nfl|REC": "a9f0e9872e418a79",
    "nfl|RECYDS": "6d8c1647c6c641e3",
    "nfl|RSHYDS": "4f6115aa8d6c047a",
    "nhl|goals": "590d606692fccd7a",
    "nhl|points": "ce471cf34a0ab316",
}


def digest_before_w175_1():
    """``table_digest`` over the rows that existed before ("nfl", "TD"): what the checked-in reproduction runs recorded."""
    old = {f"{k[0]}|{k[1]}": v for k, v in sorted(PS.ROUTES.items()) if k != ("nfl", "TD")}
    return hashlib.sha256(json.dumps(old, sort_keys=True, default=str).encode()).hexdigest()


def test_every_row_that_existed_before_the_td_row_hashes_the_same():
    """W175.1 added ("nfl", "TD") only. H-PROPS-SHAPE-1 is frozen on the earlier rows."""
    now = {f"{k[0]}|{k[1]}": hashlib.sha256(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()[:16] for k, v in PS.ROUTES.items()}
    assert {k: now[k] for k in ROWS_BEFORE_W175_1} == ROWS_BEFORE_W175_1 and set(now) - set(ROWS_BEFORE_W175_1) == {"nfl|TD"}


def test_td_is_the_engines_own_probability_and_needs_no_quote():
    tk = _tk("KXNFLTD", "PHIABROWN11", 1)
    leg = L.parse_ticker(tk)
    x = np.array([0, 1, 2, 0])
    g = GameDraws(game_id=f"nfl:{GAME}", sport="nfl", model_id="t", as_of=TS, n=4, home=np.zeros(4, int), away=np.zeros(4, int), players={(leg.side, leg.player, "TD"): x})
    r = PS.price_prop_ladder(g, "nfl", "TD", [tk], [_q(tk, 0.90, 0.92)], decision_ts=TS)
    assert (r["shape"], r["status"], r["route_status"], r["prices"][tk]) == ("engine_raw", "ok", "provisional", 0.5)
    none = PS.price_prop_ladder(None, "nfl", "TD", [tk], [], decision_ts=TS)
    assert none["prices"][tk] is None and none["status"] == "engine_unavailable:no_draws"


def test_unmeasured_pair_defaults_to_the_generic_and_says_so():
    r = PS.route_for("nba", "steals")
    assert (r["shape"], r["measured"], r["evidence"]["id"]) == ("poisson", False, "unmeasured") and "next_measurement" in r
    y = PS.route_for("nfl", "RRYDS")                      # yards scale: Poisson is far too narrow, so the borrowed yards generic, still flagged
    assert (y["shape"], y["measured"]) == ("hurdle_lognormal", False)
    assert PS.route_for("mlb", "hits")["next_measurement"]
    assert PS.evidence_label(PS.route_for("nhl", "assists")) == "unmeasured"
    assert PS.evidence_label(PS.route_for("nhl", "goals")) == "W164.4 n=227g"


# ---------------------------------------------------------------------------------------------------------------- the generic families
def test_generic_families_are_proper_and_hit_the_main_rung_level():
    for shape, params in [("hurdle_lognormal", dict(pi0=0.08, sigma=1.1)), ("hurdle_gamma", dict(pi0=0.0, k=7.0)), ("poisson", {}), ("nb", dict(pi0=0.1, alpha=0.0)),
                          ("nb", dict(cv=0.55)), ("normal", dict(cv=0.7))]:
        ml, pm = (50.0, 0.55) if shape in PS.YARDS_SHAPES else (4.0, 0.55)
        assert PS.generic_p(shape, params, ml, pm, ml) == pytest.approx(pm, abs=1e-5), shape
        lines = [ml - 2, ml, ml + 2, ml + 5]
        ps = [PS.generic_p(shape, params, ml, pm, l) for l in lines]
        assert all(0 <= p <= 1 for p in ps) and ps == sorted(ps, reverse=True), (shape, ps)


def _w163():
    sys.path.insert(0, os.path.join(ROOT, "12_EXPLORATORY", "nfl_props_shape"))
    sys.path.insert(0, os.path.join(ROOT, "12_EXPLORATORY"))
    import ppl, shape as SH  # noqa: E402
    return ppl, SH


def test_families_equal_the_exploratory_originals_on_a_grid():
    ppl, SH = _w163()
    for ml, pm in [(40.0, 0.5), (60.0, 0.35), (25.0, 0.62)]:
        for l in (10, 25, 40, 61, 90):
            for pi0, sg in [(0.0, 1.1), (0.08, 1.1), (0.15, 0.7)]:
                assert PS.generic_p("hurdle_lognormal", dict(pi0=pi0, sigma=sg), ml, pm, l) == pytest.approx(SH.p_ln(ml, pm, l, pi0, sg), abs=1e-9)
            assert PS.generic_p("hurdle_gamma", dict(pi0=0.0, k=7.0), ml, pm, l) == pytest.approx(SH.p_gm(ml, pm, l, 0.0, 7.0), abs=1e-9)
            assert PS.generic_p("normal", dict(cv=ppl.CV["RECYDS"]), ml, pm, l) == pytest.approx(ppl.standin_p("RECYDS", ml, pm, l), abs=1e-5)
    for ml, pm in [(3.0, 0.5), (5.0, 0.4), (2.0, 0.7)]:
        for l in (1, 2, 3, 5, 8):
            a = PS.generic_p("nb", dict(pi0=0.1, alpha=0.0), ml, pm, l)
            b = SH.p_nb(ml, pm, l, 0.1, 0.0)
            assert a == pytest.approx(b, abs=1e-5)
            assert PS.generic_p("nb", dict(cv=ppl.CV["rebounds"]), ml, pm, l) == pytest.approx(ppl.standin_p("rebounds", ml, pm, l), abs=1e-5)


# ---------------------------------------------------------------------------------------------------------------- the selector
def test_selector_prices_by_the_stat_route_and_returns_the_evidence():
    qs = _ladder("KXNFLRSHYDS", "NYGJDANIELS12", [(30, 0.80, 0.84), (50, 0.52, 0.56), (70, 0.30, 0.34), (90, 0.13, 0.17)])
    tks = [q.ticker for q in qs]
    r = PS.price_prop_ladder(None, "nfl", "RSHYDS", tks, qs, decision_ts=TS)
    assert (r["shape"], r["route_shape"], r["measured"], r["status"], r["evidence_id"]) == ("hurdle_lognormal", "hurdle_lognormal", True, "ok", "W163.2 n=29g")
    assert r["main"] == tks[1] and r["prices"][tks[1]] == pytest.approx(0.54, abs=1e-6)          # main = mid nearest .5; it prices at its own mid
    ps = [r["prices"][t] for t in tks]
    assert ps == sorted(ps, reverse=True) and all(0 < p < 1 for p in ps)


def test_selector_main_rung_ties_go_to_the_lower_line_and_one_sided_rungs_are_not_main():
    qs = [_q(_tk("KXNHLGOAL", "NYGJDANIELS12", 1), 0.40, 0.60), _q(_tk("KXNHLGOAL", "NYGJDANIELS12", 2), 0.40, 0.60), _q(_tk("KXNHLGOAL", "NYGJDANIELS12", 3), None, 0.10)]
    assert PS.pick_main(qs).ticker.endswith("-1")
    assert PS.pick_main([qs[2]]) is None


def test_selector_unmeasured_stat_is_flagged_and_still_prices():
    qs = _ladder("KXNBASTL", "NYGJDANIELS12", [(1, 0.70, 0.74), (2, 0.30, 0.34), (3, 0.08, 0.12)])
    r = PS.price_prop_ladder(None, "nba", "steals", [q.ticker for q in qs], qs, decision_ts=TS)
    assert r["measured"] is False and r["evidence_id"] == "unmeasured" and r["shape"] == "poisson" and r["status"] == "ok"
    assert all(p is not None for p in r["prices"].values())


def test_selector_refuses_what_is_not_one_player_ladder():
    qs = _ladder("KXNFLRSHYDS", "NYGJDANIELS12", [(30, 0.8, 0.84), (50, 0.5, 0.56)])
    assert PS.price_prop_ladder(None, "nfl", "RSHYDS", [], qs)["status"] == "not_a_player_ladder_rung"
    assert PS.price_prop_ladder(None, "nfl", "RSHYDS", [f"KXNFLGAME-{GAME}-NYG"], qs)["status"] == "not_a_player_ladder_rung"
    mix = qs + _ladder("KXNFLRSHYDS", "PHIJHURTS1", [(30, 0.8, 0.84)])
    assert PS.price_prop_ladder(None, "nfl", "RSHYDS", [mix[0].ticker, mix[2].ticker], mix)["status"] == "rungs_not_one_ladder"
    onesided = [_q(_tk("KXNFLRSHYDS", "NYGJDANIELS12", 30), None, 0.5)]
    r = PS.price_prop_ladder(None, "nfl", "RSHYDS", [onesided[0].ticker], onesided)
    assert r["status"] == "no_two_sided_main_rung" and r["prices"][onesided[0].ticker] is None and r["shape"] is None


def _draws(n=4000, seed=7, stat="RECYDS", code="JDANIELS", side="away"):
    rng = np.random.default_rng(seed)
    x = np.floor(rng.gamma(2.5, 14.0, n))
    return GameDraws(game_id=f"nfl:{GAME}", sport="nfl", model_id="t", seed=seed, n=n, as_of=TS, home=rng.poisson(24, n), away=rng.poisson(21, n),
                     players={(side, code, stat): x}, periods=None, inputs_stamp={})


def test_engine_rung_row_prices_the_engine_shape_at_the_market_level():
    g = _draws()
    qs = _ladder("KXNFLRECYDS", "NYGJDANIELS12", [(20, 0.78, 0.82), (40, 0.46, 0.50), (60, 0.22, 0.26), (80, 0.08, 0.12)])
    tks = [q.ticker for q in qs]
    r = PS.price_prop_ladder(g, "nfl", "RECYDS", tks, qs, decision_ts=TS)
    assert r["shape"] == "engine_rung" and r["status"] == "ok" and r["main"] == tks[1]
    x = g.players[("away", "JDANIELS", "RECYDS")]
    # 163.2's definition: mass above / below the main rung rescaled to (mid, 1 - mid), the inside distribution kept
    pm, ind = 0.48, x >= 40
    p0 = float(ind.mean())
    w1 = np.where(ind, pm / p0, (1 - pm) / (1 - p0)) / len(x)
    for t in tks:
        assert r["prices"][t] == pytest.approx(float((w1 * (x >= L.parse_ticker(t).line)).sum()), abs=1e-6)


def test_engine_rung_without_the_player_falls_back_to_the_named_generic_and_says_so():
    qs = _ladder("KXNFLRECYDS", "NYGJDANIELS12", [(20, 0.78, 0.82), (40, 0.46, 0.50), (60, 0.22, 0.26)])
    tks = [q.ticker for q in qs]
    none = PS.price_prop_ladder(None, "nfl", "RECYDS", tks, qs, decision_ts=TS)
    assert none["route_shape"] == "engine_rung" and none["shape"] == "hurdle_lognormal" and none["status"].startswith("fallback:hurdle_lognormal:no_draws")
    other = _draws(code="JHURTS", side="home")                       # draws exist but do not carry this player
    miss = PS.price_prop_ladder(other, "nfl", "RECYDS", tks, qs, decision_ts=TS)
    assert miss["shape"] == "hurdle_lognormal" and miss["status"].startswith("fallback:hurdle_lognormal:anchor_")
    assert all(v is not None for v in miss["prices"].values())


def test_engine_rung_from_a_base_weight_vector_is_the_exact_min_kl_tilt_from_those_weights():
    """W166.1: the NBA column W165.4 scored tilts FROM the game-lines anchor's weights. ``base_w`` None must equal the anchor(player_rungs=True) form."""
    g = _draws()
    qs = _ladder("KXNFLRECYDS", "NYGJDANIELS12", [(20, 0.78, 0.82), (40, 0.46, 0.50), (60, 0.22, 0.26), (80, 0.08, 0.12)])
    tks = [q.ticker for q in qs]
    x = g.players[("away", "JDANIELS", "RECYDS")]
    uni = PS.price_prop_ladder(g, "nfl", "RECYDS", tks, qs, decision_ts=TS)
    n = len(x)
    same = PS.price_prop_ladder(g, "nfl", "RECYDS", tks, qs, decision_ts=TS, base_w=np.full(n, 1.0 / n))
    for t in tks:
        assert same["prices"][t] == pytest.approx(uni["prices"][t], abs=1e-6)             # two-bucket == anchor(player_rungs=True) from a uniform base
    rng = np.random.default_rng(3)
    w = np.exp(0.8 * (x - x.mean()) / x.std() + 0.2 * rng.standard_normal(n)); w /= w.sum()
    r = PS.price_prop_ladder(g, "nfl", "RECYDS", tks, qs, decision_ts=TS, base_w=w)
    ind = x >= 40
    p0 = float((w * ind).sum()); pm = 0.48
    w1 = np.where(ind, w * pm / p0, w * (1 - pm) / (1 - p0))
    assert r["shape"] == "engine_rung" and r["status"] == "ok"
    for t in tks:
        assert r["prices"][t] == pytest.approx(float((w1 * (x >= L.parse_ticker(t).line)).sum()), abs=1e-9)
    assert float(sum(w1 * ind)) == pytest.approx(pm, abs=1e-9)                              # the main rung lands on its mid exactly
    assert not np.allclose([r["prices"][t] for t in tks], [uni["prices"][t] for t in tks], atol=1e-3)   # and the base matters (it is not a no-op)


def test_engine_rung_base_weights_with_no_mass_on_a_side_fall_back_and_say_so():
    g = _draws()
    qs = _ladder("KXNFLRECYDS", "NYGJDANIELS12", [(20, 0.78, 0.82), (40, 0.46, 0.50), (60, 0.22, 0.26)])
    x = g.players[("away", "JDANIELS", "RECYDS")]
    w = (x < 40).astype(float); w /= w.sum()                                                 # all mass below the main rung: untiltable
    r = PS.price_prop_ladder(g, "nfl", "RECYDS", [q.ticker for q in qs], qs, decision_ts=TS, base_w=w)
    assert r["shape"] == "hurdle_lognormal" and r["status"] == "fallback:hurdle_lognormal:main_rung_untiltable"


# ---------------------------------------------------------------------------------------------------------------- reproduction of 163.2 (needs its cached records)
def _records_dir():
    for p in (os.environ.get("PM_W163_2_RECORDS"), os.path.join(ROOT, "12_EXPLORATORY", "nfl_props_shape", "out"),
              os.path.join(ROOT, "..", "Prediction Markets", "12_EXPLORATORY", "nfl_props_shape", "out"),
              "/Users/earlignacio/Documents/Claude/Projects/Prediction Markets/12_EXPLORATORY/nfl_props_shape/out"):
        if p and glob.glob(os.path.join(p, "nfl_*of*.jsonl")):
            return p
    return None


@pytest.fixture(scope="module")
def repro():
    d = _records_dir()
    if d is None:
        pytest.skip("163.2's cached ladders (nfl_*of*.jsonl) are not on this machine; set PM_W163_2_RECORDS")
    for n in ("ppl", "base_run", "score", "shape", "engine", "nba_inputs", "collect", "reproduce_163_2", "reproduce_165_4_nba"):   # 165.4's folder reuses these names
        sys.modules.pop(n, None)
    for q in [q for q in sys.path if q.endswith("nba_props_shape")]:
        sys.path.remove(q)
    try:
        sys.path.insert(0, os.path.join(ROOT, "12_EXPLORATORY", "prop_shapes"))
        import reproduce_163_2 as R
    except Exception as e:  # noqa: BLE001  (163.2's modules need pandas / the NFL stats cache)
        pytest.skip(f"163.2 harness not importable here: {type(e).__name__}: {e}")
    wk, recs = R.SC.weeks(), R.load_records(d)
    return R, wk, recs


def test_reproduces_163_2_rshyds_hurdle_column(repro):
    R, wk, recs = repro
    rows = R.compare_rshyds(recs, wk)
    s = R.summarize(rows)
    ref = json.load(open(os.path.join(ROOT, "12_EXPLORATORY", "nfl_props_shape", "result_w163_2.json")))["tables"]["RSHYDS"]["base"]
    assert s["rows"] == ref["rows"] == 633 and s["games"] == ref["games"] and s["priced"] == s["rows"]
    assert s["max_abs_diff"] < 1e-9 and s["shapes"] == {"hurdle_lognormal": 633}
    assert s["logloss_selector"] == pytest.approx(ref["logloss_better"], abs=1e-9)


def test_reproduces_163_2_recyds_engine_rung_column_on_three_games(repro):
    pytest.importorskip("pandas")
    R, wk, recs = repro
    rows, cnt = R.compare_recyds(recs, wk, R.heldout_games(recs, wk)[:3])
    s = R.summarize(rows)
    assert s["priced"] == s["rows"] > 50 and s["shapes"] == {"engine_rung": s["rows"]} and cnt.get("ok") == s["rows"]
    assert s["max_abs_diff"] < 1e-6                                       # 164.2's bar (its replay: 1e-8)


def test_full_reproduction_result_is_checked_in_and_matches_the_163_2_json():
    p = os.path.join(ROOT, "12_EXPLORATORY", "prop_shapes", "result_w165_5_reproduce.json")
    d = json.load(open(p))
    assert d["table_digest"] == digest_before_w175_1()
    assert d["RSHYDS_hurdle"]["max_abs_diff"] < 1e-9 and d["RSHYDS_hurdle"]["rows"] == d["RSHYDS_hurdle"]["json_163_2"]["rows"] == 633
    e = d["RECYDS_engine_rung"]
    assert e["max_abs_diff"] < 1e-6 and e["n_over_1e_5"] == 0
    assert e["rows"] == e["json_163_2"]["rows"] == 1178 and e["games"] == e["json_163_2"]["games"]
    assert e["logloss_selector"] == pytest.approx(e["json_163_2"]["logloss_engine_rung"], abs=1e-6)


# ---------------------------------------------------------------------------------------------------------------- the challenger columns
def _row(tk, bid=0.4, ask=0.5):
    return {"market_ticker": tk, "event_ticker": tk.rsplit("-", 2)[0] + "-" + GAME, "sport": "nfl", "series_ticker": tk.split("-")[0], "family": tk.split("-")[0],
            "market_type": "x", "band": "T3", "yes_bid": bid, "yes_ask": ask, "p_yes": None}


def _run(rows, qs=None, on=True, **kw):
    out = []
    fn = PS.prop_shape_fn_from(lambda gk, ts: qs or [], on=on)
    res = C.run(rows, lambda gk: None, Evidence(), tier_for=lambda r: "T3", now_iso=TS, append=out.append, force=True, row_source="board", prop_shape_fn=fn, **kw)
    return res


def test_prop_shape_columns_are_declared_and_default_to_none():
    for k in C.PROP_SHAPE_KEYS:
        assert k in C.FIELDS and k in C.V2_ONLY
    qs = _ladder("KXNFLRSHYDS", "NYGJDANIELS12", [(30, 0.8, 0.84), (50, 0.5, 0.56), (70, 0.30, 0.34)])
    rows = [_row(q.ticker) for q in qs] + [_row(f"KXNFLGAME-{GAME}-NYG")]
    off = _run(rows, qs, on=False)
    assert all(r[k] is None for r in off for k in C.PROP_SHAPE_KEYS) and all(set(r) == set(C.FIELDS) for r in off)
    plain = C.run(rows, lambda gk: None, Evidence(), tier_for=lambda r: "T3", now_iso=TS, append=lambda r: None, force=True, row_source="board")   # no hook at all
    assert all(r[k] is None for r in plain for k in C.PROP_SHAPE_KEYS)


def test_switch_defaults_off_and_reads_the_env(monkeypatch):
    monkeypatch.delenv(PS.SWITCH, raising=False)
    assert PS.enabled() is False
    monkeypatch.setenv(PS.SWITCH, "on")
    assert PS.enabled() is True
    qs = _ladder("KXNFLRSHYDS", "NYGJDANIELS12", [(30, 0.8, 0.84), (50, 0.5, 0.56)])
    assert _run([_row(qs[0].ticker)], qs, on=None)[0]["prop_shape"] == "hurdle_lognormal"
    monkeypatch.setenv(PS.SWITCH, "off")
    assert _run([_row(qs[0].ticker)], qs, on=None)[0]["prop_shape"] is None


def test_on_rows_carry_the_shape_the_evidence_and_the_route_price():
    qs = _ladder("KXNFLRSHYDS", "NYGJDANIELS12", [(30, 0.8, 0.84), (50, 0.5, 0.56), (70, 0.30, 0.34)])
    qs += _ladder("KXNHLGOAL", "NYGJDANIELS12", [(1, 0.2, 0.24), (2, 0.04, 0.06)])
    qs += _ladder("KXNFLPASSTDS", "NYGJDANIELS12", [(1, 0.8, 0.84), (2, 0.5, 0.56), (3, 0.2, 0.25)])
    rows = [_row(q.ticker) for q in qs] + [_row(f"KXNFLGAME-{GAME}-NYG")]
    out = {r["ticker"]: r for r in _run(rows, qs)}
    a = out[qs[0].ticker]
    assert (a["prop_shape"], a["prop_shape_evidence"], a["prop_shape_route"], a["prop_shape_status"]) == ("hurdle_lognormal", "W163.2 n=29g", "provisional", "ok")
    assert a["prop_shape_p"] is not None and a["engine_route_basis"] == "prop_shape" and a["orders"] is False and a["kelly_fraction"] == 0
    assert a["engine_p"] is None                                          # the raw engine price is untouched: no draws were given
    n = out[qs[3].ticker]                                                  # an NHL ticker on an NFL game key still parses as nhl: priced by W164.4
    assert (n["prop_shape"], n["prop_shape_evidence"], n["prop_shape_route"]) == ("poisson", "W164.4 n=227g", "routed")
    u = out[qs[5].ticker]
    assert (u["prop_shape_route"], u["prop_shape_evidence"]) == ("unmeasured", "unmeasured")
    g = out[f"KXNFLGAME-{GAME}-NYG"]
    assert all(g[k] is None for k in C.PROP_SHAPE_KEYS)                    # a game line is not a prop: columns stay None


def test_a_shape_that_raises_is_a_status_not_a_lost_row():
    def boom(draws, leg, now_iso):
        raise RuntimeError("x")
    out = []
    rows = [_row(_tk("KXNFLRSHYDS", "NYGJDANIELS12", 50))]
    r = C.run(rows, lambda gk: None, Evidence(), tier_for=lambda r: "T3", now_iso=TS, append=out.append, force=True, row_source="board", prop_shape_fn=boom)
    assert r[0]["prop_shape_status"] == "error:RuntimeError" and r[0]["prop_shape_p"] is None and len(out) == 1


def test_v1_and_older_v2_rows_still_normalize():
    old = {"schema": C.SCHEMA_V1, "ticker": "x"}
    n = C.normalize_row(old)
    assert all(n[k] is None for k in C.PROP_SHAPE_KEYS)


def test_hypothesis_doctrine_has_one_routing_line_per_routed_pair_that_agrees_with_the_table():
    text = open(os.path.join(ROOT, "02_ARCHITECTURE_DESIGN", "HYPOTHESIS_DOCTRINE.md")).read()
    rows = [l for l in text.splitlines() if l.startswith("| ROUTE-PROP-")]
    assert len(rows) == len(PS.ROUTES)
    for (sport, stat), r in PS.ROUTES.items():
        mine = [l for l in rows if l.startswith(f"| ROUTE-PROP-{sport.upper()}-{stat.upper()} |")]
        assert len(mine) == 1, (sport, stat)
        assert f"**Routed to {r['shape']}" in mine[0] and f"({r['evidence']['id']}," in mine[0]
    import re as _re   # the routing rows were dated 2026-12-19; later edits move the header forward, never back (W169.1 broke the pin)
    m = _re.search(r"Last reviewed:\*\* (\d{4}-\d{2}-\d{2})", text.split("\n", 3)[2])
    assert m and m.group(1) >= "2026-12-19"


# ---------------------------------------------------------------------------------------------------------------- stretch: combo routes
def test_combo_table_is_frozen_and_names_real_versions():
    assert PS.combo_table_digest() == "29176a9d83fd7e27c718f234c8114c79f65100264a0b3b83f777a8c977c32db8"
    from prediction_market_bot.nba_engine import joint as NJ
    from prediction_market_bot.nfl_engine import player_layer as NPL
    for (sport, fam), r in PS.COMBO_ROUTES.items():
        assert r["evidence"]["id"] == "W161.4" and r["evidence"]["lift_err_base"]
        if r["version"] != "base":
            assert r["version"] in (NJ.VERSIONS if sport == "nba" else NPL.PASS_FACTOR_VERSIONS), (sport, fam)


def test_combo_effective_version_is_base_until_the_version_is_wired():
    assert PS.combo_route_for("nba", "same_player_rebounds_assists")["effective"] == "w161_4_nba_a"
    q = PS.combo_route_for("nfl", "qb_x_receiver")
    assert (q["version"], q["wired"], q["effective"]) == ("w161_4_nfl_a", False, "base")      # published, not wired (W161.4 section 2)
    u = PS.combo_route_for("nhl", "skater_assists_x_saves")
    assert (u["version"], u["measured"], u["effective"], u["evidence"]["id"]) == ("base", False, "base", "unmeasured")
    assert PS.combo_route_for("nba", "same_player_points_threes")["version"] == "base"        # nba_a leaves points x threes untouched


def test_doctrine_has_one_combo_line_per_combo_route_plus_the_cross_game_line():
    text = open(os.path.join(ROOT, "02_ARCHITECTURE_DESIGN", "HYPOTHESIS_DOCTRINE.md")).read()
    rows = [l for l in text.splitlines() if l.startswith("| ROUTE-COMBO-")]
    assert len(rows) == len(PS.COMBO_ROUTES) + 1
    for (sport, fam), r in PS.COMBO_ROUTES.items():
        mine = [l for l in rows if l.startswith(f"| ROUTE-COMBO-{sport.upper()}-{fam.upper()} |")]
        assert len(mine) == 1 and f"**Routed to {r['version']}**" in mine[0]
        assert ("Effective today: base (version not wired)" in mine[0]) == (not r["wired"])
