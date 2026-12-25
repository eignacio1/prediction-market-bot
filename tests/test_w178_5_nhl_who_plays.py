"""W178.5: who is out moves the NHL board only with the switch on; every unmatched injury row is counted."""
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from prediction_market_bot.nhl_engine import board_draws_v1 as B
from prediction_market_bot.nhl_engine import who_plays_nhl as W
from prediction_market_bot.nhl_engine.model import Fitted

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = ROOT / "12_EXPLORATORY" / "nhl_who_plays"
AS_OF = datetime(2026, 12, 27, 20, tzinfo=timezone.utc)
STAR = dict(sh5=0.75, shpp=0.1, off5=0.3, def5=-0.1, offpp=0.5, fin=0.05, rep_off=0.0, rep_dfn=0.0)
VALUES = {1: STAR, 2: STAR, 3: STAR}
NAMES = {1: ("nathan mackinnon", "C"), 2: ("cale makar", "D"), 3: ("jack eichel", "C"), 4: ("healthy avalanche", "C"), 5: ("healthy knight", "C")}


def _season():
    full = {"COL": {1: 1200.0, 2: 1500.0, 4: 900.0}, "VGK": {3: 1200.0, 5: 900.0}}
    games = [(g, t, dict(full[t])) for g in range(1, 6) for t in ("COL", "VGK")]
    _, teams, last = W.walk(games, VALUES)
    return teams, last


def _who(rows, **kw):
    teams, last = _season()
    return W.who_plays("COL", "VGK", as_of=kw.pop("as_of", AS_OF), rows=rows, teams=teams, last_team=last, names=NAMES, values=VALUES, lam=(3.2, 3.0), **kw)


def _rows():
    """Made-up rows in Muse's nhl:injuries format (the terminal's sample file was gitignored and never reached the repo)."""
    rows = [("Colorado Avalanche", "Nathan MacKinnon", "Out"), ("Colorado Avalanche", "Cale Makar", "Day-to-day"),
            ("Vegas Golden Knights", "Jack Eichel", "Out"), ("Vegas Golden Knights", "Nobody Known", "Out"), ("Springfield Isotopes", "Homer Simpson", "Out")]
    return [dict(team=t, player=n, status=s, snapshot_at_utc="2026-12-27T18:30:00Z") for t, n, s in rows]


def test_sample_file_becomes_a_shift_and_unmatched_names_are_counted():
    r = _who(_rows())
    assert r["home"] < 0 and r["why"] == "ok"                     # MacKinnon out: fewer Colorado goals
    assert [n for n, _ in r["out"]["COL"]] == ["nathan mackinnon"]  # day-to-day Makar is not out
    assert r["counts"]["not_out"] == 1 and r["counts"]["unmatched_player"] == 1 and r["counts"]["unmatched_team"] == 1
    assert max(abs(r["home"]), abs(r["away"])) <= W.CAP


def test_team_with_no_rows_is_unknown_not_healthy():
    r = _who([x for x in _rows() if x["team"].startswith(("Col", "COL"))])
    assert r["why"] == "unknown: VGK" and "VGK" not in r["out"]


def test_rows_after_as_of_are_not_read():
    r = _who(_rows(), as_of=datetime(2026, 12, 27, 16, tzinfo=timezone.utc))
    assert r["counts"]["after_as_of"] == 5 and r["home"] == 0.0 and r["away"] == 0.0


def test_injury_reader_takes_the_latest_version(tmp_path):
    (tmp_path / "injuries-2026-12-27.jsonl").write_text('{"player": "Old"}\n')
    (tmp_path / "injuries-2026-12-27-v2.jsonl").write_text('{"player": "New"}\nnot json\n')
    assert [r["player"] for r in W.injury_rows("2026-12-27", tmp_path)] == ["New"]


def test_usual_absence_is_netted_out_and_only_missed_previous_game_counts():
    full, short = {1: 1200.0, 4: 900.0}, {4: 900.0}
    rows, _, _ = W.walk([(1, "COL", full), (2, "COL", short), (3, "COL", short), (4, "COL", short)], VALUES)
    assert rows[(2, "COL")]["miss_off"] == 0                      # first absence is not in the clean set
    assert rows[(3, "COL")]["x_off"] > rows[(4, "COL")]["x_off"] > 0


def test_every_club_name_maps():
    assert W.team_code("Utah Mammoth") == "UTA" and W.team_code("TB") == "TBL" and W.team_code("Montréal Canadiens") == "MTL"
    assert W.team_code("Canada") is None


def _draws(who):
    fit = Fitted(coef=np.array([np.log(3.0), 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]), k=float("inf"), p_home_ot=0.52, tie_odds=1.4)
    row = pd.DataFrame([{f"{c}_{s}": 0.0 for c in ("x",) for s in ("h", "a")}])
    return B.emit_game_draws(fit, row, game_id="g", as_of=AS_OF, features_as_of=AS_OF, n=2000, seed=1, rates=(3.2, 3.0), who_out=who)


def test_switch_off_is_identical_and_on_moves_the_rates(monkeypatch):
    who = {"home": -0.3, "away": 0.1, "out": {}, "counts": {}, "why": "ok"}
    monkeypatch.delenv(W.SWITCH, raising=False)
    off, none = _draws(who), _draws(None)
    assert np.array_equal(off.home, none.home) and "who_plays" not in off.inputs_stamp
    assert W.for_game("/nowhere", 2026, "COL", "VGK", "2026-12-27", AS_OF) is None
    monkeypatch.setenv(W.SWITCH, "on")
    on = _draws(who)
    assert on.inputs_stamp["rates"]["lam_h"] == 2.9 and on.inputs_stamp["rates"]["lam_a"] == 3.1
    assert on.home.mean() < none.home.mean() and on.inputs_stamp["who_plays"]["shift_h"] == -0.3
    assert W.for_game("/nowhere", 2026, "COL", "VGK", "2026-12-27", AS_OF)["why"].startswith("input missing")
