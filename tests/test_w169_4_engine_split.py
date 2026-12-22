"""W169.4: the engine-vs-anchored-market gap as a challenger split on the engine-routed families; serving is untouched."""
from dataclasses import replace
from types import SimpleNamespace

import pytest

from prediction_market_bot.board_draws import challenger as C
from prediction_market_bot.decision_trees import leaf_map as lm
from prediction_market_bot.decision_trees.router import Evidence, route


def leg(kind, period=None):
    return SimpleNamespace(kind=kind, period=period)


def row(sport="nhl"):
    return {"sport": sport, "market_ticker": "KXNHLGAME-26DEC22BOSNYR-BOS", "event_ticker": "KXNHLGAME-26DEC22BOSNYR",
            "series_ticker": "KXNHLGAME", "yes_bid": 0.54, "yes_ask": 0.56, "market_type": "NHL_MONEYLINE", "band": "T1", "p_yes": 0.55}


def usable_leaf(splits_arm=True):
    """A map situation whose leaf is known and not thin, taken from the shipped map."""
    m = lm.default_map()
    ev = Evidence(leaf_map=m)
    for mid in [i / 100 for i in range(5, 96)]:
        for band in ("T1", "T2", "T3"):
            for sport, mt in (("NHL", "NHL_MONEYLINE"), ("NHL", "NHL_PUCK_LINE")):
                s = C.situation_from_row({**row(sport), "market_type": mt, "band": band, "yes_bid": mid - 0.01, "yes_ask": mid + 0.01}, "T6-24h")
                d = route(s, ev)
                if d.leaf is not None and d.leaf.known and not d.leaf.thin:
                    return s, ev, d
    pytest.fail("shipped map has no usable NHL leaf")


def test_board_rows_lower_case_sport_reaches_the_leaf_map():
    assert C.situation_from_row(row("nhl"), "T6-24h").sport == "NHL"


def test_only_engine_routed_families_get_a_gap_record():
    s, ev, _ = usable_leaf()
    assert C.gap_route(replace(s, sport="NBA"), ev, leg("ml"), route_p=0.5, engine_p=0.6, anchored_p=0.5) is None
    assert C.gap_route(s, ev, leg("total"), route_p=0.5, engine_p=0.6, anchored_p=0.5) is None      # NHL total routes to generic
    assert C.gap_route(s, ev, leg("ml", period=1), route_p=0.5, engine_p=0.6, anchored_p=0.5) is None
    rec = C.gap_route(s, ev, leg("ml"), route_p=0.5, engine_p=None, anchored_p=0.5)
    assert rec == {"gap": None, "bin": None, "changed": False, "route": None}


def test_a_split_changes_the_challenger_route_and_not_the_serving_one():
    s, ev, d = usable_leaf()
    before = route(replace(s, model_p=s.mid), ev)
    assert before.side is None
    splits = lm.DeltaSplits({**C.gap_splits().doc, "splits": [{"scope": "|".join(d.leaf.leaf_id.split("|")[:3]), "bin": "engine_much_above", "arm": "RIDE"}]})
    r = C.gap_route(s, ev, leg("ml"), route_p=s.mid, engine_p=min(s.mid + 0.1, 0.99), anchored_p=s.mid, splits=splits)
    assert r["changed"] and r["bin"] == "engine_much_above" and r["route"]["side"] is not None
    assert route(replace(s, model_p=s.mid), ev) == before and ev.delta_splits is None
    agree = C.gap_route(s, ev, leg("ml"), route_p=s.mid, engine_p=s.mid, anchored_p=s.mid, splits=splits)
    assert not agree["changed"]


def test_the_shipped_gap_config_loads():
    d = C.gap_splits()
    assert d.bin_of(0.0) == "agree" and d.doc["splits"][0]["scope"] == "NHL|NHL_TEAM_TOTAL|T3"


def test_part_slate_keeps_the_untipped_games_of_a_part_tipped_date():
    """The 14:30Z pass on a day with an earlier kickoff: without the flag the whole date is passed over."""
    import sys
    from collections import Counter
    from datetime import datetime, timezone
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import board_draws_produce as BDP

    tips = {"26DEC20AAABBB": datetime(2026, 12, 20, 13, 30, tzinfo=timezone.utc),
            "26DEC20CCCDDD": datetime(2026, 12, 20, 21, 25, tzinfo=timezone.utc),
            "26DEC27EEEFFF": datetime(2026, 12, 27, 18, 0, tzinfo=timezone.utc)}

    class Src:
        def tip_for(self, g):
            return tips[g.event.split("-")[-1]]

    events = ["KXNFLGAME-" + k for k in tips]
    as_of = datetime(2026, 12, 20, 14, 30, tzinfo=timezone.utc)
    old = BDP.slate("nfl", events, Src(), as_of, 30.0, Counter(), next_slate=True)
    new = BDP.slate("nfl", events, Src(), as_of, 30.0, Counter(), next_slate=True, part_slate=True)
    assert [g.tip_utc.day for g in old] == [27]
    assert [g.tip_utc.hour for g in new] == [21]


def test_nfl_availability_switch_default_off_and_point_in_time(tmp_path, monkeypatch):
    import json
    from datetime import datetime, timezone

    from prediction_market_bot.board_draws import box_sources as BS
    from prediction_market_bot.nfl_engine import player_layer as PL

    def rec(pid, name, targets):
        usage = {k: 0.0 for k in PL.USAGE}
        usage.update(targets=targets, receptions=targets * 0.6, receiving_yards=targets * 8)
        return dict(pid=pid, name=name, pos="WR", n=10, last=(2026, 10), missed=0, usage=usage, rates={s: 1.0 for s in PL.STATS})

    ro = PL.Roster.__new__(PL.Roster)
    ro.layer, ro.now_idx, ro.out = None, 2026 * 18 + 10, set()
    ro.by_key = {("DET", "AONE"): [rec("a", "Al One", 10.0)], ("DET", "BTWO"): [rec("b", "Bo Two", 6.0)]}
    (tmp_path / "inactives-2026-11-22.jsonl").write_text(json.dumps({
        "snapshot_at_utc": "2026-11-22T16:00:00Z", "game_id": "TB@DET", "home_team": "Detroit Lions",
        "away_team": "Tampa Bay Buccaneers", "home_inactives": ["Al One"], "away_inactives": []}) + "\n")
    late = datetime(2026, 11, 22, 17, 0, tzinfo=timezone.utc)

    monkeypatch.delenv(BS.AVAILABILITY_FLAG, raising=False)
    assert BS.nfl_availability(ro, late, "DET", "TB", tmp_path) == (ro, {})
    monkeypatch.setenv(BS.AVAILABILITY_FLAG, "on")
    new, stamps = BS.nfl_availability(ro, late, "DET", "TB", tmp_path)
    assert ("DET", "AONE") not in new.by_key and ("DET", "AONE") in ro.by_key
    assert new.by_key[("DET", "BTWO")][0]["rates"]["REC"] > 1.0
    assert stamps["availability"].startswith(PL.SHARE_VERSION) and stamps["availability_inactives"].endswith(" @ 2026-11-22T16:00:00Z")
    early = datetime(2026, 11, 22, 15, 0, tzinfo=timezone.utc)
    same, why = BS.nfl_availability(ro, early, "DET", "TB", tmp_path)
    assert same is ro and why == {"availability": "not_applied:no_snapshot_before_as_of"}
