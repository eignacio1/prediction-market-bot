"""W177.6 shot matchup: the borrowing ladder, the means adjustment, and the switch (OFF is unchanged)."""
import collections

import pytest

from prediction_market_bot.nba_engine import shot_matchup as SM

ZONES = SM.ZONES


def _entry(role="G"):
    return {"role": role, "mix2": {"rim": 0.5, "paint": 0.2, "midrange": 0.3}, "mix3": {"corner3": 0.3, "above_break3": 0.7},
            "make": {"rim": 0.65, "paint": 0.42, "midrange": 0.42, "corner3": 0.38, "above_break3": 0.35}}


def _defence(make=0.0, freq=1.0):
    return {"make": {z: {r: make for r in SM.ROLES} for z in ZONES}, "freq": {z: {r: freq for r in SM.ROLES} for z in ZONES}}


def _table(make=0.05):
    return {"as_of": "2026-06-01", "weights": {"points": 1.0, "threes": 1.0, "rebounds": 1.0},
            "players": {SM.norm_name(n): _entry() for n in ("Al Guard", "Bo Guard")},
            "defences": {"NOP": _defence(make)}, "rebound_factor": {"NOP": 1.10}}


MU = {"points": [20.0, 10.0, 6.0], "threes": [2.0, 1.0, 0.5], "rebounds": [5.0, 4.0, 3.0], "assists": [4.0, 3.0, 2.0]}
NAMES = ["Al Guard", "Bo Guard", "New Rookie"]


def test_ladder_shares_sum_to_one_and_thin_question_borrows():
    r = SM.ladder([("league", 400, 1000, 0.0), ("type", 45, 100, 0.0), ("player", 3, 4, 0.0)], k=200)
    assert sum(r["parts"].values()) == pytest.approx(1.0)
    assert r["own_n"] == 4 and r["borrowed"] > 0.9
    assert r["lo"] < r["value"] < r["hi"]


def test_ladder_with_no_attempts_is_the_parent_plus_shift():
    r = SM.ladder([("league", 400, 1000, 0.0), ("situation", 0, 0, -0.02)], k=200)
    assert r["value"] == pytest.approx(0.38) and r["borrowed"] == pytest.approx(1.0) and r["own_rate"] is None


def test_average_defence_moves_nothing_in_points_or_threes():
    d = SM.delta(_entry(), _defence(), 10, 6)
    assert d["points"] == pytest.approx(0.0) and d["threes"] == pytest.approx(0.0)


def test_apply_keeps_team_points_and_gives_reasons():
    out, why = SM.apply(_table(), MU, NAMES, "NOP", [(10, 6), (2, 1), (3, 1)])
    assert sum(out["points"]) == pytest.approx(sum(MU["points"]))
    assert out["points"][0] / out["points"][2] > MU["points"][0] / MU["points"][2]     # history beats no history
    assert out["threes"][0] > MU["threes"][0] and out["threes"][2] == MU["threes"][2]
    assert out["rebounds"][0] == pytest.approx(5.5)
    assert out["assists"] == MU["assists"]
    assert "vs NOP" in why["Al Guard"] and "no shooting history" in why["New Rookie"]


def test_apply_unknown_opponent_returns_mu_itself():
    out, why = SM.apply(_table(), MU, NAMES, "XXX", [(10, 6)] * 3)
    assert out is MU and why == {}


def test_parse_fg_attempts_and_prior():
    raw = {"g": {"date": "2026-11-01", "box": {"players": [{"team": {"abbreviation": "GS"}, "statistics": [{
        "keys": ["minutes", "fieldGoalsMade-fieldGoalsAttempted", "threePointFieldGoalsMade-threePointFieldGoalsAttempted"],
        "athletes": [{"athlete": {"displayName": "Al Guard"}, "stats": ["30", "8-18", "3-7"]},
                     {"athlete": {"displayName": "Sat Out"}, "didNotPlay": True, "stats": []}]}]}]}}}
    att = SM.parse_fg_attempts(raw, {"GS": "GSW"}.__getitem__)
    assert att == {("GSW", "Al Guard"): [("2026-11-01", 11.0, 7.0)]}
    assert SM.prior_attempts(att, "GSW", "Al Guard", "2026-11-02") == (11.0, 7.0)
    assert SM.prior_attempts(att, "GSW", "Al Guard", "2026-11-01") is None


