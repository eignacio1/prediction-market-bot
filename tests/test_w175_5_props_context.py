"""W175.5 props context leaves: point in time, named unknowns, no default."""
from __future__ import annotations

import datetime as dt
import json

import pytest

from prediction_market_bot.decision_trees import props_context as P
from prediction_market_bot.pam.schema import ArchetypeWeight, Classifier, PamRecord

UTC = dt.timezone.utc
T0 = dt.datetime(2026, 10, 1, 18, tzinfo=UTC)
START = T0 + dt.timedelta(days=40)
DECIDED = START - dt.timedelta(hours=1)
NAMES = {"s": "Sam Scorer", "d": "Dee Depth", "a": "Al One", "b": "Bo Two", "z": "Zed Other"}


def _games(n=8):
    games, lines = [], []
    for i in range(n):
        gid = f"g{i}"
        games.append(P.Game(gid, T0 + dt.timedelta(days=3 * i), "NE", "KC", 27, 10))
        for pid, td, use in (("s", 1.0, 0.3), ("a", 1.0, 0.25), ("b", 1.0, 0.2), ("d", 0.0, 0.1 if i < n - 3 else 0.2)):
            lines.append(P.Line(gid, "NE", pid, td, use))
        lines.append(P.Line(gid, "KC", "z", 0.0, 1.0))
    return games, lines


def _pam(pid, weight=1.0, day=dt.date(2026, 9, 1), aid="PIT-RB-POWER"):
    rest = () if weight == 1 else tuple(ArchetypeWeight(id=f"O{i}", weight=round((1 - weight) / k, 4))
                                        for k in (2,) for i in range(k))
    return PamRecord(record_id=f"r-{pid}-{day}", sport="nfl", player_id=pid,
                     archetypes=(ArchetypeWeight(id=aid, weight=weight),) + rest, tier="mass",
                     classified_by=Classifier(kind="model", name="mass", version="t"), effective_from=day, recorded_at=day)


def _inactives(path, name, at, names):
    (path / name).write_text(json.dumps({"game_id": "x", "home_team": "New England Patriots", "away_team": "Kansas City Chiefs",
                                         "home_inactives": names, "away_inactives": [],
                                         "snapshot_at_utc": at.strftime("%Y-%m-%dT%H:%M:%SZ")}) + "\n")


def _run(data, player="Dee Depth", decided=DECIDED):
    return P.props_context(player, "NE", "KC", START, decided, data)


def _data(tmp_path, **kw):
    games, lines = _games()
    return P.SportData("nfl", games, lines, NAMES, [_pam("d")], tmp_path, **kw)


def test_all_six_leaves(tmp_path):
    _inactives(tmp_path, "inactives-2026-11-10.jsonl", DECIDED - dt.timedelta(hours=1), ["Al One"])
    got = _run(_data(tmp_path))
    assert {k: got[k] for k in P.LEAVES} == {"player_type": "PIT-RB-POWER", "role": "depth", "opp_defence": "leaky",
                                             "fav": "favourite", "mate_out": "key_out", "usage_trend": "up"}
    assert got["why"] == {} and got["pid"] == "d"
    assert _run(_data(tmp_path), "Sam Scorer")["role"] == "star"


def test_a_file_dated_after_the_decision_changes_nothing(tmp_path):
    _inactives(tmp_path, "inactives-2026-11-10.jsonl", DECIDED - dt.timedelta(hours=2), [])
    before = _run(_data(tmp_path))
    _inactives(tmp_path, "inactives-2026-11-11.jsonl", DECIDED + dt.timedelta(minutes=1), ["Al One", "Sam Scorer"])
    games, lines = _games()
    games.append(P.Game("late", DECIDED - dt.timedelta(hours=3), "NE", "KC", 0, 50))   # started under 4h before: not known
    lines += [P.Line("late", "NE", "d", 5.0, 0.9), P.Line("late", "KC", "z", 9.0, 1.0)]
    later = P.SportData("nfl", games, lines, NAMES, [_pam("d"), _pam("d", day=START.date() + dt.timedelta(days=1), aid="NEW")],
                        tmp_path)
    assert _run(later) == before and before["mate_out"] == "full"


def test_unknowns_are_named(tmp_path):
    got = _run(_data(tmp_path), "Nobody Atall")
    assert got["player_type"] == got["role"] == "unknown"
    assert got["why"]["player_type"] == "name_not_matched"
    assert got["why"]["mate_out"] == "no_inactives_file_before_decision"
    assert _run(_data(tmp_path), "Sam Scorer")["why"]["player_type"] == "no_pam_record"
    early = _run(_data(tmp_path), decided=T0 + dt.timedelta(days=5))
    assert early["why"]["fav"] == "fewer_than_5_games"


def test_weak_top_weight_is_mixed_and_initial_matches(tmp_path):
    games, lines = _games()
    data = P.SportData("nfl", games, lines, NAMES, [_pam("d", weight=0.34)], tmp_path)
    assert _run(data, "D. Depth")["player_type"] == "mixed"


def test_nba_has_type_and_availability_only(tmp_path):
    row = {"home_team": "New York Knicks", "away_team": "Toronto Raptors", "snapshot_at_utc": "2026-11-09T20:00:00Z",
           "home_starters_detail": [{"name": "Jalen Brunson", "min": 35}, {"name": "Josh Hart", "min": 30}],
           "out_list": {"home": ["Jalen Brunson, ankle"], "away": []}}
    (tmp_path / "lineups-2026-11-09.jsonl").write_text(json.dumps(row) + "\n")
    data = P.SportData("nba", names={"1": "Josh Hart"}, muse_dir=tmp_path)
    got = P.props_context("Josh Hart", "New York Knicks", "Toronto Raptors", START, START - dt.timedelta(hours=1), data)
    assert got["mate_out"] == "key_out"
    assert got["why"]["role"] == "no_game_log" and set(got["why"]) == set(P.LEAVES) - {"mate_out"}


def test_naive_times_are_refused(tmp_path):
    with pytest.raises(ValueError):
        P.props_context("x", "NE", "KC", START.replace(tzinfo=None), DECIDED, _data(tmp_path))
