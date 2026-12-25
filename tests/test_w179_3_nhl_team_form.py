"""W179.3: NHL form and who is out move the board only with PM_NHL_TEAM_FORM on; the live module matches the study's arithmetic."""
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from prediction_market_bot.board_draws import box_sources as BS
from prediction_market_bot.nhl_engine import board_draws_v1 as B
from prediction_market_bot.nhl_engine import team_form_nhl as T
from prediction_market_bot.nhl_engine import who_plays_nhl as W
from prediction_market_bot.nhl_engine.model import Fitted

ROOT = Path(__file__).resolve().parents[1]
STUDY = ROOT / "12_EXPLORATORY" / "nhl_who_plays"
AS_OF = datetime(2026, 12, 27, 20, tzinfo=timezone.utc)
FIT = Fitted(coef=np.array([np.log(3.0), 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]), k=float("inf"), p_home_ot=0.52, tie_odds=1.4)
ROW = pd.DataFrame([{"x_h": 0.0, "x_a": 0.0}])
FORM = {"margin": 0.4, "total": -0.1, "why": "ok", "parts": {}}
STAR = dict(sh5=0.75, shpp=0.1, off5=0.3, def5=-0.1, offpp=0.5, fin=0.05, rep_off=0.0, rep_dfn=0.0)


def _draws(**kw):
    return B.emit_game_draws(FIT, ROW, game_id="g", as_of=AS_OF, features_as_of=AS_OF, n=20000, seed=1, rates=(3.2, 3.0), **kw)


def test_switch_off_draws_are_identical_and_box_adds_nothing(monkeypatch):
    monkeypatch.delenv(T.SWITCH, raising=False)
    monkeypatch.delenv(W.SWITCH, raising=False)
    a, b = _draws(), _draws(team_form=FORM)
    assert np.array_equal(a.home, b.home) and np.array_equal(a.away, b.away) and a.inputs_stamp == b.inputs_stamp
    assert BS.NhlBoxSource._team_form(None, 2026, "COL", "VGK", "2026-12-27", AS_OF) == {}   # nothing is read while off


def test_switch_on_moves_margin_and_total_and_replaces_the_older_shift(monkeypatch):
    monkeypatch.setenv(T.SWITCH, "on")
    monkeypatch.setenv(W.SWITCH, "on")
    base = _draws()
    on = _draws(team_form=FORM, who_out={"home": -0.3, "away": -0.3, "out": {}, "counts": {}, "why": "ok"})
    assert "who_plays" not in on.inputs_stamp and on.inputs_stamp["team_form"]["margin"] == 0.4
    assert (on.home - on.away).mean() - (base.home - base.away).mean() == pytest.approx(0.36, abs=0.08)
    assert (on.home + on.away).mean() < (base.home + base.away).mean()


def test_expected_margin_is_the_studys():
    sys.path.insert(0, str(STUDY))
    from yardstick import price
    for args in ((3.2, 3.0, float("inf"), 0.52, 1.4), (3.9, 2.4, 40.0, 0.5, 1.1)):
        assert T.expected_margin(*args) == pytest.approx(price(*args)[2], abs=1e-9)


def _results():
    return [dict(game_id=g, date=f"2026-12-{g:02d}", home="COL", away="VGK", res=2.0, luck=1.0) for g in range(1, 21)]


def test_form_reads_earlier_dates_only_and_trusts_luck_less():
    f = T.form_values(_results(), "2026-12-05")
    assert f["COL"] == pytest.approx(4 * (2.0 - 0.75) / 29) and f["VGK"] == pytest.approx(-f["COL"])
    late = T.shift("COL", "VGK", "2026-12-30", datetime(2026, 12, 5, 12, tzinfo=timezone.utc), {"results": _results()})
    assert late["parts"]["form_margin"] == pytest.approx(T.LIVE["form"] * 2 * f["COL"])     # as_of cuts before the game date


def test_absent_star_costs_his_team_goals_and_is_capped():
    full = {"COL": {1: 1200.0, 4: 900.0}, "VGK": {5: 900.0}}
    _, teams, last = W.walk([(g, t, dict(full[t])) for g in range(1, 6) for t in ("COL", "VGK")], {1: STAR}, T.LIVE["skater_cap"])
    rows = [dict(team=t, player=p, status="Out", snapshot_at_utc="2026-12-27T18:30:00Z")
            for t, p in (("Colorado Avalanche", "Nathan MacKinnon"), ("Vegas Golden Knights", "Nobody Known"))]
    inputs = dict(results=[], injuries=rows, teams=teams, last_team=last, values={1: STAR},
                  names={1: ("nathan mackinnon", "C"), 4: ("healthy avalanche", "C"), 5: ("healthy knight", "C")})
    s = T.shift("COL", "VGK", "2026-12-27", AS_OF, inputs)
    cap = T.LIVE["skater_cap"] * max(T.LIVE["abs_margin"], T.LIVE["abs_total"])
    assert -cap <= s["margin"] < 0 and s["why"].startswith("form: no games")


def test_shift_never_raises_and_for_game_is_none_when_off(monkeypatch):
    assert T.shift("COL", "VGK", "2026-12-27", AS_OF, {"results": [{"bad": 1}]})["why"].startswith("input error")
    monkeypatch.delenv(T.SWITCH, raising=False)
    assert T.for_game(None, 2026, "COL", "VGK", "2026-12-27", AS_OF) is None
    monkeypatch.setenv(T.SWITCH, "on")
    assert T.for_game(None, 2026, "COL", "VGK", "2026-12-27", AS_OF)["why"].startswith("input missing")


def test_study_values_cover_the_running_season():
    assert len(W.load_values(2026)) > 500
