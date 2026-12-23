"""W160.4-A: skater / goalie layer on the NHL goal draws. Team goals unchanged by allocation; known-answer shares; goalie start source."""
import dataclasses
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.nhl_engine import board_draws_v1 as B
from prediction_market_bot.nhl_engine import player_layer_v1 as P
from prediction_market_bot.nhl_engine.model import Fitted

UTC = timezone.utc
AS_OF = datetime(2026, 12, 10, 23, 0, tzinfo=UTC)
FEAT = datetime(2026, 12, 10, 12, 0, tzinfo=UTC)
LG = P.LeagueRates(shooting_pct=0.10, shots_per_min=0.10, assists_per_min=0.03, assist_split=(0.1, 0.2, 0.7), save_pct=0.90,
                   p_unconfirmed_starts=0.8, pp_goal_share=0.2)
FIT = Fitted(coef=np.array([0.0, 1.0, 0.05, -0.05, 0.03, 0.0, -2.0]), k=40.0, p_home_ot=0.53, tie_odds=1.1)
SNAP = [{"game_id": "TOR-COL-2026-12-10", "home_goalie": "Joseph Woll", "away_goalie": "Scott Wedgewood", "home_confirmed": True,
         "away_confirmed": False, "snapshot_at_utc": "2026-12-10T15:57:00Z"}]


def _row():
    return pd.DataFrame([dict(game_id=1, sec5_h=3000.0, f5_h=2.4, f5_a=2.2, a5_h=2.2, a5_a=2.4, lg_f5_h=2.3, ppt_h=300.0, ppt_a=300.0, sht_h=300.0,
                              sht_a=300.0, pp_h=7.0, pp_a=6.5, pk_h=6.5, pk_a=7.0, lg_pp_h=6.8, rest_h=2.0, rest_a=2.0, gs_h=0.0, gs_a=0.0)])


def _draws(n=60000, snap=SNAP):
    return B.emit_game_draws(FIT, _row(), game_id="TOR-COL-2026-12-10", as_of=AS_OF, features_as_of=FEAT, n=n, seed=7, snapshot_rows=snap)


def _sk(shares, prefix, pp=None):
    return [P.Skater(f"{prefix}{i}", ev_share=s, pp_share=(pp[i] if pp else 0.0)) for i, s in enumerate(shares)]


def _gl(prefix):
    return [P.Goalie(f"{prefix}G1", "Joseph Woll" if prefix == "h" else "Scott Wedgewood", start_weight=0.7),
            P.Goalie(f"{prefix}G2", f"Backup {prefix}", start_weight=0.3)]


def _lay(d, ev=(2, 1, 1, 0.0001), pp=None, ppg=None, **kw):
    lam = {"home": d.inputs_stamp["rates"]["lam_h"], "away": d.inputs_stamp["rates"]["lam_a"]}
    return P.add_player_layer(d, skaters={"home": _sk(ev, "h", pp), "away": _sk(ev, "a", pp)}, goalies={"home": _gl("h"), "away": _gl("a")},
                              league=LG, lam=lam, pp_goal_share=ppg or {"home": 0.0, "away": 0.0}, seed=11, **kw)


def test_team_goals_unchanged_and_allocation_sums_to_regulation_goals():
    d = _draws()
    e = _lay(d)
    assert np.array_equal(e.home, d.home) and np.array_equal(e.away, d.away) and e.periods is d.periods and e.n == d.n
    for side, idx in (("home", 0), ("away", 1)):
        reg = (d.home, d.away)[idx] - d.periods["OT"][idx]
        tot = sum(e.players[(side, f"{side[0]}{i}", "goals")] for i in range(4))
        assert np.array_equal(tot, reg)                                         # every regulation goal has exactly one scorer, none invented


def test_points_assists_bounds_and_scorer_never_assists_own_goal():
    d = _draws()
    e = _lay(d)
    reg = d.home - d.periods["OT"][0]
    ast = sum(e.players[("home", f"h{i}", "assists")] for i in range(4))
    assert np.all(ast <= 2 * reg)
    for i in range(4):
        assert np.array_equal(e.players[("home", f"h{i}", "points")], e.players[("home", f"h{i}", "goals")] + e.players[("home", f"h{i}", "assists")])
        one = reg == 1                                                          # a lone goal: its scorer has no assist
        assert not np.any((e.players[("home", f"h{i}", "goals")][one] == 1) & (e.players[("home", f"h{i}", "assists")][one] > 0))


def test_known_answer_scorer_shares_ev():
    d = _draws(n=120000)
    e = _lay(d, ev=(2, 1, 1, 1e-9))
    tot = sum(e.players[("home", f"h{i}", "goals")].sum() for i in range(4))
    share = [e.players[("home", f"h{i}", "goals")].sum() / tot for i in range(3)]
    assert share == pytest.approx([0.5, 0.25, 0.25], abs=0.006)


def test_known_answer_pp_unit_takes_pp_goals():
    d = _draws(n=100000)
    e = _lay(d, ev=(1, 1, 1, 1), pp=(1, 0, 0, 0), ppg={"home": 1.0, "away": 1.0})
    reg = d.home - d.periods["OT"][0]
    assert np.array_equal(e.players[("home", "h0", "goals")], reg)             # all goals PP, one PP-unit skater


def test_known_answer_assist_split():
    d = _draws(n=120000)
    e = _lay(d, ev=(1, 1, 1, 1))
    reg = (d.home - d.periods["OT"][0]).sum()
    ast = sum(e.players[("home", f"h{i}", "assists")].sum() for i in range(4))
    assert ast / reg == pytest.approx(0.2 + 2 * 0.7, abs=0.01)                   # p1 + 2 p2


