"""W181.8: known-answer tests for the MLB morning price (expected lineup, starter, rates version 2, scenario simulator).

No network, no store: a small planted league where the right answer is known."""
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.mlb_engine import challenger_2027 as ch
from prediction_market_bot.mlb_engine import expected_lineup as el
from prediction_market_bot.mlb_engine import pa_model as pm
from prediction_market_bot.mlb_engine import pa_rates_v2 as v2
from prediction_market_bot.mlb_engine import player_trips as pt
from prediction_market_bot.mlb_engine.team_form_mlb import END, MAXR

ROOT = Path(__file__).resolve().parents[1]
DAYS = pd.date_range("2026-04-01", periods=30)
EVENTS = ["strikeout", "walk", "single", "double", "home_run", "field_out", "field_out", "field_out"]


def _store(seed=1):
    """Two teams, a game a day. Five starters each in strict turn; the same nine start, except spot 9 which alternates."""
    rng = np.random.default_rng(seed)
    pa, games, lineups = [], [], []
    for n, day in enumerate(DAYS):
        pk = 100 + n
        sp = {"H": 500 + n % 5, "A": 600 + n % 5}
        games.append({"game_pk": pk, "game_date": day, "home_team": "H", "away_team": "A", "home_starter": sp["H"],
                      "away_starter": sp["A"], "home_runs": 4, "away_runs": 3})
        for team, side, base in (("H", "home", 10), ("A", "away", 40)):
            nine = [base + i for i in range(8)] + [base + 8 + n % 2]
            for slot, b in enumerate(nine, 1):
                lineups.append({"game_pk": pk, "team_side": side, "slot": slot, "batter": b})
            other = "A" if team == "H" else "H"
            for k, b in enumerate(nine * 4):
                pa.append({"game_pk": pk, "game_date": day, "home_team": "H", "away_team": "A",
                           "inning_topbot": "Bot" if team == "H" else "Top", "batter": b,
                           "pitcher": sp[other] if k < 24 else (700 if other == "H" else 800), "stand": "R" if b % 2 else "L",
                           "p_throws": "R", "events": EVENTS[rng.integers(len(EVENTS))],
                           "at_bat_number": 2 * k + (team == "H")})
    return pd.DataFrame(pa), pd.DataFrame(games), pd.DataFrame(lineups)


def _night(games):
    return {int(k): "night" for k in games.game_pk}


def _cum():
    t = np.zeros((24, 7, (END + 1) * MAXR))
    for state in range(24):
        nxt = END if state % 3 == 2 else state + 1
        for cls in range(7):
            after, runs = (state, 1) if cls == 5 else (nxt, 0)
            t[state, cls, after * MAXR + runs] = 1.0
    cum = np.cumsum(t, axis=-1)
    cum[..., -1] = 1.0
    return cum


def test_starter_and_lineup_inputs_read_only_earlier_days():
    pa, games, lineups = _store()
    day = DAYS[20]
    whole = el.History(games, lineups, pa, _night(games))
    past = games[games.game_date < day]
    cut = el.History(past, lineups[lineups.game_pk.isin(past.game_pk)], pa[pa.game_date < day], _night(games))
    ids_a, x_a = el.starter_rows(whole, "H", day)
    ids_b, x_b = el.starter_rows(cut, "H", day)
    assert ids_a == ids_b and np.array_equal(x_a, x_b) and ids_a[-1] == el.OTHER
    a, b = el.lineup_rows(whole, "H", day, True), el.lineup_rows(cut, "H", day, True)
    assert a["cands"] == b["cands"] and np.array_equal(a["X"], b["X"]) and np.array_equal(a["spot"], b["spot"])
    # the starter due on day 20 (turn 20 % 5 = 0) has had four days off and has waited longest
    due = ids_a.index(500)
    assert x_a[due, el.STARTER_COLS.index("d5")] == 1 and x_a[due, el.STARTER_COLS.index("q1")] == 1


