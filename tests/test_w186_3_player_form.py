"""W186.3, PM_NBA_SETTLED_FORM: a settled player's downward form counts for nothing and his missing minutes mostly come back; the
game draws the minutes the prop is priced on. Off is the price and the board as they were; the game's margin and total never move."""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))                              # the fixtures below are other test files

from prediction_market_bot.nba_engine import player_form as FORM
from prediction_market_bot.nba_engine import shot_volume as SHOTS
from prediction_market_bot.nba_engine import who_plays as WP
from prediction_market_bot.pregame_shadow import nba_engine_props_v2_forecaster as V2
from test_w178_4_season_shifts import build  # noqa: F401 - the one-game _who_plays harness
from test_w181_1_every_quote import AS_OF, DEN, UTA, _live, _side, _ticker
from test_w184_4_shot_volume import _V2

STAR, ROLE = _ticker("DENNJOKIC15"), _ticker("DENJMURRAY15")


def _cold_box():
    """Ten DEN at UTA games. Jokic takes a star's shots; his last three games are shorter with fewer of them."""
    raw = {}
    for g in range(10):
        den = _side("DEN", DEN)
        stats = den["statistics"][0]["athletes"][0]["stats"]
        stats[0], stats[1] = ("36", "14-38") if g < 7 else ("28", "8-22")
        raw[str(g)] = dict(date=f"2026-12-{g + 10}", box=dict(players=[den, _side("UTA", UTA)]), hdr=["DEN:away:110", "UTA:home:105"])
    return raw


def _priced(monkeypatch, form, tries="on"):
    monkeypatch.setenv(SHOTS.SWITCH, tries)
    monkeypatch.setenv(FORM.SWITCH, form)
    live = _live(_cold_box(), official={})
    return live, {t: live.explain(t, AS_OF) for t in (STAR, ROLE)}


def test_needs_its_own_switch_and_the_tries_switch(monkeypatch):
    monkeypatch.delenv(FORM.SWITCH, raising=False)
    monkeypatch.setenv(SHOTS.SWITCH, "on")
    assert FORM.enabled() is False
    monkeypatch.setenv(FORM.SWITCH, "on")
    assert FORM.enabled() is True
    monkeypatch.setenv(SHOTS.SWITCH, "")
    assert FORM.enabled() is False


def test_off_leaves_every_price_and_note(monkeypatch):
    monkeypatch.delenv(FORM.SWITCH, raising=False)
    monkeypatch.setenv(SHOTS.SWITCH, "on")
    unset = _live(_cold_box(), official={})
    before = {t: unset.explain(t, AS_OF) for t in (STAR, ROLE)}
    off, after = _priced(monkeypatch, "off")
    assert after == before and off.sha == unset.sha and off.parts == {} and off.row_note(STAR) == {}
    plain, rows = _priced(monkeypatch, "on", tries="")
    assert all("form_parts" not in x for x in rows.values()) and plain.parts == {}


def test_on_moves_the_settled_player_only(monkeypatch):
    monkeypatch.setitem(SHOTS.COEF, "points", {"k": 0, "a": 0.5, "b": 0.5})
    off_live, off = _priced(monkeypatch, "")
    on_live, on = _priced(monkeypatch, "on")
    season = on_live.season("2027-01-10")
    assert FORM.settled(season, "nikola jokic") and not FORM.settled(season, "jamal murray")
    assert off[STAR]["tries"] < 1.0                                        # cold: the old rule marked him down
    assert on[STAR]["tries"] == pytest.approx(1.0) and on[STAR]["mean"] > off[STAR]["mean"]
    season_minutes = (7 * 36 + 3 * 28) / 10
    asked = off[STAR]["minutes"]
    assert on[STAR]["minutes"] == pytest.approx(asked + FORM.BACK * max(season_minutes - asked, 0.0))
    assert on_live.sha != off_live.sha and on_live.row_note(STAR)["form_parts"]["settled"] is True
    assert on[ROLE]["mean"] == off[ROLE]["mean"] and on[ROLE]["minutes"] == off[ROLE]["minutes"]
    assert on[ROLE]["form_parts"]["settled"] is False
    base_off = off_live.base_means("DEN", "UTA", "2027-01-10", ["Nikola Jokić", "Jamal Murray"])
    monkeypatch.setenv(FORM.SWITCH, "on")
    base_on = on_live.base_means("DEN", "UTA", "2027-01-10", ["Nikola Jokić", "Jamal Murray"])
    monkeypatch.setenv(FORM.SWITCH, "")
    base_off = off_live.base_means("DEN", "UTA", "2027-01-10", ["Nikola Jokić", "Jamal Murray"])
    assert base_on["jamal murray"] == base_off["jamal murray"]
    assert base_on["nikola jokic"][1]["points"] > base_off["nikola jokic"][1]["points"]


def test_a_move_up_is_kept(monkeypatch):
    season = _priced(monkeypatch, "on")[0].season("2027-01-10")
    coef = {"points": {"k": 0, "a": -0.5, "b": -0.5}}                      # the sign flipped: the same history is now a move up
    args = ("nikola jokic", "points", "DEN", "UTA", "2027-01-10")
    assert season.factor(*args, coef=coef, up_only=True) == season.factor(*args, coef=coef) > 1.0


def test_the_board_draws_one_set_of_minutes_and_keeps_the_game(build, monkeypatch):  # noqa: F811
    monkeypatch.setattr(V2, "NBAEnginePropsV2", _V2)
    monkeypatch.setenv(SHOTS.SWITCH, "on")
    seen = []
    real = WP.compose
    monkeypatch.setattr(WP, "compose", lambda *a, **k: seen.append(real(*a, **k)) or seen[-1])
    monkeypatch.delenv(FORM.SWITCH, raising=False)
    off, m_off, rec_off = build("")
    monkeypatch.setenv(FORM.SWITCH, "on")
    on, m_on, rec_on = build("")
    assert "one_minutes" not in rec_off and rec_on["one_minutes"] is True
    assert [c[1].joint.blow_center for c in seen] == [False, True]
    assert m_on == m_off and on.means.row == off.means.row
