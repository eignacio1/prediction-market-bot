"""W160.3: MLB park factors, per-batter K / TB / HR / RBI from the same draws, and the frozen-spec GameDraws. Known answers only.

No network, no store, no forward row: every input is planted so the right answer is known in closed form."""
import dataclasses
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.mlb_engine import board_draws_v1 as B
from prediction_market_bot.mlb_engine import pa_model as M
from prediction_market_bot.mlb_engine.sim import simulate
from prediction_market_bot.nba_engine import sgp_price as SP

LG = np.array([.22, .085, .14, .043, .004, .03, .478])
BF = np.array([22., 22.])


def _P(rates):
    return np.tile(np.asarray(rates, float), (2, 2, 9, 1))


def _only(cls):
    r = np.zeros(7)
    r[cls] = 1.0
    return _P(r)


# ------------------------------------------------------------------ sim: earlier outputs unchanged
def test_earlier_sim_outputs_are_unchanged_by_the_new_trackers():
    """Golden sums taken from the pre-W160.3 sim.py (seed 5, n 2000, league rates): the new arrays add no random draw."""
    d = simulate(_P(LG), BF, 2000, 5)
    assert (int(d["home_runs"].sum()), int(d["away_runs"].sum()), int(d["hits"].sum()), int(d["innings"].sum()),
            int(d["tie_break"].sum())) == (7445, 7462, 32933, 18340, 0)


# ------------------------------------------------------------------ sim: known answers for the new trackers
def _mix(cls, share):
    """A lineup whose PAs are `cls` with probability `share` and strikeouts otherwise (so every half-inning ends)."""
    r = np.zeros(7)
    r[0], r[cls] = 1 - share, share
    return _P(r)


def test_home_runs_with_nobody_on_give_one_rbi_four_bases_one_hr_each():
    d = simulate(_mix(M.CLASSES.index("HR"), 0.3), BF, 500, 1)
    assert (d["hrs"] == d["hits"]).all() and (d["tb"] == 4 * d["hrs"]).all()
    reg = d["innings"] <= 9                      # only home runs and strikeouts: bases empty, a HR drives in himself ...
    assert (d["rbi"][reg] == d["hrs"][reg]).all() and reg.any()
    assert (d["rbi"] >= d["hrs"]).all() and (d["rbi"][~reg] > d["hrs"][~reg]).any()   # ... except the extras runner on 2nd
    assert d["hrs"].sum() > 0 and (d["ks"] + d["hrs"] == d["pa_slot"]).all()


def test_all_strikeouts_count_every_plate_appearance_and_the_starter_gets_them():
    d = simulate(_only(0), BF, 400, 2)
    assert (d["ks"] == d["pa_slot"]).all() and (d["tb"] == 0).all() and (d["rbi"] == 0).all()
    assert (d["ks"].sum(2)[:, 0] == 3 * d["innings"]).all()                                  # away bats three outs a half-inning
    # starter faces everyone until his limit (BF_MIN 9 .. BF_MAX 32): he is never charged more than the side's PAs
    assert (d["starter_ks"] == d["starter_bf"]).all() and (d["starter_bf"] <= d["pa_slot"].sum(2)).all()
    assert (d["starter_bf"] >= 9).all()


def test_single_double_triple_total_bases_are_one_two_three_per_hit():
    for name, w in (("1B", 1), ("2B", 2), ("3B", 3)):
        d = simulate(_mix(M.CLASSES.index(name), 0.25), BF, 300, 3)
        assert (d["tb"] == w * d["hits"]).all() and (d["hrs"] == 0).all() and d["hits"].sum() > 0


def test_every_run_the_model_scores_is_an_rbi_except_the_coin_flip_run():
    d = simulate(_P(LG), BF, 6000, 9)
    runs = np.stack([d["away_runs"], d["home_runs"]], 1)
    diff = runs - d["rbi"].sum(2)
    assert set(np.unique(diff)) <= {0, 1}
    assert np.array_equal(diff.sum(1) > 0, d["tie_break"])


def test_tb_dominates_hits_and_f5_never_exceeds_final():
    d = simulate(_P(LG), BF, 3000, 4)
    assert (d["tb"] >= d["hits"]).all() and (d["tb"] <= 4 * d["hits"]).all()
    assert (d["runs_f5"] <= np.stack([d["away_runs"], d["home_runs"]], 1)).all()
    # after five innings a lineup has batted ~5 * 4.3 PA: the F5 total is below the full-game total on average
    assert d["runs_f5"].sum(1).mean() < (d["away_runs"] + d["home_runs"]).mean()


