"""W160.1: the shared board (contract, ticker->Leg, one pricer) pinned to the three pricers it will replace, to 1e-9."""
import numpy as np
import pytest

from prediction_market_bot.board_draws import adapters as AD
from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.board_draws import price as P
from prediction_market_bot.board_draws.contract import GameDraws, from_base
from prediction_market_bot.mlb_engine import joint_board as JB
from prediction_market_bot.mlb_engine import sim as MS
from prediction_market_bot.nba_engine import combo_price as NC
from prediction_market_bot.nba_engine import sgp_price as SP

EV = "26NOV24BOSWAS"      # real shape: KXNBASPREAD-26NOV24BOSWAS-BOS19 was checked against the live market 2026-11-25


def _nba_draws(seed=7, n=20000):
    r = np.random.default_rng(seed)
    z = r.standard_normal(n)
    home = np.rint(110 + 11 * z + 9 * r.standard_normal(n))
    away = np.rint(106 + 11 * z + 9 * r.standard_normal(n))
    tat = np.clip(np.rint(0.26 * away + 6 * r.standard_normal(n)), 0, None)      # tied to the team score on purpose
    reb = np.clip(np.rint(8 + 3 * r.standard_normal(n)), 0, None)
    return GameDraws(home, away, {("away", "JTATUM", "points"): tat, ("away", "JTATUM", "rebounds"): reb, ("home", "KWALKER", "assists"): np.clip(np.rint(5 + 2 * r.standard_normal(n)), 0, None)},
                     {"1H": (np.rint(home / 2), np.rint(away / 2))}, seed, "t", "nba", EV, "2026-11-24T20:00:00Z", {"x": "y @ t"})


# ---------------- contract ----------------
def test_contract_is_the_base_type_not_a_parallel_one():
    g = _nba_draws(n=50)
    assert isinstance(g, SP.GameDraws) and g.n == 50
    assert isinstance(from_base(SP.GameDraws(g.home, g.away, {}), sport="nba"), SP.GameDraws)
    SP.price_combo(g, [SP.LegSpec("ml", side="home"), SP.LegSpec("total", 200)])      # existing consumers accept it unchanged
    assert GameDraws(g.home, g.away, {}).sport == ""                                   # a bare 3-arg construction still works


def test_n_is_a_field_that_must_match_the_arrays():
    h = np.arange(10)
    assert GameDraws(h, h, {}, n=10).n == 10 and GameDraws(h, h, {}).n == 10
    with pytest.raises(ValueError):
        GameDraws(h, h, {}, n=11)


def test_contract_rejects_misaligned_draws():
    h = np.arange(10)
    with pytest.raises(ValueError):
        GameDraws(h, np.arange(9), {})
    with pytest.raises(ValueError):
        GameDraws(h, h, {("home", "X", "points"): np.arange(9)})
    with pytest.raises(ValueError):
        GameDraws(h, h, {("neither", "X", "points"): h})
    with pytest.raises(ValueError):
        GameDraws(h, h, {}, {"1H": (np.arange(9), h)})
    with pytest.raises(ValueError):
        GameDraws(h, h, {}, sport="cricket")


