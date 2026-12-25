"""W180.5: tonight's role, linemates and position prior for NHL players (PM_NHL_PLAYER_USAGE, default OFF)."""
import dataclasses
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from prediction_market_bot.nhl_engine import player_layer_v1 as PL
from prediction_market_bot.nhl_engine import player_usage_nhl as U

sys.path.insert(0, str(Path(__file__).parent))                     # the W174.5 store fixture is reused below

LG = PL.LeagueRates(shooting_pct=0.1, shots_per_min=0.1, assists_per_min=0.02, assist_split=(0.1, 0.11, 0.79), save_pct=0.9,
                    p_unconfirmed_starts=0.8, pp_goal_share=0.2)


def _game(rows):
    return U.one_game(*(list(c) for c in zip(*rows)), goalies={90, 91})


def _rows():
    """(period, start, end, pid, team): 1 and 2 always together; 3 alone in the second half; team 20 a man short for the last 100s."""
    out = [(1, 0, 600, 90, 10), (1, 0, 600, 91, 20)]
    out += [(1, 0, 300, p, 10) for p in (1, 2)] + [(1, 300, 600, p, 10) for p in (3, 4)]
    out += [(1, 0, 500, p, 20) for p in (5, 6)] + [(1, 500, 600, 5, 20)]
    return out


def test_one_game_splits_even_strength_and_power_play():
    pids, ev, pp, pair_ev, _pair_pp = _game(_rows())[10]
    at = {int(p): j for j, p in enumerate(pids)}
    assert ev[at[1]] == 300 and pp[at[1]] == 0
    assert ev[at[3]] == 200 and pp[at[3]] == 100
    assert pair_ev[at[1], at[2]] == 300 and pair_ev[at[1], at[3]] == 0


def test_usage_follows_the_recent_role_and_who_plays_together():
    a, b = (1, 2, 11, 12, 13), (3, 4, 14, 15, 16)                  # two five-man units, half the game each
    rows = [(1, 0, 600, 90, 10), (1, 0, 600, 91, 20)]
    rows += [(1, 0, 400, p, 10) for p in a] + [(1, 400, 600, p, 10) for p in b] + [(1, 0, 600, p, 20) for p in (5, 6, 7, 8, 9)]
    u = U.usage([1, 2, 3, 4], {p: [(1, 10)] for p in (1, 2, 3, 4)}, {1: _game(rows)}, half_life=4, g=1.0, pair_prior_s=10.0)
    assert np.isclose(u["ev"].sum(), 1) and u["pp"] is None        # no power play seen: the old split stays
    assert u["ev"][0] > u["ev"][2]
    assert u["aff_ev"][0, 1] > 1 > u["aff_ev"][0, 2]               # scorer 1: the linemate is likelier to assist than the other unit


def test_newest_game_weighs_most():
    old = [(1, 0, 600, 90, 10), (1, 0, 600, 91, 20), (1, 0, 500, 1, 10), (1, 500, 600, 2, 10), (1, 0, 600, 5, 20)]
    new = [(1, 0, 600, 90, 10), (1, 0, 600, 91, 20), (1, 0, 100, 1, 10), (1, 100, 600, 2, 10), (1, 0, 600, 5, 20)]
    games = {1: _game(old), 2: _game(new)}
    u = U.usage([1, 2], {p: [(1, 10), (2, 10)] for p in (1, 2)}, games, half_life=1, g=1.0)
    assert u["ev"][1] > u["ev"][0]


def test_affinity_moves_assists_and_team_goals_still_add_up():
    sk = [PL.Skater(str(i), 0.25, 0.25) for i in range(4)]
    goals = np.random.default_rng(0).poisson(3.0, 4000)
    aff = np.ones((4, 4))
    aff[0, 1] = aff[1, 0] = 8.0
    base = PL.allocate_side(goals, sk, LG, 0.2, np.random.default_rng(1))
    with_aff = PL.allocate_side(goals, sk, LG, 0.2, np.random.default_rng(1), affinity=(aff, aff))
    assert (sum(v["goals"] for v in with_aff.values()) == goals).all()
    both = lambda a: ((a["0"]["goals"] > 0) & (a["1"]["assists"] > 0)).mean()  # noqa: E731
    assert both(with_aff) > both(base) + 0.02