# ------------------------------------------------------------------ park factors
def _park_pa(hr_home=0.06, hr_road=0.03, days=60, per_game=300, seed=4, parks=("COL", "SEA")):
    """Two teams: COL's home park boosts home runs (hr_home vs hr_road everywhere else); SEA is neutral (hr_road both)."""
    rng = np.random.default_rng(seed)
    rows, ab = [], 0
    for day in range(days):
        date = pd.Timestamp("2025-05-01") + pd.Timedelta(days=day)
        for gi, (h, a) in enumerate((("COL", "SEA"), ("SEA", "COL"))):
            hr = hr_home if h == "COL" else hr_road
            probs = np.array([.20, .08, .14, .04, .004, hr, 0.0])
            probs[6] = 1 - probs[:6].sum()
            for c in rng.choice(7, size=per_game, p=probs):
                ab += 1
                rows.append({"game_pk": 1000 * day + gi, "game_date": date, "at_bat_number": ab, "pitcher": 1, "batter": 2,
                             "p_throws": "R", "stand": "R", "home_team": h, "away_team": a, "inning": 1, "inning_topbot": "Top",
                             "events": ["strikeout", "walk", "single", "double", "triple", "home_run", "field_out"][c]})
    return pd.DataFrame(rows)


def test_park_factor_recovers_a_planted_home_run_park_and_is_one_for_a_neutral_one():
    pa = _park_pa()
    ph = M.ParkHistory(pa)
    late = pd.Timestamp("2025-07-15")
    pf = ph.factors(["COL", "SEA"], [late, late], LG)
    hr = M.CLASSES.index("HR")
    # truth: COL hosts 2x the road HR rate; SEA's home games are road-rate and its road games at COL are 2x -> SEA < 1
    assert pf[0, hr] > 1.5 and pf[0, hr] < 2.2
    assert pf[1, hr] < 1.0
    assert (pf[:, M.CLASSES.index("K")] > 0.8).all() and (pf[:, M.CLASSES.index("K")] < 1.2).all()


def test_park_factor_is_one_with_no_history_and_shrinks_toward_one_with_little():
    ph = M.ParkHistory(_park_pa(days=2))
    first = pd.Timestamp("2025-05-01")
    assert np.allclose(ph.factors(["COL"], [first], LG), 1.0)                       # nothing strictly earlier
    assert np.allclose(ph.factors(["XXX"], [pd.Timestamp("2025-09-01")], LG), 1.0)  # unknown park
    big = M.ParkHistory(_park_pa(days=60)).factors(["COL"], [pd.Timestamp("2025-07-15")], LG)
    small = ph.factors(["COL"], [pd.Timestamp("2025-05-03")], LG)
    hr = M.CLASSES.index("HR")
    assert 1.0 < small[0, hr] < big[0, hr]


def test_park_factor_is_point_in_time():
    pa = _park_pa()
    d0 = pd.Timestamp("2025-06-01")
    base = M.ParkHistory(pa).factors(["COL"], [d0], LG)
    pa2 = pa.copy()
    pa2.loc[pa2.game_date >= d0, "events"] = "home_run"                              # rewrite the game date and every later day
    assert np.allclose(base, M.ParkHistory(pa2).factors(["COL"], [d0], LG))


def test_apply_park_identity_normalises_and_moves_the_simulation():
    P = np.tile(LG, (3, 2, 2, 9, 1))
    assert np.allclose(M.apply_park(P, np.ones((3, 7))), P)
    pf = np.ones((3, 7))
    pf[:, M.CLASSES.index("HR")] = 2.0
    Q = M.apply_park(P, pf)
    assert np.allclose(Q.sum(-1), 1.0)
    assert (Q[..., 5] > P[..., 5]).all() and (Q[..., 6] < P[..., 6]).all()
    a = simulate(P[0], BF, 6000, 1)
    b = simulate(Q[0], BF, 6000, 1)
    assert b["hrs"].sum() > 1.7 * a["hrs"].sum()
    assert (b["home_runs"] + b["away_runs"]).mean() > (a["home_runs"] + a["away_runs"]).mean() + 0.5


