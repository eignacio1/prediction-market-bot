"""W160.2-A tests: NBA board draws on engine_v4_pam means, the 160.1 contract, point-in-time, same-player covariance (W110.4)."""
import time
import tracemalloc
from datetime import datetime, timedelta, timezone

import numpy as np
import pytest

from prediction_market_bot.board_draws import legs as L, price as PR
from prediction_market_bot.board_draws.contract import GameDraws
from prediction_market_bot.nba_engine import board_draws_nba as B
from prediction_market_bot.nba_engine import engine_v2 as V, engine_v3 as V3, engine_v4 as V4, engine_v4_pam as VP, joint as J, props as P

TIP = datetime(2026, 2, 20, 0, 0, tzinfo=timezone.utc)
AS_OF = TIP - timedelta(hours=1)
PARAMS = V.V2Params(hca=2.0, tbias=0.0, sd_margin=13.0, sd_total=19.0, shift_margin={"d_mix": 5.0, "d_perim": 3.0},
                    shift_total={"s_pace": 40.0, "s_int": 2.0})
CEN = V3.Centers({f: 0.0 for f in V4.NAMES})
ART = dict(centers={f: 0.0 for f in VP.NAMES}, shift_margin={"d_pam_creator": 4.0, "d_pam_wing": -2.0, "d_pam_big": 1.0},
           shift_total={"s_pam_creator": 3.0, "s_pam_wing": 1.0, "s_pam_big": -1.0})
ROW = dict(mu_poss=99.0, ppp_h=116.0, ppp_a=113.0, d_mix=0.01, s_mix=0.0, d_perim=0.02, s_perim=0.01, d_int=0.0, s_int=0.03, s_pace=0.002)
XPAM = dict(d_pam_creator=0.05, d_pam_wing=-0.02, d_pam_big=0.01, s_pam_creator=0.5, s_pam_wing=0.6, s_pam_big=0.4)
H_NAMES = ("Jayson Tatum", "Jaylen Brown", "Derrick White", "Al Horford", "Payton Pritchard", "Sam Hauser", "Luke Kornet", "Xavier Tillman")
A_NAMES = ("Karl Towns", "Jalen Brunson", "Mikal Bridges", "OG Anunoby", "Josh Hart", "Mitchell Robinson", "Miles McBride", "Cam Payne")


def _roster(scale=1.0):
    pts = (24.0, 18.0, 15.0, 13.0, 11.0, 9.0, 7.0, 5.0)
    mpg = (34.0, 32.0, 30.0, 28.0, 25.0, 22.0, 18.0, 14.0)
    mu = {"points": [p * scale for p in pts], "rebounds": [5.0, 7.0, 4.0, 6.0, 3.0, 4.0, 3.0, 2.0],
          "assists": [6.0, 3.0, 2.0, 4.0, 1.5, 1.0, 1.0, 0.5], "threes": [3.0, 1.5, 1.0, 1.2, 1.5, 0.8, 0.6, 0.4]}
    return J.JointRoster(tuple(f"p{i}" for i in range(8)), list(mpg), mu, 999.0)   # 999: the builder must override it


def _stamps(through=None):
    t = through or AS_OF - timedelta(hours=3)
    return {"team_ratings": ("NBA_EVENTS team_box", t), "rotation": ("NBA_EVENTS player_box", t), "pam": ("pam_pit/nba", t)}


def _inp(game="nba:26FEB19NYKBOS", row=ROW, x=XPAM, why="", **kw):
    d = dict(game_id=game, tip_utc=TIP, as_of=AS_OF, means=B.MeansInput(row, x, why), home_roster=_roster(), away_roster=_roster(0.95),
             home_names=H_NAMES, away_names=A_NAMES, stamps=_stamps())
    d.update(kw)
    return B.GameInputs(**d)


def _model(n=40000, pam=ART, **kw):
    return B.MeansModel(PARAMS, CEN, pam, n_draws=n, **kw)


def _leg(tk):
    return L.parse_ticker(tk)


def test_means_are_v4_pam_and_fall_back_to_v4_for_that_game_only_naming_the_missing_input():
    mod = _model(n=200)
    m, t, src, why = B.team_means(mod, B.MeansInput(ROW, XPAM))
    assert src == "v4_pam" and why == ""
    assert (m, t) == VP.means(PARAMS, CEN, ROW, ART, XPAM)
    m0, t0 = VP.means(PARAMS, CEN, ROW)
    assert (m, t) != (m0, t0)                                                   # PAM actually moves the means
    m2, t2, src2, why2 = B.team_means(mod, B.MeansInput(ROW, {}, "rotation_unavailable:NYK"))
    assert (m2, t2, src2, why2) == (m0, t0, "v4", "rotation_unavailable:NYK")
    g = B.build_game_draws(_inp(x={}, why="classified_below_min:BOS"), mod)
    assert g.inputs_stamp["means"] == "v4 (fallback, pam_missing: classified_below_min:BOS)"
    assert B.build_game_draws(_inp(), mod).inputs_stamp["means"] == "v4_pam"
    assert B.team_means(B.MeansModel(PARAMS, CEN, None), B.MeansInput(ROW, XPAM))[2:] == ("v4", "no_pam_artifact")


