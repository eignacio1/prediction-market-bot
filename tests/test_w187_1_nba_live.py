"""W187.1: the centred blowout trim on its own switch (PM_NBA_TRIM_CENTRE), the minutes a row carries, and the stated tie tolerance
for a prop's side (PM_PROP_TIE_TOL, GG-2212). Every switch off is the board as it was."""
from __future__ import annotations

import json
import sys
from dataclasses import replace
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))

from prediction_market_bot.board_draws import box_sources as BS
from prediction_market_bot.board_draws import challenger as C
from prediction_market_bot.nba_engine import joint as J
from prediction_market_bot.nba_engine import player_form as FORM
from prediction_market_bot.nba_engine import shot_volume as SHOTS
from prediction_market_bot.nba_engine import who_plays as WP
from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2
from test_w178_4_season_shifts import build  # noqa: F401 - the one-game _who_plays harness
from test_w184_4_shot_volume import _V2


def test_the_trim_switch_stands_alone(monkeypatch):
    monkeypatch.delenv(SHOTS.SWITCH, raising=False)
    monkeypatch.delenv(J.TRIM_SWITCH, raising=False)
    assert J.trim_centred() is False
    monkeypatch.setenv(J.TRIM_SWITCH, "on")
    assert J.trim_centred() is True and FORM.enabled() is False


def test_off_is_as_it_was_and_on_reaches_the_late_pass(build, monkeypatch):  # noqa: F811
    monkeypatch.setattr(V2, "NBAEnginePropsV2", _V2)
    seen = []
    real = WP.compose
    monkeypatch.setattr(WP, "compose", lambda *a, **k: seen.append(real(*a, **k)) or seen[-1])
    monkeypatch.delenv(FORM.SWITCH, raising=False)
    monkeypatch.delenv(J.TRIM_SWITCH, raising=False)
    off, m_off, rec_off = build("")
    monkeypatch.setenv(J.TRIM_SWITCH, "on")
    on, m_on, rec_on = build("")
    assert "one_minutes" not in rec_off and rec_on["one_minutes"] is True
    assert [c[1].joint.blow_center for c in seen] == [False, True]
    assert m_on == m_off and on.means.row == off.means.row
    monkeypatch.delenv(J.TRIM_SWITCH)                     # the evening pass composes from the morning's saved record, as json
    saved = json.loads(json.dumps(rec_on))
    now = datetime.fromisoformat(saved["tip"]) - timedelta(hours=1)
    late = real(saved, WP.load_prior(), BS.tonight_news(saved, None, now), now, WP.load_share_table())
    assert late[1].joint.blow_center is True


def test_centred_draw_keeps_each_players_average_minutes():
    mpg = np.array([36.0, 34.0, 32.0, 28.0, 26.0, 20.0, 16.0, 14.0, 12.0, 10.0])
    ros = J.JointRoster(players=tuple("abcdefghij"), team_mean_pts=112.0, mpg=mpg, mu={"points": mpg * 0.45, "rebounds": mpg * 0.18, "assists": mpg * 0.1, "threes": mpg * 0.05})
    margin = np.random.default_rng(1).normal(0.0, 13.5, 20000)
    base = J.params_for("base")
    drawn = {}
    for name, p in (("today", base), ("centred", replace(base, blow_center=True))):
        d = J.simulate_team(np.full(20000, 112), np.abs(margin), ros, np.random.default_rng(2), p)
        drawn[name] = d.minutes.mean(axis=0)
    assert drawn["today"][0] < mpg[0] - 1.0
    assert abs(drawn["centred"][0] - mpg[0]) < abs(drawn["today"][0] - mpg[0]) / 3


def test_the_three_floor_switch_stands_alone(monkeypatch):
    monkeypatch.delenv(J.FLOOR_SWITCH, raising=False)
    monkeypatch.delenv(J.TRIM_SWITCH, raising=False)
    assert not J.three_floor_on()
    monkeypatch.setenv(J.FLOOR_SWITCH, "on")
    assert J.three_floor_on() and not J.trim_centred()


def test_the_minutes_stamp_is_keyed_by_side_and_player():
    class D:
        minutes = np.array([[30.0, 10.0], [34.0, 12.0]])

    class R:
        mpg = [33.0, 11.0]

    got = json.loads(J.minutes_stamp({"home": (["Nikola Jokić", "Jamal Murray"], R, D)}))
    assert len(got) == 2 and all(k.startswith("home:") and " @ " not in k for k in got)
    assert sorted(got.values()) == [[11.0, 11.0], [33.0, 32.0]]


def test_a_tie_is_a_tie_only_with_the_switch(monkeypatch):
    noisy = 0.42 + 1e-12
    monkeypatch.delenv(C.TIE_SWITCH, raising=False)
    assert C._same(noisy, 0.42) is False and C._same(0.42, 0.42) is True
    monkeypatch.setenv(C.TIE_SWITCH, "on")
    assert C._same(noisy, 0.42) is True and C._same(0.43, 0.42) is False


def test_slim_box_gives_every_reader_the_same_answer():
    """The trimmed box.json and the whole one parse to the same games, player rows and attempts; the dropped fields are read by no one."""
    import json
    from prediction_market_bot.board_draws.box_sources import slim_box
    from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2, nba_engine_props_forecaster as F
    keys = ["minutes", "points", "rebounds", "assists", "fieldGoalsMade-fieldGoalsAttempted",
            "threePointFieldGoalsMade-threePointFieldGoalsAttempted", "freeThrowsMade-freeThrowsAttempted", "turnovers",
            "offensiveRebounds"]

    def man(name, stats, **extra):
        return {"athlete": {"displayName": name, "headshot": {"href": "x" * 40}, "position": {"abbreviation": "G", "name": "Guard"}},
                "stats": stats, "starter": True, "didNotPlay": False, "ejected": False, **extra}

    def team(code, names):
        return {"team": {"abbreviation": code, "color": "000"}, "displayOrder": 1, "statistics": [
            {"keys": keys, "labels": keys, "athletes": [man(n, ["30", "20", "5", "4", "8-15", "2-6", "2-2", "1", "1"]) for n in names]
             + [man("Sat Out", [], didNotPlay=True)]}]}

    raw = {"1": {"date": "2026-12-01", "hdr": ["DEN:home:110", "MIN:away:101"],
                 "box": {"players": [team("DEN", ["A One", "B Two"]), team("MIN", ["C Three"])], "teams": [{"team": {}}]}}}
    slim = slim_box(json.dumps(raw))
    assert F.parse_box(slim) == F.parse_box(raw)
    assert C2.parse_attempts(slim) == C2.parse_attempts(raw)
    assert "headshot" not in json.dumps(slim) and "teams" not in slim["1"]["box"]
    from prediction_market_bot.c1_signal_ingestion.nba_ingest import kalshi_code
    from prediction_market_bot.nba_engine import total_v2 as TV, who_plays as WP
    from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2
    assert V2.season_rows(slim) == V2.season_rows(raw)
    assert WP.usage(slim, "DEN", "2026-12-31", kalshi_code) == WP.usage(raw, "DEN", "2026-12-31", kalshi_code)
    assert TV.box_free_throws(slim, kalshi_code) == TV.box_free_throws(raw, kalshi_code)