def test_shrinkage_known_answers():
    assert P.multipliers(P.Skater("x", 1.0), LG) == (1.0, 1.0)                  # no history -> league
    sk = P.Skater("y", 1.0, goals=30, shots=200, assists=20, toi_min=1000, )
    sc, a = P.multipliers(sk, LG)
    sh = (30 + 300 * 0.10) / (200 + 300) / 0.10
    vol = (200 + 600 * 0.10) / (1000 + 600) / 0.10
    assert sc == pytest.approx(vol * sh) and a == pytest.approx((20 + 600 * 0.03) / (1000 + 600) / 0.03)


def test_pp_share_from_row_is_the_split_of_expected_xg():
    r = _row().iloc[0]
    for s in ("h", "a"):
        assert 0.0 < P.pp_share_from_row(r, s) < 1.0


def test_goalie_confirmed_always_starts_and_unconfirmed_follows_league_prob():
    d = _draws(n=100000)
    e = _lay(d)
    assert e.players[("home", "hG1", "started")].all() and not e.players[("home", "hG2", "started")].any()      # Woll confirmed
    assert e.players[("away", "aG1", "started")].mean() == pytest.approx(0.8, abs=0.005)                       # Wedgewood unconfirmed
    assert np.array_equal(e.players[("away", "aG1", "started")] + e.players[("away", "aG2", "started")], np.ones(d.n, dtype=np.int64))
    assert e.inputs_stamp["player_layer"]["sides"]["home"]["goalie_start_source"] == "snapshot_confirmed"


def test_goalie_no_snapshot_uses_roster_weights_and_says_so():
    d = _draws(n=100000, snap=None)
    e = _lay(d)
    assert e.players[("home", "hG1", "started")].mean() == pytest.approx(0.7, abs=0.006)
    assert e.inputs_stamp["player_layer"]["sides"]["home"]["goalie_start_source"] == "roster_start_weight_no_named_starter"


def test_goalie_saves_mean_known_answer_and_zero_when_not_started():
    d = _draws(n=120000)
    e = _lay(d)
    lam_a = d.inputs_stamp["rates"]["lam_a"]
    sv = LG.save_pct                                                             # no history -> league
    s = e.players[("home", "hG1", "saves")]                                      # home goalie faces the AWAY rate
    assert s.mean() == pytest.approx(lam_a * sv / (1 - sv), rel=0.01)
    assert np.all(e.players[("away", "aG2", "saves")][e.players[("away", "aG2", "started")] == 0] == 0)


def test_price_players_ladder_and_saves_conditional():
    d = _draws()
    e = _lay(d)
    p = P.price_players(e, [("home", "h0", "goals", 1), ("home", "h0", "goals", 2), ("home", "h0", "points", 1), ("home", "hG1", "saves", 20),
                            ("home", "hG1", "saves", 30)])
    assert p[("home", "h0", "goals", 1)] >= p[("home", "h0", "goals", 2)]
    assert p[("home", "h0", "points", 1)] >= p[("home", "h0", "goals", 1)]
    assert p[("home", "hG1", "saves", 20)] >= p[("home", "hG1", "saves", 30)]
    assert np.isnan(P.price_players(e, [("home", "hG2", "saves", 10)])[("home", "hG2", "saves", 10)])         # never started: not priced


def test_league_rates_validation_and_needs_draws_with_ot_credit():
    with pytest.raises(ValueError):
        P.LeagueRates(0.1, 0.1, 0.03, (0.5, 0.5, 0.5), 0.9, 0.8, 0.2)
    d = _draws(n=100)
    import dataclasses
    with pytest.raises(ValueError):
        _lay(dataclasses.replace(d, periods=None))


def test_overtime_goal_is_allocated_only_when_the_shootout_share_is_known():
    d = _draws()
    plain = _lay(d)
    lam = {"home": d.inputs_stamp["rates"]["lam_h"], "away": d.inputs_stamp["rates"]["lam_a"]}
    with_ot = P.add_player_layer(d, skaters={s: _sk((2, 1, 1, 0.0001), s[0]) for s in ("home", "away")}, goalies={"home": _gl("h"), "away": _gl("a")},
                                 league=dataclasses.replace(LG, p_shootout=0.3), lam=lam, pp_goal_share={"home": 0.0, "away": 0.0}, seed=11)
    ot_draws = d.periods["OT"][0] + d.periods["OT"][1]
    extra_total = 0
    for side, idx in (("home", 0), ("away", 1)):
        extra = sum(with_ot.players[(side, f"{side[0]}{i}", "goals")] - plain.players[(side, f"{side[0]}{i}", "goals")] for i in range(4))
        assert set(np.unique(extra)) <= {0, 1} and np.all(extra <= d.periods["OT"][idx])      # one goal at most, only to the tie-break winner
        extra_total += extra.sum()
    assert abs(extra_total / ot_draws.sum() - 0.7) < 0.02                                     # the rest of the tie-breaks are shootouts
    assert np.array_equal(with_ot.home, d.home) and np.array_equal(with_ot.away, d.away)


def test_shootout_share_reads_only_earlier_seasons(tmp_path):
    for s, kinds in ((2025, ["REG", "OT", "OT", "OT", "SO"]), (2026, ["SO", "SO"])):
        pd.DataFrame({"game_type": 2, "last_period_type": kinds}).to_parquet(tmp_path / f"games_{s}.parquet")
    assert P.shootout_share(tmp_path, [2025, 2026], 2026) == 0.25
    assert P.shootout_share(tmp_path, [2026], 2026) is None