# ---------------- legs ----------------
@pytest.mark.parametrize("t,kind,side,line,extra", [
    (f"KXNBAGAME-{EV}-WAS", "ml", "home", 1.0, {}),
    (f"KXNBASPREAD-{EV}-BOS19", "spread", "away", 19.0, {}),
    (f"KXNBATOTAL-{EV}-219", "total", None, 219.0, {}),
    (f"KXNBATEAMTOTAL-{EV}-WAS110", "team_total", "home", 110.0, {}),
    (f"KXNBAPTS-{EV}-BOSJTATUM0-30", "player", "away", 30.0, {"stat": "points", "player": "JTATUM"}),
    (f"KXNBA3PT-{EV}-BOSJTATUM0-3", "player", "away", 3.0, {"stat": "threes"}),
    (f"KXNBA1HSPREAD-{EV}-BOS5", "spread", "away", 5.0, {"period": "1H"}),
    ("KXNHLGAME-25OCT09TBVGK-TB", "ml", "away", 1.0, {}),
    ("KXNHLSPREAD-26DEC01CGYDET-CGY2", "spread", "away", 2.0, {}),
    ("KXNHLTOTAL-26DEC01CGYDET-6", "total", None, 6.0, {}),
    ("KXMLBGAME-26AUG051940PITMIL-MIL", "ml", "home", 1.0, {}),
    ("KXMLBSPREAD-26AUG201835NYYBAL-BAL3", "spread", "home", 3.0, {}),
    ("KXMLBTOTAL-26AUG201835NYYBAL-10", "total", None, 10.0, {}),
    ("KXMLBTEAMTOTAL-26AUG201835NYYBAL-BAL4", "team_total", "home", 4.0, {}),
    ("KXMLBF5-26AUG201835NYYBAL-TIE", "tie", None, 0.0, {"period": "F5"}),
    ("KXMLBF5-26AUG201835NYYBAL-BAL", "ml", "home", 1.0, {"period": "F5"}),
    ("KXNFLGAME-26NOV29NOCIN-CIN", "ml", "home", 1.0, {}),
    ("KXNFLSPREAD-26NOV29NOCIN-CIN11", "spread", "home", 11.0, {}),
    ("KXNFLTOTAL-26NOV29LVCLE-39", "total", None, 39.0, {}),
    ("KXNFLWINMARGIN-26NOV29NOCIN-CIN1TO6", "winmargin", "home", 1.0, {}),
    ("KXNFLPASSYDS-26NOV29NOCIN-CINJBURROW9-250", "player", "home", 250.0, {"stat": "PASSYDS", "player": "JBURROW", "jersey": "9"}),
])
def test_registered_family_tickers_parse(t, kind, side, line, extra):
    l = L.parse_ticker(t)
    assert (l.kind, l.side, l.line, l.reason) == (kind, side, line, None), l
    for k, v in extra.items():
        assert getattr(l, k) == v
    assert l.game_key.startswith(l.sport + ":")


def test_tie_tails_and_period_winners():
    for t, per in (("KXNFLWINMARGIN-26DEC17SFLAC-TIE", None), ("KXNBA1H-26DEC17ATLDEN-TIE", "1H"), ("KXNHL1P-26DEC17CARUTA-TIE", "1P")):
        l = L.parse_ticker(t)
        assert (l.kind, l.period, l.reason) == ("tie", per, None)
    assert L.parse_ticker("KXNHL1P-26DEC17CARUTA-UTA").kind == "ml"
    assert L.parse_ticker("KXNBAWINMARGIN-26DEC16DALBKN-DAL21PLUS").hi is None
    assert L.parse_ticker("KXNBAWINMARGIN-26DEC16DALBKN-DAL6TO10").hi == 10.0


def test_every_survey_sample_parses_or_says_why():
    """The committed survey (open markets 2026-12-16): no per-game sample may fail for a GRAMMAR reason (unparseable / unknown team)."""
    import json
    from pathlib import Path
    doc = json.load(open(Path(__file__).parent.parent / "12_EXPLORATORY/board_draws/SERIES_SURVEY_20261216.json"))
    n = 0
    for s in doc["series"]:
        for m in s["samples"]:
            l = L.parse_ticker(m["ticker"])
            if l.game_key:
                n += 1
                assert l.kind or l.reason in {"prot_variant_undefined", "precise_market_not_modelled", "double_double_not_modelled", "triple_double_not_modelled",
                                              "first_scorer_not_modelled", "special_market_not_modelled", "unknown_series", "btts_tail_unverified"}, (m["ticker"], l.reason)
    assert n > 200


def test_mlb_event_time_and_hit_ticker():
    l = L.parse_ticker("KXMLBHIT-26AUG201835BOSNYY-BOSWABREU52-2")
    assert (l.kind, l.stat, l.player, l.jersey, l.line, l.side, l.team) == ("player", "hits", "WABREU", "52", 2.0, "away", "BOS")
    assert l.game_key == "mlb:26AUG201835BOSNYY"