# ------------------------------------------------------------------ the switch, through the C2 forecaster

TICKER = "KXNBAPTS-26NOV09NOPGSW-NOPDQUEENA22-10"


def _fg_store():
    from tests.test_nba_engine_props_shadow import _store
    raw = _store()
    for g in raw.values():
        for t in g["box"]["players"]:
            s = t["statistics"][0]
            s["keys"] = s["keys"] + ["fieldGoalsMade-fieldGoalsAttempted"]
            for a in s["athletes"]:
                a["stats"] = a["stats"] + ["6-14"]
    return raw


def _fc():
    from datetime import datetime, timezone
    from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2
    from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F
    raw = _fg_store()
    games, pl = F.parse_box(raw)
    tips = {("2026-11-09", frozenset(("NOP", "GSW"))): datetime(2026, 11, 9, 23, tzinfo=timezone.utc)}
    return C2, C2.NBAEnginePropsC2(games, pl, tips, lambda p, t: set(), C2.parse_attempts(raw)), datetime(2026, 11, 9, 12, tzinfo=timezone.utc)


def _on_table():
    names = [f"Dud{c} Queen{c}" for c in "ABCDEFGH"]
    entry = {n: _entry() for n in (SM.norm_name(x) for x in names)}
    entry[SM.norm_name(names[0])]["mix2"] = {"rim": 0.9, "paint": 0.05, "midrange": 0.05}
    d = _defence()
    d["make"]["rim"] = {r: 0.10 for r in SM.ROLES}
    return {"as_of": "2026-06-01", "weights": {"points": 1.0, "threes": 1.0, "rebounds": 1.0}, "players": entry,
            "defences": {"GSW": d}, "rebound_factor": {"GSW": 1.10}}


def test_switch_off_never_reads_the_table(monkeypatch):
    monkeypatch.delenv(SM.SWITCH, raising=False)
    C2, fc, now = _fc()
    monkeypatch.setattr(C2, "shot_table", lambda: pytest.fail("table read with the switch off"))
    f = fc.forecast(TICKER, now)
    assert f.model_id == C2.MODEL_ID and f.model_sha256 == C2.MODEL_SHA256 and f.reasons is None
    assert C2.means_sha256() == C2.MODEL_SHA256


def test_switch_on_moves_means_with_new_version_and_reason(monkeypatch):
    monkeypatch.delenv(SM.SWITCH, raising=False)
    C2, fc, now = _fc()
    _, off = fc.team_means("NOP", "2026-11-09", {"home": "GSW", "away": "NOP"}, now)
    off_row = fc.forecast(TICKER, now)
    monkeypatch.setenv(SM.SWITCH, "1")
    monkeypatch.setattr(C2, "shot_table", lambda: (_on_table(), "t" * 64))
    C2, fc, now = _fc()
    ros, on = fc.team_means("NOP", "2026-11-09", {"home": "GSW", "away": "NOP"}, now)
    assert set(on) == set(off) and len(on["points"]) == len(ros)
    assert on["points"] != off["points"] and sum(on["points"]) == pytest.approx(sum(off["points"]))
    assert on["rebounds"] == pytest.approx([1.10 * v for v in off["rebounds"]])
    row = fc.forecast(TICKER, now)
    assert row.model_id == C2.SHOT_MODEL_ID and row.model_sha256 == C2.means_sha256() != C2.MODEL_SHA256
    assert row.feature_row_sha256 != off_row.feature_row_sha256
    assert row.reasons and "vs GSW" in row.reasons[0]


def test_switch_is_classified():
    from prediction_market_bot.decision_trees import logging_switches as L
    assert SM.SWITCH in L.LOGGING_KEYS
