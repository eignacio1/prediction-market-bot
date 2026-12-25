"""W181.2: the NFL passer. Who starts, the passer prior, and moving one team's passer and receivers together."""
import numpy as np

from prediction_market_bot.nfl_engine import passer as PQ


def _row(**kw):
    base = dict(last=False, rank=2, status="", practice="", returning=False, share=0.0, week=8, dead=False)
    return PQ.features(**{**base, **kw})


def test_features_mark_week_one_dead_games_and_missing_from_the_chart():
    x = _row(last=True, rank=1, week=1, dead=True)
    assert x["wk1_last"] == x["wk1_rank1"] == x["dead_last"] == 1.0 and x["off_chart"] == 0.0
    assert _row(rank=None)["off_chart"] == 1.0
    assert _row(practice="Did Not Participate In Practice")["dnp"] == 1.0


def test_start_probs_sum_to_one_and_an_out_starter_loses():
    beta = {"last": 1.0, "rank1": 2.0, "out": -5.0}
    fit = PQ.start_probs({"a": _row(last=True, rank=1), "b": _row()}, beta)
    hurt = PQ.start_probs({"a": _row(last=True, rank=1, status="Out"), "b": _row()}, beta)
    assert abs(sum(fit.values()) - 1) < 1e-9 and max(fit, key=fit.get) == "a" and max(hurt, key=hurt.get) == "b"
    assert PQ.start_probs({}, beta) == {}


def test_prior_row_reads_draft_round_experience_and_age():
    info = {"draft_round": 1, "rookie_season": 2024, "birth_year": 2002}
    assert PQ.prior_row(info, 2026) == [1.0, 1.0, 0.0, 0.0, 2.0, -1.0]
    assert PQ.prior_row({}, 2026) == [1.0, 0.0, 0.0, 0.0, 0.0, -1.0]


def test_apply_passing_moves_passer_and_receivers_together():
    rng = np.random.default_rng(1)
    a, b = rng.poisson(80, 500), rng.poisson(50, 500)
    players = {("home", "q", "PASSYDS"): a + b + rng.poisson(90, 500), ("home", "r1", "RECYDS"): a, ("home", "r2", "RECYDS"): b,
               ("home", "r1", "RRYDS"): a + 5, ("home", "q", "PASSATT"): rng.poisson(33, 500), ("away", "z", "RECYDS"): a.copy()}
    out = PQ.apply_passing(players, "home", "q", 30.0, 180.0, 4.0, 7)
    q = out[("home", "q", "PASSYDS")]
    assert abs(q.mean() - 180) < 3
    assert np.all(out[("home", "r1", "RECYDS")] + out[("home", "r2", "RECYDS")] <= q + 2)
    assert np.array_equal(out[("home", "r1", "RRYDS")], out[("home", "r1", "RECYDS")] + 5)
    assert abs(out[("home", "q", "PASSATT")].mean() - 30) < 1
    assert np.array_equal(out[("away", "z", "RECYDS")], players[("away", "z", "RECYDS")])
    assert PQ.apply_passing(players, "home", "nobody", 30.0, 180.0, 4.0, 7) is players