def test_five_letter_events_split_by_team_codes():
    for t, away, home in (("KXNFLTD-26DEC20MIAGB-MIAJTOLBERT1-1", "MIA", "GB"), ("KXNFLTD-26DEC20MIAGB-GBJLOVE10-1", "MIA", "GB"),
                          ("KXNFLSPREAD-26DEC21NEKC-NE8", "NE", "KC"), ("KXNFLGAME-26DEC27SFLAC-SF", "SF", "LAC"),
                          ("KXNHLGAME-26DEC22LAMIN-MIN", "LA", "MIN"), ("KXNFLGAME-26DEC21DENLV-LV", "DEN", "LV"), ("KXNFLGAME-26DEC21TBATL-TB", "TB", "ATL")):
        l = L.parse_ticker(t)
        assert (l.away, l.home, l.reason) == (away, home, None), (t, l)


def test_five_letter_event_needs_the_team_code():
    assert L.parse_ticker("KXNHLGAME-25OCT09TBVGK-VGK").side == "home"
    assert L.parse_ticker("KXNHLGAME-25OCT09TBVGK-TB").side == "away"
    assert L.parse_ticker("KXNHLTOTAL-25OCT09TBVGK-6").kind == "total"            # symmetric: no split needed to price


@pytest.mark.parametrize("t,reason", [
    ("KXNBAPTSPROT-" + EV + "-BOSJTATUM0-3", "prot_variant_undefined"),
    ("KXNBA2D-" + EV + "-BOSJTATUM0-1", "double_double_not_modelled"),
    ("KXNBAMVP-26", "not_a_game_market"),
    ("KXNBAMVP-26-JTATUM", "not_a_game_event"),
    ("KXNBAROTM-26-JTATUM-1", "not_a_game_event"),
    ("KXNFLDRAFTPICK-26-1-TEN", "not_a_game_event"),
    ("KXMLBWINS-PHI-26-90", "not_a_game_event"),
    ("KXUSPRES-28-X-1", "not_a_sport_leg"),
])
def test_unpriceable_legs_say_why(t, reason):
    l = L.parse_ticker(t)
    assert l.kind is None and l.reason == reason


def test_player_series_pin_to_nfl_player_layer():
    from prediction_market_bot.nfl_engine import player_layer as PL
    assert {"KXNFL" + k: v for k, v in L.PLAYER_SERIES["nfl"].items()} == PL.SERIES


def test_combo_forms():
    legs = [{"event_ticker": "KXNBAGAME-" + EV, "market_ticker": f"KXNBAGAME-{EV}-WAS", "side": "yes"},
            {"event_ticker": "KXNBATOTAL-" + EV, "market_ticker": f"KXNBATOTAL-{EV}-215", "side": "no"}]
    c = L.parse_combo({"ticker": "KXMVENBASINGLEGAME-S2026-X", "mve_collection_ticker": "KXMVENBASINGLEGAME-26OCT07PHXCHI", "mve_selected_legs": legs})
    assert c.same_game and not c.cross_game and c.collection == "KXMVENBASINGLEGAME" and list(c.games) == ["nba:" + EV] and not c.legs[1].yes
    mg = legs + [{"market_ticker": "KXNBAGAME-26NOV25MIAATL-MIA", "side": "yes"}, {"market_ticker": "KXPRESPARTY-28-D", "side": "yes"}]
    c2 = L.parse_combo({"ticker": "KXMVECROSSCATEGORY-S1", "mve_selected_legs": mg})
    assert c2.cross_game and not c2.same_game and len(c2.games) == 2 and c2.n_unparsed == 1


# ---------------- golden prices ----------------
def _spec_leg(spec_kind, *a, **kw):
    return SP.LegSpec(spec_kind, *a, **kw)


