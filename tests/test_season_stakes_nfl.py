"""W178.6: states, starters and the draws hook."""
from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import datetime, timezone

import numpy as np

from prediction_market_bot.nfl_engine import season_stakes_nfl as SS
from prediction_market_bot.nfl_engine.player_layer import _name_key

KICKOFF = datetime(2027, 1, 10, 17, tzinfo=timezone.utc)


def _conference_round_robin():
    """Every pair inside a conference plays once; the team listed first in CONFS always wins."""
    return [(a, b, 1.0) for teams in SS.CONFS.values() for i, a in enumerate(teams) for b in teams[i + 1:]]


def test_finished_season_gives_one_bye_six_locked_and_the_rest_out():
    st = SS.states(_conference_round_robin(), [], 2024)
    for teams in SS.CONFS.values():
        got = [st[t] for t in teams]
        assert got.count("LOCKED_BYE") == 1 and st[teams[0]] == "LOCKED_BYE"
        assert got.count("LOCKED") == 6 and got.count("OUT") == 9
    assert sum(1 for s in SS.states(_conference_round_robin(), [], 2019).values() if s == "LOCKED_BYE") == 4


def test_split_games_reads_no_result_on_or_after_the_date_or_week():
    games = [{"home_team": "BUF", "away_team": "MIA", "home_score": 20, "away_score": 10, "gameday": d, "week": w}
             for d, w in (("2026-12-20", 15), ("2026-12-27", 16), ("2026-12-20", 17))]
    played, open_games = SS.split_games(games, "2026-12-22", 17)
    assert len(played) == 1 and len(open_games) == 2


def test_starters_use_earlier_weeks_only_and_one_current_quarterback():
    def row(week, pid, pos, pct):
        return {"week": week, "player": pid, "pfr_player_id": pid, "position": pos, "offense_pct": pct, "offense_snaps": pct * 60}
    rows = [row(w, "old_qb", "QB", 1.0) for w in range(1, 12)] + [row(w, "new_qb", "QB", 0.95) for w in (15, 16)]
    rows += [row(w, "wr", "WR", 0.9) for w in range(12, 17)] + [row(17, "later", "WR", 1.0)]
    assert {p["pid"] for p in SS.starters(rows, 17)} == {"new_qb", "wr"}


class _Roster:
    def __init__(self):
        self.by_key = {("BUF", "BUF"): [{"name": "Josh Allen", "pid": "q1", "rates": {"RSHYDS": 30.0}}, {"name": "Other Guy", "pid": "w1", "rates": {"RSHYDS": 10.0}}]}


def test_full_share_player_is_unchanged_and_input_is_not_modified():
    r = _Roster()
    new = SS.scale_roster(r, {("BUF", _name_key("Josh Allen")): 0.5, ("BUF", _name_key("Other Guy")): 1.0})
    a, b = new.by_key[("BUF", "BUF")]
    assert a["rates"]["RSHYDS"] == 15.0
    assert b is r.by_key[("BUF", "BUF")][1]
    assert r.by_key[("BUF", "BUF")][0]["rates"]["RSHYDS"] == 30.0


def _doc(tmp_path, results_before):
    teams = {t: {"state_probs": {"ALIVE": 1.0}, "players": []} for t in ("BUF", "JAX")}
    teams["BUF"]["players"] = [{"name": "Josh Allen", "pos": "QB", "expected": 0.6, "if_plays": 0.8}]
    doc = {"results_before": results_before, "weeks": {"18": {"first_day": "2027-01-10", "last_day": "2027-01-10", "teams": teams}}}
    (tmp_path / "stakes_2026.json").write_text(json.dumps(doc))


def test_hook_is_off_by_default_then_uses_share_if_he_plays(tmp_path, monkeypatch):
    _doc(tmp_path, "2027-01-05")
    r = _Roster()
    monkeypatch.delenv(SS.STAKES_FLAG, raising=False)
    assert SS.apply_weekly(r, KICKOFF, "BUF", "JAC", folder=tmp_path) == (r, {})
    monkeypatch.setenv(SS.STAKES_FLAG, "1")
    new, stamps = SS.apply_weekly(r, KICKOFF, "BUF", "JAC", folder=tmp_path)
    assert new.by_key[("BUF", "BUF")][0]["rates"]["RSHYDS"] == 24.0
    assert stamps["season_stakes"].startswith("w18;") and stamps["season_stakes_qb"] == "home:q1=0.8"


def test_hook_refuses_an_old_table(tmp_path, monkeypatch):
    monkeypatch.setenv(SS.STAKES_FLAG, "1")
    _doc(tmp_path, "2026-12-22")
    r = _Roster()
    new, stamps = SS.apply_weekly(r, KICKOFF, "BUF", "JAC", folder=tmp_path)
    assert new is r and "old" in stamps["season_stakes"]


def test_committed_snap_table_and_unmeasured_week():
    table = SS.load_snap_table()
    sit_locked, ratio_locked = SS.snap_factor(table, "last", "LOCKED", "QB")
    assert sit_locked > SS.snap_factor(table, "last", "ALIVE", "QB")[0] and ratio_locked < 1.0
    assert SS.snap_factor(table, "penultimate", "LOCKED", "QB") == SS.snap_factor(table, "penultimate", "ALL", "QB")
    games = [{"season": 2026, "week": w, "gameday": d, "home_team": "BUF", "away_team": "MIA", "home_score": None, "away_score": None}
             for w, d in ((10, "2026-11-15"), (18, "2027-01-10"))]
    assert SS.stakes("BUF", "2026-11-01", games, table)["state"] is None


@dataclass(frozen=True)
class _Draws:
    players: dict
    inputs_stamp: dict


def test_passing_thinned_only_for_the_stamped_quarterback():
    base = {"PASSATT": 35, "PASSCOMP": 23, "PASSYDS": 250, "PASSTDS": 2, "PASSINT": 1}
    players = {(side, pid, stat): np.full(4000, v, np.int32) for side, pid in (("home", "q1"), ("away", "q2")) for stat, v in base.items()}
    d = _Draws(players, {})
    assert SS.scale_passing(d) is d
    new = SS.scale_passing(_Draws(players, {"season_stakes_qb": "home:q1=0.8"}))
    for stat, v in base.items():
        assert abs(new.players[("home", "q1", stat)].mean() / v - 0.8) < 0.03
        assert new.players[("away", "q2", stat)] is players[("away", "q2", stat)]
    assert (new.players[("home", "q1", "PASSCOMP")] <= new.players[("home", "q1", "PASSATT")]).all()
