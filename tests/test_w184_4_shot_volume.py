"""W184.4, PM_NBA_TRIES: what a player tries lately moves his per-minute mean; what went in does not. Off is the price and the board
as they were; on moves player means only, never the game's margin or total."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))                              # the two fixtures below are other test files

from prediction_market_bot.nba_engine import shot_volume as SHOTS
from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2
from test_w178_4_season_shifts import build  # noqa: F401 - the one-game _who_plays harness
from test_w181_1_every_quote import AS_OF, _box, _live, _ticker


def test_off_by_default(monkeypatch):
    monkeypatch.delenv(SHOTS.SWITCH, raising=False)
    assert SHOTS.enabled() is False
    monkeypatch.setenv(SHOTS.SWITCH, "on")
    assert SHOTS.enabled() is True


def test_more_tries_lately_raise_the_mean_and_a_thin_history_does_not():
    flat = [(30.0, 10.0)] * 20
    assert SHOTS.deviations(flat, 100) == (0.0, 0.0)
    assert SHOTS.deviations([(30.0, 20.0)] * 5, 100) == (0.0, 0.0)          # five games: the window is the season
    hot = [(30.0, 10.0)] * 15 + [(30.0, 14.0)] * 5
    d5, d10 = SHOTS.deviations(hot, 100)
    assert d5 > d10 > 0
    assert SHOTS.factor(hot, 100, 0.5, 0.5) > 1.0
    assert SHOTS.factor(hot, 0, 9.0, 9.0) == SHOTS.HI and SHOTS.factor(hot, 0, -9.0, -9.0) == SHOTS.LO


def test_makes_are_not_an_opportunity():
    g = dict(min=30.0, fga=12.0, fta=4.0, tpa=5.0, team_fga=88.0, game_miss=96.0)
    assert SHOTS.opportunity("points", g) == pytest.approx(13.76) and SHOTS.opportunity("threes", g) == 5.0
    assert SHOTS.opportunity("rebounds", g) == pytest.approx(60.0) and SHOTS.opportunity("assists", g) == pytest.approx(47.5)
    assert SHOTS.opportunity("points", dict(g, fta=None)) is None
    hit = [dict(g, points=40.0, fgm=12.0)] * 5
    assert SHOTS.multiplier([g] * 10 + hit, "points", SHOTS.COEF) == 1.0


def test_off_leaves_the_prop_price_and_on_only_multiplies_it(monkeypatch):
    raw = _box()
    for k, g in raw.items():                                                 # the last games: Murray shoots more
        for a in g["box"]["players"][0]["statistics"][0]["athletes"]:
            a["athlete"]["position"], a["starter"] = {"abbreviation": "G"}, True
            if a["athlete"]["displayName"] == "Jamal Murray" and int(k) >= 3:
                a["stats"][1] = "12-24"
    official = {"Nobody": "Out"}
    monkeypatch.delenv(SHOTS.SWITCH, raising=False)
    off = _live(raw, official)
    before = off.explain(_ticker("DENJMURRAY27"), AS_OF)
    assert "tries" not in before
    monkeypatch.setitem(SHOTS.COEF, "points", {"k": 0, "a": 0.5, "b": 0.5, "opp": 0.6})
    on_games = dict(SHOTS.COEF["points"])
    monkeypatch.setenv(SHOTS.SWITCH, "on")
    on = _live(raw, official)
    after = on.explain(_ticker("DENJMURRAY27"), AS_OF)
    assert on_games["a"] == 0.5 and on.sha != off.sha and after["minutes"] == before["minutes"]
    assert after["mean"] == pytest.approx(before["mean"] * after["tries"])
    base = on.base_means("DEN", "UTA", "2027-01-10", ["Jamal Murray", "Not A Player"])
    assert list(base) == ["jamal murray"] and set(base["jamal murray"][1]) == set(V2.V.STATS)


class _V2:
    sha = "c" * 64

    def __init__(self, *_a):
        pass

    def base_means(self, team, defence, date, names):
        return {n.lower(): (33.0, {s: 12.0 for s in ("points", "rebounds", "assists", "threes")}) for n in names if n.endswith("a one")}


def test_the_board_moves_known_players_only_and_never_the_game(build, monkeypatch):  # noqa: F811
    monkeypatch.setattr(V2, "NBAEnginePropsV2", _V2)
    monkeypatch.delenv(SHOTS.SWITCH, raising=False)
    off, m_off, rec_off = build("")
    monkeypatch.setenv(SHOTS.SWITCH, "on")
    on, m_on, rec_on = build("")
    assert "nba_tries" not in off.stamps and "nba_tries" in on.stamps
    assert m_on == m_off and on.means.row == off.means.row
    assert on.home_names == off.home_names
    i = list(on.home_names).index("DEN a one")
    assert on.home_roster.mu["points"][i] > off.home_roster.mu["points"][i]
    others = [j for j in range(len(on.home_names)) if j != i]
    assert [rec_on["base"]["home"]["mu"]["rebounds"][j] for j in others] == [rec_off["base"]["home"]["mu"]["rebounds"][j] for j in others]


def test_the_board_keeps_its_means_when_the_second_set_fails(build, monkeypatch):  # noqa: F811
    def boom(*_a):
        raise KeyError("box")
    monkeypatch.setattr(V2, "NBAEnginePropsV2", boom)
    monkeypatch.delenv(SHOTS.SWITCH, raising=False)
    _, _, rec_off = build("")
    monkeypatch.setenv(SHOTS.SWITCH, "on")
    on, _, rec_on = build("")
    assert rec_on["base"] == rec_off["base"] and "not applied, means unchanged (KeyError" in on.stamps["nba_tries"][0]