def test_golden_equals_sgp_price_and_nba_combo_price():
    g = _nba_draws()
    cases = [
        ([f"KXNBAGAME-{EV}-WAS", f"KXNBATOTAL-{EV}-215"], [_spec_leg("ml", side="home"), _spec_leg("total", line=215)]),
        ([f"KXNBASPREAD-{EV}-BOS3", f"KXNBATEAMTOTAL-{EV}-WAS110", f"KXNBAPTS-{EV}-BOSJTATUM0-25"],
         [_spec_leg("spread", 3, "away"), _spec_leg("team_total", 110, "home"), _spec_leg("player", 25, "away", "JTATUM", "points")]),
        ([f"KXNBAPTS-{EV}-BOSJTATUM0-20", f"KXNBAREB-{EV}-BOSJTATUM0-9"],
         [_spec_leg("player", 20, "away", "JTATUM", "points"), _spec_leg("player", 9, "away", "JTATUM", "rebounds")]),
    ]
    for tickers, specs in cases:
        legs = [L.parse_ticker(t) for t in tickers]
        mine = P.price_joint(g, legs)
        gold = SP.price_combo(g, specs)
        assert abs(mine["p_all"] - gold["p_joint"]) < 1e-9
        assert abs(mine["p_naive"] - gold["p_naive"]) < 1e-9 and abs(mine["lift"] - gold["lift"]) < 1e-9
        kal = NC.price_kalshi_combo(g, [(t, "yes") for t in tickers])
        assert abs(mine["p_all"] - kal["p_all"]) < 1e-9 and mine["flags"] == kal["flags"]
    # a NO leg is the negation, exactly as in nba combo_price
    t = [f"KXNBAGAME-{EV}-WAS", f"KXNBATOTAL-{EV}-215"]
    mine = P.price_joint(g, [L.parse_ticker(t[0]), L.parse_ticker(t[1], "no")])
    kal = NC.price_kalshi_combo(g, [(t[0], "yes"), (t[1], "no")])
    assert abs(mine["p_all"] - kal["p_all"]) < 1e-9


def test_period_derived_stat_and_unpriced_reasons():
    g = _nba_draws()
    a = P.price_leg(g, L.parse_ticker(f"KXNBA1HSPREAD-{EV}-BOS2"))
    assert a["p"] == pytest.approx(float(np.mean((np.asarray(g.periods["1H"][1]) - np.asarray(g.periods["1H"][0])) >= 2)), abs=1e-12)
    assert P.price_leg(g, L.parse_ticker(f"KXNBA2QTOTAL-{EV}-50"))["reason"] == "period_not_in_draws"
    assert P.price_leg(g, L.parse_ticker(f"KXNBAPTS-{EV}-WASZNOBODY1-9"))["reason"] == "player_not_in_draws"
    assert P.price_leg(g, L.parse_ticker(f"KXNBAGAME-26NOV25MIAATL-MIA"))["reason"] == "other_game"
    pra = P.price_leg(g, L.parse_ticker(f"KXNBAPR-{EV}-BOSJTATUM0-30"))                # points + rebounds, same draw index
    want = float(np.mean((np.asarray(g.players[("away", "JTATUM", "points")]) + np.asarray(g.players[("away", "JTATUM", "rebounds")])) >= 30))
    assert pra["p"] == pytest.approx(want, abs=1e-12)
    j = P.price_joint(g, [L.parse_ticker(f"KXNBAGAME-{EV}-WAS"), L.parse_ticker(f"KXNBAPTS-{EV}-WASZNOBODY1-9")])
    assert j["p_all"] is None and j["p_priced_subset"] is not None and j["legs_unpriced"][0]["reason"] == "player_not_in_draws"


def _mlb_draws(seed=11, n=6000):
    r = np.random.default_rng(seed)
    P_ = r.dirichlet([2, 8, 15, 4, 1, 3, 60], size=(2, 2, 9))                          # K BB S D T HR OUT
    return MS.simulate(P_, np.array([22.0, 22.0]), n, seed)