def test_position_prior_and_no_prior_is_unchanged():
    sk = PL.Skater("1", 0.1, goals=0.0, shots=0.0, assists=0.0, toi_min=0.0)
    assert PL.multipliers(sk, LG) == (1.0, 1.0)
    d = PL.multipliers(dataclasses.replace(sk, prior=(0.05, 0.1, 0.02)), LG)
    assert np.isclose(d[0], 0.5) and d[1] == 1.0
    box = pd.DataFrame({"season": [2024, 2024], "group": ["forwards", "defense"], "goals": [10, 4], "sog": [80, 80], "assists": [10, 10],
                        "toi_s": [60000, 60000]})
    pri = U.position_priors(box, 2025)
    assert pri["forwards"][0] == 0.125 and pri["defense"][0] == 0.05


def test_league_with_usage_keeps_assists_per_goal():
    got = U.league_with_usage(LG, {"m_shooting_x": 1, "m_volume_x": 1, "m_assist_x": 2})
    assert np.isclose(got.assist_split[0], U.UNASSISTED)
    assert np.isclose(got.assist_split[1] + 2 * got.assist_split[2], 0.11 + 2 * 0.79)
    assert got.m_assist == 2 * LG.m_assist


def _with_shifts(root):
    from test_w174_5_nhl_player_box import _store

    _store(root)
    for season in (2025, 2026):
        box = pd.read_parquet(root / f"box_players_{season}.parquet")
        rows = []
        for (gid, team), g in box.groupby(["game_id", "team_id"]):
            for k, p in enumerate(g.player_id):
                if g.group.iloc[k] == "goalies":
                    if k == 18:
                        rows.append((gid, p, team, 1, 0, 1200))
                    continue
                start = 200 * (k // 5)
                rows.append((gid, p, team, 1, start, start + 200))
        pd.DataFrame(rows, columns=["game_id", "player_id", "team_id", "period", "start_s", "end_s"]).to_parquet(root / f"shifts_{season}.parquet")


def test_switch_off_is_identical_and_on_keeps_team_goals(tmp_path, monkeypatch):
    from test_w174_5_nhl_player_box import ON, _draws, _layer

    monkeypatch.setattr(PL, "pp_share_from_row", lambda row, side: 0.2)
    _with_shifts(tmp_path)
    d = _draws()
    off = _layer(tmp_path, ON)(d)
    zero = _layer(tmp_path, {**ON, U.USAGE_FLAG: "0"})(d)
    assert "usage" not in off.inputs_stamp["player_layer"]
    assert all(np.array_equal(off.players[k], zero.players[k]) for k in off.players)
    on = _layer(tmp_path, {**ON, U.USAGE_FLAG: "1"})(d)
    assert on.inputs_stamp["player_layer"]["usage"]["unit_rule"] == "recent games' unit"
    assert on.home is d.home and set(on.players) == set(off.players)
    goals = sum(v for (side, _c, stat), v in on.players.items() if side == "home" and stat == "goals")
    assert (goals <= d.home + 1).all()                               # listed players never exceed the team's score


def test_no_shifts_keeps_the_team_draws_and_says_why(tmp_path, monkeypatch):
    from test_w174_5_nhl_player_box import ON, _draws, _layer, _store

    monkeypatch.setattr(PL, "pp_share_from_row", lambda row, side: 0.2)
    _store(tmp_path)
    out = _layer(tmp_path, {**ON, U.USAGE_FLAG: "1"})(_draws())
    assert out.players == {} and out.inputs_stamp["player_layer"]["skipped"].startswith("LookupError")


def test_young_player_prior_only_for_the_young_with_little_history(tmp_path, monkeypatch):
    bio = tmp_path / "young.json"
    bio.write_text('{"1": ["2006-01-01", "top10"], "2": ["2006-01-01", "later"], "3": ["1995-01-01", "top10"]}')
    monkeypatch.setattr(U, "BIO", bio)
    box = pd.DataFrame({"season": [2026] * 40 + [2026], "player_id": [2] * 40 + [1], "start": pd.to_datetime(["2026-11-01"] * 41, utc=True)})
    got = U.new_player_priors(box, 2026, {1: "forwards", 2: "forwards", 3: "forwards", 4: "defense"})
    assert got == {1: U.NEW_PRIORS[("forwards", "top10")]}          # 2 has 40 games, 3 is too old, 4 has no birth date on file


def test_usage_has_its_own_model_id(tmp_path, monkeypatch):
    from test_w174_5_nhl_player_box import ON, _draws, _layer

    monkeypatch.setattr(PL, "pp_share_from_row", lambda row, side: 0.2)
    _with_shifts(tmp_path)
    assert _layer(tmp_path, ON)(_draws()).inputs_stamp["player_layer"]["source"] == PL.MODEL_ID
    assert _layer(tmp_path, {**ON, U.USAGE_FLAG: "1"})(_draws()).inputs_stamp["player_layer"]["source"] == U.MODEL_ID
