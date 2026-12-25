"""W180.4: known-answer tests for the MLB 2027 challenger (player trips, park fit, frozen file).

No network, no store: every input is planted so the right answer is known."""
import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.mlb_engine import challenger_2027 as ch
from prediction_market_bot.mlb_engine import player_trips as pt

LG = np.array([.22, .085, .14, .043, .004, .03, .478])


def _P(rates=LG):
    return np.tile(np.asarray(rates, float), (2, 2, 9, 1))


def _cum_outs_and_hr():
    """Transition table where a home run scores one and every other class is an out."""
    t = np.zeros((24, 7, (25 * 8)))
    from prediction_market_bot.mlb_engine.team_form_mlb import END, MAXR
    for state in range(24):
        outs = state % 3                      # state = bases * 3 + outs
        nxt = END if outs == 2 else state + 1
        for cls in range(7):
            state_after, runs = (state, 1) if cls == 5 else (nxt, 0)
            t[state, cls, state_after * MAXR + runs] = 1.0
    t = t[:, :, :(END + 1) * MAXR]
    cum = np.cumsum(t, axis=-1)
    cum[..., -1] = 1.0
    return cum


def test_removal_leaves_runs_alone_and_cuts_only_later_trips():
    removal = np.ones((5, 9, 2, 5))  # every starter is gone before the second trip
    bf = np.array([22.0, 22.0])
    keep = pt.simulate_players(_P(), bf, _cum_outs_and_hr(), 500, seed=3)
    gone = pt.simulate_players(_P(), bf, _cum_outs_and_hr(), 500, seed=3, removal=removal)
    assert np.array_equal(keep["home_runs"], gone["home_runs"])
    assert np.array_equal(keep["away_runs"], gone["away_runs"])
    assert np.array_equal(keep["pa_all"], gone["pa_all"])
    assert gone["pa"].max() == 1 and keep["pa"].min() >= 2


def test_home_does_not_bat_in_the_ninth_when_ahead():
    P = _P([1, 0, 0, 0, 0, 0, 0])
    P[1, :, 0] = [0, 0, 0, 0, 0, 1, 0]   # home leadoff always homers, everyone else strikes out
    s = pt.simulate_players(P, np.array([22.0, 22.0]), _cum_outs_and_hr(), 50, seed=1)
    assert (s["innings"] == 9).all() and (s["away_runs"] == 0).all()
    # home: 8 innings of three outs plus one PA per home run by the leadoff spot, nothing in the ninth
    assert np.array_equal(s["pa_all"][:, 1].sum(1), 24 + s["home_runs"])
    assert (s["pa_all"][:, 0].sum(1) == 27).all()


def test_home_factor_splits_the_edge_evenly():
    f = np.array([.9, 1.1, 1.0, 1.0, 1.0, 1.2, 1.0])
    w = pt.apply_home(_P(), f)
    assert np.allclose(w.sum(-1), 1.0)
    assert w[1, 0, 0, 5] > LG[5] > w[0, 0, 0, 5]
    assert np.allclose(pt.apply_home(_P(), np.ones(7)), _P())


def test_removal_table_known_share():
    rows = []
    for game in range(400):
        for spot in range(9):
            for trip in (1, 2):
                sub = trip == 2 and game % 4 == 0
                rows.append({"game_pk": game, "home": 0, "spot": spot, "trip": trip,
                             "batter": 100 + spot if not sub else 200 + spot, "starter_of_spot": 100 + spot})
    t = pt.removal_table(pd.DataFrame(rows), np.zeros(len(rows)))
    assert np.allclose(t[0, :, 0, int(pt.margin_bucket(np.array(0)))], 0.25)


def test_tilt_hits_both_means():
    rng = np.random.default_rng(5)
    hist = pt.joint_hist(rng.poisson(4.4, 4000), rng.poisson(4.4, 4000))
    np.fill_diagonal(hist, 0.0)               # a simulated game never ends level
    d = pt.tilt(hist, 0.6, 9.5)
    h, a = np.indices(d.shape)
    assert d.sum() == pytest.approx(1.0)
    assert float(((h - a) * d).sum()) == pytest.approx(0.6, abs=1e-6)
    assert float(((h + a) * d).sum()) == pytest.approx(9.5, abs=1e-6)
    p = pt.game_prices(d)
    assert p["home_win"] + p["away_win"] == pytest.approx(1.0)
    assert p["total_ge_8"] >= p["total_ge_9"]


def _season(season, bump, rng):
    rows = []
    for i in range(2430):
        h, a = rng.choice(30, 2, replace=False)
        extra = bump if h == 0 else 0.0
        rows.append({"game_pk": season * 10000 + i, "season": season, "venue_id": 9000 + int(h), "home_id": int(h),
                     "away_id": int(a), "home_runs": rng.poisson(4.4 + extra), "away_runs": rng.poisson(4.4 + extra),
                     "innings_scheduled": 9})
    return rows


def test_park_fit_finds_the_high_park_and_reads_only_the_past():
    rng = np.random.default_rng(7)
    sched = pd.DataFrame([r for y in (2021, 2022, 2023) for r in _season(y, 1.0, rng)])
    e = ch.park_map(ch.park_effects(sched, 2024))
    assert 1.4 < e[9000] < 2.4                       # planted +2.0 on the total
    assert max(abs(v) for k, v in e.items() if k != 9000) < 0.7
    later = sched.assign(season=2030, home_runs=50)
    assert ch.park_map(ch.park_effects(pd.concat([sched, later]), 2024)) == e


def test_rebuilt_park_starts_again(monkeypatch):
    rng = np.random.default_rng(8)
    sched = pd.DataFrame([r for y in (2021, 2022) for r in _season(y, 1.0, rng)])
    monkeypatch.setitem(ch.PARK_CHANGES, 9000, (2023,))
    assert 9000 not in ch.park_map(ch.park_effects(sched, 2023))


def test_game_equations_recover_planted_coefficients():
    rng = np.random.default_rng(9)
    d = pd.DataFrame(rng.normal(size=(500, 9)),
                     columns=["exp_home", "exp_away", "r_off_h", "r_off_a", "r_def_h", "r_def_a", "d_k_h", "d_k_a",
                              "park_total"])
    margin, total = d.exp_home - d.exp_away + 0.3, d.exp_home + d.exp_away + 0.5 * d.park_total
    d["home_runs"], d["away_runs"] = (total + margin) / 2, (total - margin) / 2
    eq = ch.fit_game_equations(d)
    m, t = ch.game_means(eq, d)
    assert np.allclose(m, margin) and np.allclose(t, total)
    assert eq["total"][-1] == pytest.approx(0.5)


def test_frozen_file_is_deterministic_and_refuses_the_wrong_hash(tmp_path):
    frozen = {"version": ch.VERSION, "x": [1.5, 2.0]}
    a = ch.write_frozen(tmp_path / "a.json.gz", frozen)
    assert a == ch.write_frozen(tmp_path / "b.json.gz", dict(reversed(list(frozen.items()))))
    assert ch.load_frozen(tmp_path / "a.json.gz", a)["x"] == [1.5, 2.0]
    with pytest.raises(ValueError):
        ch.load_frozen(tmp_path / "a.json.gz", "0" * 64)