# ------------------------------------------------------------------ GameDraws in the frozen spec
def _inputs(P=None, park=False):
    P = _P(LG) if P is None else P
    ids = np.arange(1, 19).reshape(2, 9) + 100
    d = {"game_pk": np.array([777]), "game_date": np.array([np.datetime64("2026-07-04")]), "P": P[None], "bf_mean": BF[None],
         "batter_id": ids[None], "starter_id": np.array([[900, 800]]), "home_team": np.array(["COL"]), "away_team": np.array(["SEA"])}
    if park:
        d["park_factor"] = np.full((1, 7), 1.0)
    return d


AS_OF = datetime(2026, 7, 4, 15, 0, tzinfo=timezone.utc)
FEATS = datetime(2026, 7, 4, 6, 0, tzinfo=timezone.utc)


def _draws(**kw):
    return B.emit_game_draws(_inputs(), 0, n=3000, seed=11, as_of=AS_OF, features_as_of=FEATS, **kw)


def test_emitter_returns_the_one_contract_type_and_defines_no_parallel_one():
    """W161.1: the stand-in is gone; the emitter's draws are ``board_draws.contract.GameDraws`` built by ``adapters.from_mlb``."""
    assert isinstance(_draws(), GameDraws) and B.GameDraws is GameDraws
    names = {f.name for f in dataclasses.fields(GameDraws)}
    assert {"home", "away", "periods", "players", "n", "seed", "model_id", "sport", "game_id", "as_of", "inputs_stamp"} <= names


def test_emitted_draws_carry_scores_periods_and_every_player_stat_on_one_draw_index():
    g = _draws()
    assert g.n == 3000 and g.sport == "mlb" and g.model_id == B.MODEL_ID and g.game_id == "777" and g.as_of == "2026-07-04T15:00:00Z"
    assert len(g.home) == len(g.away) == 3000 and (g.home != g.away).all()
    fh, fa = g.periods["F5"]
    assert (fh <= g.home).all() and (fa <= g.away).all()
    batters = [k for k in g.players if k[2] in B.PLAYER_STATS]
    assert len(batters) == 18 * len(B.PLAYER_STATS)
    assert all(len(v) == 3000 for v in g.players.values())
    assert ("home", "900", "strikeouts") in g.players and ("away", "800", "strikeouts") in g.players
    # home starter's strikeouts are the AWAY lineup's strikeouts against him: never more than that lineup's total K
    away_k = sum(g.players[("away", str(101 + j), "batter_strikeouts")] for j in range(9))
    assert (g.players[("home", "900", "strikeouts")] <= away_k).all()
    # the same draw index: each side's batters' RBI add up to that side's runs (less the coin-flip run, only in a tie)
    home_rbi = sum(g.players[("home", str(110 + j), "rbis")] for j in range(9))
    assert (g.home - home_rbi).min() >= 0 and (g.home - home_rbi).max() <= 1


def test_inputs_stamp_names_every_input_and_is_point_in_time():
    g = _draws(history_through="2026-07-03")
    for k in ("pa_history", "league_rates", "lineup", "park", "sim", "periods"):
        assert k in g.inputs_stamp
    assert all(isinstance(v, str) and " @ " in v for v in g.inputs_stamp.values())      # the contract's "source @ timestamp"
    assert "@ 2026-07-04T06:00:00Z (through game date 2026-07-03)" in g.inputs_stamp["pa_history"]
    assert g.inputs_stamp["lineup"].startswith("as_played @") and g.inputs_stamp["park"].startswith("none @")
    with pytest.raises(ValueError):
        B.emit_game_draws(_inputs(), 0, n=10, seed=1, as_of=FEATS, features_as_of=AS_OF)
    g2 = B.emit_game_draws(_inputs(park=True), 0, n=50, seed=1, as_of=AS_OF, features_as_of=FEATS)
    assert "home_team=COL" in g2.inputs_stamp["park"] and "factor=[" in g2.inputs_stamp["park"]


def test_same_seed_same_draws_and_a_park_factor_moves_a_player_stat():
    a, b = _draws(), _draws()
    assert np.array_equal(a.home, b.home) and np.array_equal(a.players[("home", "110", "total_bases")], b.players[("home", "110", "total_bases")])
    pf = np.ones((1, 7))
    pf[0, M.CLASSES.index("HR")] = 1.8
    hi = B.emit_game_draws({**_inputs(M.apply_park(_P(LG)[None], pf)[0]), "park_factor": pf}, 0, n=6000, seed=11, as_of=AS_OF,
                           features_as_of=FEATS)
    lo = B.emit_game_draws(_inputs(), 0, n=6000, seed=11, as_of=AS_OF, features_as_of=FEATS)
    assert hi.players[("home", "110", "home_runs")].mean() > 1.5 * lo.players[("home", "110", "home_runs")].mean()
    assert (hi.home + hi.away).mean() > (lo.home + lo.away).mean()