def test_chances_add_to_the_job_and_draws_follow_them():
    X = np.zeros((14, len(el.BAT_COLS)))
    X[:, el.BAT_COLS.index("sh5")] = np.linspace(0, 1, 14)
    coef = np.zeros(len(el.BAT_COLS))
    coef[el.BAT_COLS.index("sh5")] = 4.0
    p = el.lineup_probs(X, coef)
    assert p.sum() == pytest.approx(9.0, abs=1e-6) and (p > 0).all() and (p < 1).all()
    rng = np.random.default_rng(3)
    cands, spot = list(range(14)), np.arange(14.0)
    draws = [el.draw_nine(cands, p, spot, rng) for _ in range(4000)]
    assert all(len(set(d)) == 9 and d == sorted(d) for d in draws)          # nine different players, in spot order
    share = np.bincount(np.concatenate(draws), minlength=14) / len(draws)
    assert np.allclose(share, p, atol=0.03)
    assert el.starter_probs(np.ones((4, 1)), [0.0]) == pytest.approx([0.25] * 4)


def test_one_scenario_with_equal_layers_is_the_engine_draw_for_draw():
    rng = np.random.default_rng(5)
    P = rng.dirichlet(np.ones(7), size=(2, 2, 9))                          # [side, starter/pen, spot, class]
    wide = np.stack([P[:, 0], P[:, 0], P[:, 0], P[:, 1]], axis=1)[None]    # [scn, side, layer, spot, class]
    bf = np.array([22.0, 24.0])
    removal = np.full((5, 9, 2, 5), 0.1)
    a = pt.simulate_players(P, bf, _cum(), 300, seed=11, removal=removal)
    b = v2.simulate_scenarios(wide, bf[None], _cum(), 300, 11, removal)
    assert set(a) == set(b)
    for k in a:
        assert np.array_equal(a[k], b[k]), k


def test_rates_ignore_the_day_itself_and_later():
    pa, games, _ = _store()
    day = DAYS[20]
    whole = v2.RateHistory(pa, games)
    cut = v2.RateHistory(pa[pa.game_date < day], games[games.game_date < day])
    ask = ([10, 11, 40], [600, 601, 500], ["A", "A", "H"], [day] * 3)
    a, b = whole.matchups(*ask), cut.matchups(*ask)
    for k in ("sh", "th", "b", "b_pen", "p", "pen", "bf_mean"):
        assert np.array_equal(a[k], b[k]), k
    base = np.full(7, 1 / 7)
    assert np.allclose(whole.level(a["dates"], base), cut.level(b["dates"], base))


def test_fallback_params_give_the_engine_inputs():
    """The shipped path when version 2's rates miss the bar: version 1's rates and length of start, exactly."""
    pa, games, lineups = _store()
    day = DAYS[20]
    lg = pm.fit_league(pm.prep(pa[pa.game_date < day]))
    inp = pm.game_inputs(games[games.game_date == day], lineups, pm.PAHistory(pa[pa.game_date < day],
                         games[games.game_date < day]), lg)
    params = {"league": lg.tolist(), "base": [1.0] * 7, "recent": False, "length": "engine",
              "tto": np.ones((3, 7)).tolist(), "k_bat": [pm.K_B] * 7, "k_pit": [pm.K_P] * 7}
    R, bf = v2.price_scenarios(v2.RateHistory(pa, games), params, inp["batter_id"][:, None], inp["starter_id"][:, None],
                               inp["home_team"], inp["away_team"], inp["game_date"])
    for layer, ptype in ((0, 0), (1, 0), (2, 0), (3, 1)):
        assert np.allclose(R[:, 0, :, layer], inp["P"][:, :, ptype], rtol=0, atol=1e-12)
    assert np.allclose(bf[:, 0], inp["bf_mean"])