def test_golden_equals_mlb_joint_leg():
    d = _mlb_draws()
    g = AD.from_mlb(d, game_id="26AUG201835NYYBAL", seed=11)
    assert g.sport == "mlb" and g.n == 6000 and not np.any(g.home == g.away)
    ev = "26AUG201835NYYBAL"
    cases = [
        ([f"KXMLBGAME-{ev}-BAL", f"KXMLBTOTAL-{ev}-8"], [("ml", "home"), ("total", None, 8)]),
        ([f"KXMLBSPREAD-{ev}-NYY2", f"KXMLBTEAMTOTAL-{ev}-BAL4"], [("spread", "away", 2), ("team", "home", 4)]),
        ([f"KXMLBGAME-{ev}-NYY", f"KXMLBHIT-{ev}-NYYSJUDGE99-2"], [("ml", "away"), ("hits", "away:1", 2)]),
    ]
    codes = {"away": ["SJUDGE"] + [f"X{i}" for i in range(8)], "home": [f"Y{i}" for i in range(9)]}
    g = AD.from_mlb(d, lineup_codes=codes, game_id=ev)
    for tickers, old in cases:
        legs = [L.parse_ticker(t) for t in tickers]
        assert abs(P.price_joint(g, legs)["p_all"] - JB.joint_leg(d, *old)) < 1e-9
    # no lineup posted -> slotN keys, still identical
    gs = AD.from_mlb(d, game_id=ev)
    l = L.parse_ticker(f"KXMLBHIT-{ev}-BALQSLOT3-1")
    assert P.price_leg(gs, l)["reason"] == "player_not_in_draws"


def test_cross_game_combo_multiplies_independent_games():
    g1, g2 = _nba_draws(1), _nba_draws(2)
    g2 = GameDraws(g2.home, g2.away, g2.players, g2.periods, 2, "t", "nba", "26NOV25MIAATL")
    c = L.parse_combo({"ticker": "KXMVESPORTSMULTIGAMEEXTENDED-S1", "mve_selected_legs": [
        {"market_ticker": f"KXNBAGAME-{EV}-WAS", "side": "yes"}, {"market_ticker": "KXNBAGAME-26NOV25MIAATL-MIA", "side": "yes"}]})
    r = P.price_combo({"nba:" + EV: g1, "nba:26NOV25MIAATL": g2}, c)
    p1 = P.price_leg(g1, c.legs[0])["p"]
    p2 = P.price_leg(g2, c.legs[1])["p"]
    assert r["p_all"] == pytest.approx(p1 * p2, abs=1e-12) and "games_independent" in r["flags"]
    r2 = P.price_combo({"nba:" + EV: g1}, c)
    assert r2["p_all"] is None and r2["legs_unpriced"][0]["reason"] == "no_draws_for_game"


def test_from_nba_on_a_real_joint_draw():
    """The adapter on ``joint.simulate_team`` output (not hand-made arrays): keys, shared draw index, and equality with combo_price."""
    from prediction_market_bot.nba_engine import joint as J
    rng = np.random.default_rng(5)
    h = np.rint(112 + 10 * rng.standard_normal(4000))
    a = np.rint(108 + 10 * rng.standard_normal(4000))
    names = ("Jayson Tatum", "Jaylen Brown")
    ros = J.JointRoster(names, [34.0, 32.0], {s: [8.0, 6.0] for s in J.STATS}, 108.0)
    d = J.simulate_team(a, np.abs(h - a), ros, np.random.default_rng(6), opp_pts=h, opp_mean_pts=112.0)
    g = AD.from_nba(h, a, {"away": (names, d)}, seed=5, game_id=EV, as_of="2026-11-24T20:00:00Z")
    assert g.sport == "nba" and g.n == 4000
    assert ("away", "JTATUM", "points") in g.players and ("away", "JBROWN", "rebounds") in g.players
    assert np.array_equal(g.players[("away", "JTATUM", "points")], d.stat["points"][:, 0])
    tk = [f"KXNBAGAME-{EV}-BOS", f"KXNBAPTS-{EV}-BOSJTATUM0-8"]
    mine = P.price_joint(g, [L.parse_ticker(t) for t in tk])
    assert abs(mine["p_all"] - NC.price_kalshi_combo(g, [(t, "yes") for t in tk])["p_all"]) < 1e-9