def test_draws_price_a_cross_family_combo_and_a_win_with_a_home_run_lifts():
    """Known direction: a team that wins and its slot-3 batter hitting a home run co-occur more than independence says."""
    g = B.emit_game_draws(_inputs(), 0, n=40000, seed=3, as_of=AS_OF, features_as_of=FEATS)
    r = SP.price_combo(g, [SP.LegSpec("ml", side="home"), SP.LegSpec("player", line=1, side="home", player="112", stat="home_runs")])
    assert r["lift"] > 1.02 and r["p_joint"] > r["p_naive"]
    r2 = SP.price_combo(g, [SP.LegSpec("total", line=9), SP.LegSpec("player", line=2, side="away", player="103", stat="total_bases")])
    assert r2["lift"] > 1.0 and 0 < r2["p_joint"] < 1


# ------------------------------------------------------------------ 160.3-A: bullpen fatigue
from prediction_market_bot.mlb_engine import bullpen as BP  # noqa: E402


def _rel(rows):
    return pd.DataFrame(rows, columns=["team", "game_date", "pitcher", "pitches"]).assign(game_date=lambda d: pd.to_datetime(d.game_date))


def test_load_counts_the_three_days_before_and_never_the_game_day():
    rel = _rel([("A", "2026-05-01", 1, 30), ("A", "2026-05-01", 2, 20), ("A", "2026-05-02", 1, 25), ("A", "2026-05-03", 1, 15),
                ("A", "2026-05-04", 1, 99), ("A", "2026-04-29", 3, 50)])
    p, b = BP.load_before(rel, ["A", "A", "B"], ["2026-05-04", "2026-05-01", "2026-05-04"])
    assert p.tolist() == [90.0, 50.0, 0.0]      # 05-04: days 05-01..05-03 (the 99 on 05-04 and the 04-29 arm are outside); 05-01: 04-29 is D-2
    assert b.tolist() == [1.0, 0.0, 0.0]        # reliever 1 pitched on 05-02 AND 05-03 before 05-04; nobody pitched back to back before 05-01


def test_load_is_point_in_time():
    rel = _rel([("A", "2026-05-01", 1, 30)])
    base = BP.load_before(rel, ["A"], ["2026-05-03"])
    rel2 = pd.concat([rel, _rel([("A", "2026-05-03", 1, 80), ("A", "2026-05-09", 2, 80)])])
    assert BP.load_before(rel2, ["A"], ["2026-05-03"])[0].tolist() == base[0].tolist()


def test_fit_tired_recovers_a_planted_shift_and_is_zero_without_contrast():
    rng = np.random.default_rng(2)
    n = 60000
    load = np.r_[np.full(n, 10.0), np.full(n, 200.0)]
    k_rested, k_tired = 0.22, 0.30
    cls = np.r_[(rng.random(n) > k_rested).astype(int) * 6, (rng.random(n) > k_tired).astype(int) * 6]    # 0 = K, 6 = OUT
    f = BP.fit_tired(pd.DataFrame({"cls": cls, "load": load}))
    assert abs(f["delta"].sum()) < 1e-12 and f["delta"][0] > 0.04 and f["delta"][0] < 0.09     # planted +0.08, shrunk by K_FATIGUE
    flat = BP.fit_tired(pd.DataFrame({"cls": cls, "load": np.full(2 * n, 50.0)}))
    assert not flat["delta"].any()
    small = BP.fit_tired(pd.DataFrame({"cls": cls[:200:2].tolist() + cls[-200::2].tolist(), "load": [10.0] * 100 + [200.0] * 100}))
    assert abs(small["delta"][0]) < 0.4 * abs(f["delta"][0]) + 0.01                             # shrinks hard on thin data


def test_unavailability_is_a_clipped_ramp():
    assert BP.unavailability(np.array([0, 50, 100, 150, 400.0]), 50.0, 150.0).tolist() == [0.0, 0.0, 0.5, 1.0, 1.0]
    assert not BP.unavailability(np.array([10.0, 99.0]), 80.0, 80.0).any()


