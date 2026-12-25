"""W178.3: player value times absence, and the roster rule (GG-2181)."""
import json
from datetime import date, timedelta

import numpy as np

from prediction_market_bot.nba_engine import player_value as PV
from prediction_market_bot.nba_engine import who_plays as WP
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F

VALUES = {"as_of": "2026-06-13", "pace": 100.0, "replacement": {"o": -0.3, "d": 0.0},
          "weights": {"margin": [0.6, -0.6], "total": [0.0, 0.0]},
          "players": {WP.norm_name("Star Man"): {"o": 4.0, "d": 1.5}, WP.norm_name("Role Man"): {"o": -0.2, "d": 0.0}}}


def _out(name, side):
    other = "away" if side == "home" else "home"
    return {"who_out": {side: [{"name": name, "minutes": 32.0, "status": "Out"}], other: []}}


def _shift(inputs, game_date="2026-11-10", values=VALUES):
    return PV.shift("BOS", "LAL", game_date, None, inputs, values=values)


def test_a_star_moves_the_margin_more_than_a_role_player_with_the_same_minutes():
    star, role = _shift(_out("Star Man", "home")), _shift(_out("Role Man", "home"))
    assert star["margin"] < role["margin"]                       # home loses more without the star
    assert _shift(_out("Star Man", "away"))["margin"] > 0
    assert star["total"] == 0.0                                  # the total weights are not used (they failed)


def test_zero_with_a_reason_when_it_cannot_know():
    for got in (_shift({}), _shift(_out("Star Man", "home"), game_date="2026-03-01"),
                _shift(_out("Star Man", "home"), values={"as_of": "2026-06-13"})):
        assert got["margin"] == 0.0 and got["total"] == 0.0 and got["why"]


def test_committed_values_file_reads_and_prices():
    v = PV.load_values()
    assert v["players"] and v["passed_pass_rule"] is False
    assert abs(PV.shift("LAC", "SAS", "2026-11-10", None, _out("Kawhi Leonard", "home"))["margin"]) > 0


def _rows():
    """2025-26 shape of GG-2181: Harden leaves LAC for CLE; Davis stops playing for DAL."""
    pl = {}
    day = lambda i: (date(2026, 1, 1) + timedelta(days=2 * i)).isoformat()

    def play(team, name, games, mins=30.0):
        pl[(team, name)] = [(day(i), dict(name=name, min=mins, points=20.0, rebounds=5.0, assists=5.0, threes=2.0)) for i in games]
    play("LAC", "James Harden", range(0, 8), 35.0)
    play("CLE", "James Harden", range(9, 20), 35.0)
    play("DAL", "Anthony Davis", range(0, 8), 34.0)
    for team in ("LAC", "DAL"):
        for k in range(11):
            play(team, f"Mate {team}{k}", range(0, 20), 30.0 - k)
    return pl, day(20)


def _names(fc, team, before):
    return [n for _, n, _ in fc.roster(team, before)]


def test_roster_rule_off_keeps_them_on_drops_them(monkeypatch):
    pl, before = _rows()
    monkeypatch.delenv(WP.ROSTER_SWITCH, raising=False)
    fc = WP.roster_rule(F.NBAEngineProps({}, pl, {}))
    assert "James Harden" in _names(fc, "LAC", before) and "Anthony Davis" in _names(fc, "DAL", before)
    monkeypatch.setenv(WP.ROSTER_SWITCH, "on")
    fc = WP.roster_rule(F.NBAEngineProps({}, pl, {}))
    lac, dal = _names(fc, "LAC", before), _names(fc, "DAL", before)
    assert "James Harden" not in lac and "Anthony Davis" not in dal
    assert len(lac) == len(dal) == F.ROTATION                    # the next man moves up
    assert "James Harden" in _names(fc, "CLE", before)
    assert fc.pl is pl and ("LAC", "James Harden") in pl         # history untouched