def test_missing_v4_inputs_raise_no_guess():
    with pytest.raises(B.MissingInput):
        B.build_game_draws(_inp(row=None), _model(n=100))
    bad = dict(ROW, d_mix=float("nan"))
    with pytest.raises(B.MissingInput, match="d_mix"):
        B.build_game_draws(_inp(row=bad), _model(n=100))


def test_output_is_the_160_1_contract_not_a_parallel_type():
    g = B.build_game_draws(_inp(), _model(n=500))
    assert type(g) is GameDraws and g.sport == "nba" and g.model_id == B.MODEL_ID and g.game_id == "nba:26FEB19NYKBOS"
    assert g.as_of == AS_OF.isoformat() and g.n == 500 and isinstance(g.seed, int)
    assert all(isinstance(v, str) and " @ " in v or k in ("means", "engine_params", "mean_margin_total") for k, v in g.inputs_stamp.items())
    assert ("home", "JTATUM", "points") in g.players and ("away", "KTOWNS", "threes") in g.players
    assert all(len(v) == 500 for v in g.players.values())


def test_game_lines_from_draws_match_the_closed_form_at_the_v4_pam_means():
    g = B.build_game_draws(_inp(game="nba:26FEB19NYKBOS"), _model())
    m, t = float(g.inputs_stamp["mean_margin_total"].split(" / ")[0]), float(g.inputs_stamp["mean_margin_total"].split(" / ")[1])
    assert (m, t) == pytest.approx(VP.means(PARAMS, CEN, ROW, ART, XPAM), abs=1e-3)
    cases = {"KXNBAGAME-26FEB19NYKBOS-BOS": V.raw_prob(PARAMS, "ml", m, t, 1),
             "KXNBASPREAD-26FEB19NYKBOS-BOS4": V.raw_prob(PARAMS, "spread", m, t, 4),
             "KXNBASPREAD-26FEB19NYKBOS-NYK2": V.raw_prob(PARAMS, "spread", -m, t, 2),
             f"KXNBATOTAL-26FEB19NYKBOS-{round(t)}": V.raw_prob(PARAMS, "total", m, t, round(t)),
             "KXNBATEAMTOTAL-26FEB19NYKBOS-BOS115": V.raw_prob(PARAMS, "team_total", m, t, 115),
             "KXNBATEAMTOTAL-26FEB19NYKBOS-NYK108": V.raw_prob(PARAMS, "team_total", -m, t, 108)}
    for tk, closed in cases.items():
        assert abs(PR.price_leg(g, _leg(tk))["p"] - closed) < 0.012, tk


def test_ties_are_broken_and_ml_sides_sum_to_one_known_answer_symmetric():
    p0 = V.V2Params(hca=0.0, tbias=0.0, sd_margin=13.0, sd_total=19.0)
    row = dict(ROW, ppp_h=114 / 0.99, ppp_a=114 / 0.99, d_mix=0, d_perim=0, s_pace=0, s_int=0, s_mix=0, s_perim=0)
    g = B.build_game_draws(_inp(row=row, x={}, why="t"), B.MeansModel(p0, CEN, None, n_draws=40000))
    assert (g.home != g.away).all()
    ph, pa = (PR.price_leg(g, _leg(f"KXNBAGAME-26FEB19NYKBOS-{c}"))["p"] for c in ("BOS", "NYK"))
    assert abs(ph + pa - 1.0) < 1e-9 and abs(ph - 0.5) < 0.012
    assert abs(PR.price_leg(g, _leg("KXNBATEAMTOTAL-26FEB19NYKBOS-BOS115"))["p"] - 0.5) < 0.02    # >= 115 rounds to the mean's median


def test_player_layer_is_the_w113_3_joint_on_the_same_team_draws():
    inp, mod = _inp(), _model(n=20000)
    g = B.build_game_draws(inp, mod)
    m, t = VP.means(PARAMS, CEN, ROW, ART, XPAM)
    ros_h = J.JointRoster(inp.home_roster.players, inp.home_roster.mpg, inp.home_roster.mu, (t + m) / 2)
    ros_a = J.JointRoster(inp.away_roster.players, inp.away_roster.mpg, inp.away_roster.mu, (t - m) / 2)
    rng = np.random.default_rng(g.seed + 1)
    dh = J.simulate_team(g.home, np.abs(g.home - g.away), ros_h, rng, J.JointParams(), opp_pts=g.away, opp_mean_pts=ros_a.team_mean_pts)
    for s in J.STATS:
        assert np.array_equal(g.players[("home", "JTATUM", s)], dh.stat[s][:, 0])
    assert mod.joint == J.JointParams()
    pts_home = sum(g.players[("home", c, "points")].astype(np.int64) for c in ("JTATUM", "JBROWN", "DWHITE", "AHORFORD", "PPRITCHARD", "SHAUSER", "LKORNET", "XTILLMAN"))
    assert (pts_home <= g.home).all()                                           # the player layer never exceeds the engine's team points