def test_tired_rates_are_a_distribution_and_move_by_delta():
    d = np.zeros(7)
    d[0], d[6] = 0.05, -0.05
    t = BP.tired_rates(LG, d)
    assert abs(t.sum() - 1) < 1e-12 and t[0] > LG[0] and t[6] < LG[6]


def test_sim_with_no_fatigue_is_identical_and_full_fatigue_swaps_the_relief_rates():
    base = simulate(_P(LG), BF, 3000, 21)
    again = simulate(_P(LG), BF, 3000, 21, pen_u=None, P_tired=None)
    assert np.array_equal(base["home_runs"], again["home_runs"])
    P_tired = _mix(M.CLASSES.index("HR"), 0.35)                                     # relief arms who give up many home runs
    runs = lambda d: (d["home_runs"] + d["away_runs"]).mean()
    none = simulate(_P(LG), BF, 4000, 22, pen_u=np.zeros(2), P_tired=P_tired)
    full = simulate(_P(LG), BF, 4000, 22, pen_u=np.ones(2), P_tired=P_tired)
    same = simulate(_P(LG), BF, 4000, 22, pen_u=np.ones(2), P_tired=_P(LG))
    assert abs(runs(none) - runs(base)) < 0.5 and abs(runs(same) - runs(base)) < 0.5   # zero fatigue / identical arms = unfatigued game
    assert runs(full) > runs(none) + 2.0                                            # every relief PA from the HR-prone arm: more runs


# ------------------------------------------------------------------ 160.3-A: platoon known answers
def _platoon_pa(days=160, seed=8, hr_vs_L=0.12, hr_vs_R=0.02):
    """Batter 11 (away, slot 1) hits HR at hr_vs_L against LHP 300 and hr_vs_R against RHP 200; all else league-ish."""
    rng = np.random.default_rng(seed)
    pa, games, lus, ab, pk = [], [], [], 0, 1000
    for day in range(days):
        date = pd.Timestamp("2025-04-01") + pd.Timedelta(days=day)
        hs = 300 if day % 2 == 0 else 200
        pk += 1
        games.append({"game_pk": pk, "game_date": date, "home_team": "H", "away_team": "A", "home_runs": 0, "away_runs": 0,
                      "n_pitches": 0, "home_starter": hs, "away_starter": 100})
        for side, base, pit in (("away", 10, hs), ("home", 20, 100)):
            for slot in range(1, 10):
                b = base + slot
                lus.append({"game_pk": pk, "team_side": side, "slot": slot, "batter": b})
                for _ in range(4):
                    hr = (hr_vs_L if hs == 300 else hr_vs_R) if b == 11 else 0.03
                    p = np.array([.2, .08, .14, .04, .004, hr, 0.0])
                    p[6] = 1 - p[:6].sum()
                    ev = ["strikeout", "walk", "single", "double", "triple", "home_run", "field_out"][rng.choice(7, p=p)]
                    ab += 1
                    pa.append({"game_pk": pk, "game_date": date, "at_bat_number": ab, "pitcher": pit, "batter": b,
                               "p_throws": "L" if pit == 300 else "R", "stand": "R", "home_team": "H", "away_team": "A", "inning": 1,
                               "inning_topbot": "Top" if side == "away" else "Bot", "events": ev})
    return pd.DataFrame(pa), pd.DataFrame(games), pd.DataFrame(lus)


def test_platoon_split_is_recovered_by_pitcher_hand_and_shrinks_with_little_history():
    pa, games, lus = _platoon_pa()
    lg = M.fit_league(M.prep(pa))
    hist = M.PAHistory(pa, games)
    last = games.iloc[[-1]]
    vs_l, vs_r = last.copy(), last.copy()
    vs_l["home_starter"], vs_r["home_starter"] = 300, 200
    hr = M.CLASSES.index("HR")
    pl = M.game_inputs(vs_l, lus, hist, lg)["P"][0, 0, 0, 0, hr]       # away side, vs starter, slot 1 = batter 11
    pr = M.game_inputs(vs_r, lus, hist, lg)["P"][0, 0, 0, 0, hr]
    assert pl > 2.0 * pr and pl > 0.06 and pr < 0.05                  # planted 0.12 vs 0.02, shrunk but clearly separated
    # thin history: the same batter after 6 days is pulled hard toward league and the gap narrows
    early = games[games.game_date <= games.game_date.min() + pd.Timedelta(days=6)]
    h2 = M.PAHistory(pa[pa.game_pk.isin(early.game_pk)], early)
    e = last.copy()
    e["game_date"] = early.game_date.max() + pd.Timedelta(days=1)
    el, er = e.copy(), e.copy()
    el["home_starter"], er["home_starter"] = 300, 200
    gap_early = M.game_inputs(el, lus, h2, lg)["P"][0, 0, 0, 0, hr] - M.game_inputs(er, lus, h2, lg)["P"][0, 0, 0, 0, hr]
    assert 0 <= gap_early < 0.5 * (pl - pr)