def test_times_through_factor_averages_to_one_and_finds_a_planted_rise():
    n = 3000
    layer = np.repeat([0, 1, 2], n)
    cls = np.concatenate([np.repeat([0, 6], [300, 2700]), np.repeat([0, 6], [600, 2400]), np.repeat([0, 6], [900, 2100])])
    expected = np.full((3 * n, 7), 0.0)
    expected[:, 0], expected[:, 6] = 0.2, 0.8
    f = v2.fit_tto(expected, cls, layer)
    assert f[:, 0] == pytest.approx([0.5, 1.0, 1.5]) and f[:, 0].mean() == pytest.approx(1.0)


def test_a_hitter_is_priced_over_the_draws_that_have_him():
    drawn = np.zeros((4, 2, 9), int)
    drawn[:2, 0, 0] = 7                                                     # in the lineup in two draws, spot 1
    d = {k: np.zeros((4, 2, 9)) for k in ("hits", "tb", "hrs", "ks")}
    d["hits"][0, 0, 0] = 2
    d["hits"][3, 0, 0] = 5                                                  # a draw without him: not counted
    share, lines = v2.given_he_starts(d, drawn, 0, 7)
    assert share == 0.5 and lines["h1"] == 0.5 and lines["h2"] == 0.5 and lines["k1"] == 0.0
    assert v2.given_he_starts(d, drawn, 0, 99) == (0.0, {k: None for k, *_ in v2.HITTER_LINES})


def _runner():
    spec = importlib.util.spec_from_file_location("run_ch27", ROOT / "scripts/run_mlb_challenger_2027.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_morning_slate_uses_nothing_from_that_day(tmp_path, capsys):
    run = _runner()
    pa, games, lineups = _store()
    day = DAYS[-1]
    lg = pm.fit_league(pm.prep(pa))
    frozen = {"version": run.V2, "season": 2026, "n_sims": 80, "n_scenarios": 4, "transition_cum": _cum().tolist(),
              "removal": np.zeros((5, 9, 2, 5)).tolist(), "home_factor": [1.0] * 7, "shift": {},
              "rates": {"league": lg.tolist(), "base": [1 / 7] * 7, "recent": True, "tto": np.ones((3, 7)).tolist(),
                        "k_bat": [150.0] * 7, "k_pit": [300.0] * 7},
              "lineup": {"starter": [0.0] * len(el.STARTER_COLS), "lineup": [0.0] * len(el.BAT_COLS)}}
    sha = ch.write_frozen(tmp_path / "v2.json.gz", frozen)
    dn = tmp_path / "daynight.csv"
    pd.DataFrame({"game_pk": games.game_pk, "day_night": "night"}).to_csv(dn, index=False)
    day_pk = games.game_pk[games.game_date == day]
    blind = games.copy()
    blind.loc[blind.game_date == day, ["home_starter", "away_starter", "home_runs", "away_runs"]] = np.nan
    cut = (pa[pa.game_date < day], blind, lineups[~lineups.game_pk.isin(day_pk)])
    a = run.morning(str(day.date()), tmp_path / "v2.json.gz", sha, dn, tmp_path / "a.jsonl", (pa, games, lineups))
    b = run.morning(str(day.date()), tmp_path / "v2.json.gz", sha, dn, tmp_path / "b.jsonl", cut)
    assert a == b and len(a) == 1
    home = a[0]["home"]
    assert len(home["likely_nine"]) == 9 and home["hitters"][0]["given_he_starts"]["p_h1"] > 0
    c = run.morning(str(day.date()), tmp_path / "v2.json.gz", sha, dn, tmp_path / "p.jsonl", (pa, games, lineups), True)
    posted = lineups[(lineups.game_pk == day_pk.iloc[0]) & (lineups.team_side == "home")].sort_values("slot").batter
    assert c[0]["posted"] and c[0]["home"]["likely_nine"] == posted.tolist() and len(c[0]["home"]["hitters"]) == 9
    with pytest.raises(ValueError):
        run.morning("2025-06-01", tmp_path / "v2.json.gz", sha, dn, tmp_path / "c.jsonl", (pa, games, lineups))