def test_same_player_covariance_matches_the_w110_4_corrected_structure():
    """W110.4: the independent props layer missed the same-player covariance (realised PTSx3PM +0.086 above the engine's); W113.3's shared
    latents close it (-0.004). Here: the board's points x threes correlation is far above the old layer's, and threes are part of points."""
    g = B.build_game_draws(_inp(), _model(n=40000))
    c = lambda a, b: float(np.corrcoef(g.players[("home", "JTATUM", a)], g.players[("home", "JTATUM", b)])[0, 1])
    ros = _roster()
    old, _ = P.player_draws(g.home, P.TeamRoster(ros.players, ros.mu, 114.0), "points", np.random.default_rng(0))
    old3, _ = P.player_draws(g.home, P.TeamRoster(ros.players, ros.mu, 114.0), "threes", np.random.default_rng(1))
    c_old = float(np.corrcoef(old[:, 0], old3[:, 0])[0, 1])
    assert c("points", "threes") > 0.45 and c("points", "threes") > c_old + 0.3
    assert c("points", "rebounds") > 0.0 and c("points", "assists") > -0.05
    assert (g.players[("home", "JTATUM", "threes")] * 3 <= g.players[("home", "JTATUM", "points")]).all()
    r = PR.price_joint(g, [_leg("KXNBAPTS-26FEB19NYKBOS-BOSJTATUM0-25"), _leg("KXNBA3PT-26FEB19NYKBOS-BOSJTATUM0-3")])
    assert r["lift"] > 1.3 and r["resolved"] and "same_player_cross_stat" in r["flags"]


def test_point_in_time_nothing_stamped_after_the_row():
    mod = _model(n=100)
    late = dict(_stamps(), pam=("pam_pit/nba", AS_OF + timedelta(seconds=1)))
    with pytest.raises(B.LookaheadError, match="pam"):
        B.build_game_draws(_inp(stamps=late), mod)
    B.build_game_draws(_inp(stamps=_stamps(AS_OF)), mod)                        # equal to as_of is allowed
    with pytest.raises(B.LookaheadError):
        B.build_game_draws(_inp(as_of=TIP, stamps=_stamps(TIP - timedelta(hours=2))), mod)
    g = B.build_game_draws(_inp(), mod)
    assert all(ts <= AS_OF for ts in (datetime.fromisoformat(v.split(" @ ")[1]) for k, v in g.inputs_stamp.items() if " @ " in v and k in _stamps()))


def test_cache_one_build_per_game_per_as_of_and_loud_on_changed_inputs():
    c = B.BoardDrawsCache(_model(n=300))
    g1 = c.get(_inp())
    assert c.get(_inp()) is g1 and c.builds == 1
    with pytest.raises(ValueError):
        c.get(_inp(row=dict(ROW, ppp_h=117.0)))
    c.get(_inp(as_of=AS_OF - timedelta(minutes=30), stamps=_stamps(AS_OF - timedelta(hours=4))))
    assert c.builds == 2 and np.array_equal(B.build_game_draws(_inp(), _model(n=300)).home, g1.home)


def test_coverage_lists_every_family_priced_or_names_the_missing_stat():
    g = B.build_game_draws(_inp(), _model(n=500))
    cov = B.coverage(g)
    priced = {k for k, v in cov.items() if v == "priced"}
    assert {"moneyline", "spread", "total", "team_total", "player_points", "player_rebounds", "player_assists", "player_threes",
            "player_pra", "player_pr", "player_pa", "player_ra"} <= priced
    for fam in ("player_steals", "player_blocks", "player_stocks", "player_free_throws", "1H_spread", "1H_total", "1Q_total"):
        assert cov[fam].startswith("unpriced") and fam in B.MISSING_STAT, (fam, cov[fam])
    assert set(cov) - priced == set(B.MISSING_STAT)                            # nothing unpriced goes unlisted


def test_same_game_combo_prices_from_the_one_draw():
    g = B.build_game_draws(_inp(), _model(n=40000))
    r = PR.price_joint(g, [_leg("KXNBAGAME-26FEB19NYKBOS-BOS"), _leg("KXNBAPTS-26FEB19NYKBOS-BOSJTATUM0-25"),
                           _leg("KXNBAPRA-26FEB19NYKBOS-BOSJTATUM0-35")])
    assert r["p_all"] is not None and r["lift"] > 1.0 and not r["legs_unpriced"]


def test_memory_and_runtime_for_a_slate_on_fixtures():
    cache = B.BoardDrawsCache(_model(n=4000))
    tracemalloc.start()
    t0 = time.perf_counter()
    for i in range(12):
        cache.get(_inp(game=f"nba:26FEB19A{i:02d}H{i:02d}"[:17] + f"{i:01d}"[:0]))
    dt = time.perf_counter() - t0
    cur, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    print(f"slate 12 games x 4000 draws: {dt:.2f}s held {cache.nbytes()/1e6:.1f} MB peak {peak/1e6:.1f} MB")
    assert dt < 30 and cache.nbytes() < 100e6 and peak < 400e6
