"""W180.1: one answer for tonight's minutes, player worth, and the v2 prop arithmetic. Both switches ship without weight."""
import json
import math
from pathlib import Path

import numpy as np

from prediction_market_bot.nba_engine import player_credit as PC
from prediction_market_bot.nba_engine import props_v2 as PV

ROOT = Path(__file__).resolve().parents[1]
TEAM = [{"a": 34, "b": 32, "c": 30, "d": 28, "e": 26, "f": 22, "g": 20, "h": 18}] * 6
RATES = {"Out": 0.0, "Questionable": 0.5}


def _tonight(official):
    return PC.tonight_minutes(TEAM, {}, official, {}, RATES)


def test_out_player_gets_no_minutes_and_teammates_get_more():
    base, out = _tonight({}), _tonight({"a": "Out"})
    assert out["a"]["p"] == 0.0 and out["a"]["exp_min"] == 0.0
    assert out["b"]["min_if"] > base["b"]["min_if"]
    assert math.isclose(sum(r["share"] for r in out.values()), 1.0)


def test_traded_player_leaves_one_team_and_arrives_with_history():
    gone = PC.tonight_minutes(TEAM, {}, {}, {}, RATES, gone={"a"})
    assert "a" not in gone
    new = PC.tonight_minutes(TEAM, {}, {}, {}, RATES, arrived={"z": [33.0] * 20})
    assert new["z"]["exp_min"] > 20


def test_worth_moves_with_the_player_and_survives_save(tmp_path):
    w = PC.Worth(lam=1.0, decay=1.0, carry=0.5)
    for _ in range(20):
        w.add({"star": 36, "x": 24}, {"y": 36, "z": 24}, 8.0)
    assert w.value("star") > 0 > w.value("y") and w.value("nobody") == 0.0
    assert w.side({"star": 0.2}) > 0
    w.save(tmp_path / "w.npz")
    again = PC.Worth.load(tmp_path / "w.npz")
    assert math.isclose(again.value("star"), w.value("star"), rel_tol=1e-4)


def test_credit_is_silent_without_a_report_or_lineup():
    got = PC.shift("NOP", "OKC", "2026-12-23", None, {})
    assert got["margin"] == 0.0 and got["total"] == 0.0 and got["why"]


def test_committed_weight_is_zero():
    w = json.loads((ROOT / "data" / "reference" / "season_shift_weights.json").read_text())
    assert w["weights"]["margin"]["credit"] == 0.0 and w["weights"]["total"]["credit"] == 0.0


def test_props_v2_is_off_by_default(monkeypatch):
    monkeypatch.delenv(PV.SWITCH, raising=False)
    assert PV.enabled() is False
    monkeypatch.setenv(PV.SWITCH, "on")
    assert PV.enabled() is True


def test_line_prices_fall_with_the_line_and_minutes_doubt_widens():
    ps = [PV.at_least(18.0, 10.0, n) for n in (10, 15, 20, 25)]
    assert ps == sorted(ps, reverse=True) and 0 < ps[-1] < ps[0] < 1
    assert PV.size(10.0, 8.0, 24.0) < PV.size(10.0, 2.0, 24.0) < 10.0


def test_missing_star_needs_out_usage_and_a_recent_game():
    team = {"s": {"p": 0.0}, "bench": {"p": 0.0}, "old": {"p": 0.0}}
    used = {"s": (28.0, 33.0), "bench": (15.0, 12.0), "old": (30.0, 34.0)}
    assert PV.missing_stars(team, used, recent={"s", "bench"}) == {"s"}


def test_no_star_means_the_minutes_are_the_one_answer():
    base = _tonight({"a": "Out"})
    same = PV.minutes_without_stars(base, set())
    assert all(np.isclose(same[n], base[n]["min_if"]) for n in base)