# ------------------------------------------------------------------ W161.1: one contract, one pricer, exact settlement
EV = "26JUL041505SEACOL"


def _board_draws(**kw):
    return B.emit_game_draws(_inputs(), 0, n=kw.pop("n", 4000), seed=11, as_of=AS_OF, features_as_of=FEATS, game_id=f"mlb:{EV}", **kw)


def test_mlb_home_ml_plus_away_ml_is_one_to_1e12_extras_settle_every_game():
    """MLB cannot tie: extra innings are played and a coin-flip run ends a game still level after 15 (sim.py), so a draw has a winner."""
    from prediction_market_bot.board_draws import price as PR
    from prediction_market_bot.board_draws.legs import Leg
    g = _board_draws(n=20000)
    p = lambda leg: PR.price_leg(g, leg)["p"]                                          # noqa: E731
    assert abs(p(Leg("H", kind="ml", side="home")) + p(Leg("A", kind="ml", side="away")) - 1.0) < 1e-12
    assert p(Leg("T", kind="tie")) == 0.0 and not (g.home == g.away).any()


def test_board_pricer_over_the_emitted_draws_equals_the_mlb_joint_board_to_1e12():
    """price.py on ``GameDraws`` (via adapters.from_mlb) reads the same arrays as ``joint_board.price_draws`` on the sim dict."""
    from prediction_market_bot.board_draws import price as PR
    from prediction_market_bot.board_draws.legs import Leg
    from prediction_market_bot.mlb_engine import joint_board as JB
    inp = _inputs()
    g = _board_draws(n=4000)
    ref = JB.price_draws(simulate(inp["P"][0], inp["bf_mean"][0], 4000, 11))
    p = lambda leg: PR.price_leg(g, leg)["p"]                                          # noqa: E731
    assert abs(p(Leg("m", kind="ml", side="home")) - ref["p_home_ml"]) < 1e-12
    for k in JB.TOTAL_RUNGS:
        assert abs(p(Leg("t", kind="total", line=k)) - ref[f"ge_total_{k}"]) < 1e-12
    for k in JB.SPREAD_RUNGS:
        assert abs(p(Leg("s", kind="spread", side="home", line=k)) - ref[f"home_by_ge_{k}"]) < 1e-12
        assert abs(p(Leg("s", kind="spread", side="away", line=k)) - ref[f"away_by_ge_{k}"]) < 1e-12
    for k in JB.TEAM_RUNGS:
        assert abs(p(Leg("c", kind="team_total", side="home", line=k)) - ref[f"home_runs_ge_{k}"]) < 1e-12
    for slot in range(1, 10):
        for k in JB.HIT_RUNGS:
            leg = Leg("h", kind="player", side="home", player=str(110 + slot - 1), stat="hits", line=k)
            assert abs(p(leg) - ref[f"home_slot{slot}_hits_ge_{k}"]) < 1e-12


def test_mlb_ladders_are_monotone_and_f5_is_priced_f3_is_not():
    from prediction_market_bot.board_draws import price as PR
    from prediction_market_bot.board_draws.legs import Leg
    g = _board_draws(n=4000)
    p = lambda leg: PR.price_leg(g, leg)["p"]                                          # noqa: E731
    for mk in (lambda k: Leg("t", kind="total", line=k), lambda k: Leg("s", kind="spread", side="home", line=k),
               lambda k: Leg("c", kind="team_total", side="away", line=k),
               lambda k: Leg("h", kind="player", side="away", player="103", stat="total_bases", line=k)):
        ps = [p(mk(k)) for k in range(1, 16)]
        assert all(a >= b - 1e-15 for a, b in zip(ps, ps[1:]))
    assert p(Leg("f5", kind="total", line=3, period="F5")) is not None
    assert PR.price_leg(g, Leg("f3", kind="total", line=3, period="F3"))["reason"] == "period_not_in_draws"
