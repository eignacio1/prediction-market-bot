"""W147.2 (GG-2057) -- a candidate's forward evidence is its own arm: map_arm is logged beside the post-override arm."""
import json

import pytest

from prediction_market_bot.decision_trees import leaf_map as lm
from prediction_market_bot.decision_trees import ride
from prediction_market_bot.decision_trees import shadow_route as sr
from prediction_market_bot.decision_trees.candidate_arm import is_legacy, own_arm, split_overrode
from prediction_market_bot.decision_trees.router import Evidence

TK = "KXNBATOTAL-26NOV12AAABBB-T220"
ROW = {"sport": "NBA", "market_type": "NBA_GAME_TOTAL", "band": "T3", "market_ticker": TK, "event_ticker": TK.rsplit("-", 1)[0],
       "yes_bid": 0.68, "yes_ask": 0.72, "half_spread": 0.02, "p_yes": 0.7, "horizon_hours_to_start": 3.0}


def _lid():
    r = lm.LeafMap.row_for("NBA", "NBA_GAME_TOTAL", "T3", 0.70, 0.70, ticker=TK, yes_bid=0.68, yes_ask=0.72)
    return lm.LeafMap({"leaves": {}}).leaf_id(r)


class _Splits:
    def __init__(self, arm):
        self.arm = arm

    def lookup(self, *a, **k):
        return {"arm": self.arm, "kept": ["x"], "logged_only": [], "untested": [], "conflict": False}


class _Depth:
    def __init__(self, arm):
        self.arm = arm

    def lookup(self, *a, **k):
        return {"arm": self.arm, "kept": ["d"], "conflict": False}


@pytest.fixture
def setup(monkeypatch):
    monkeypatch.setenv("PM_CANDIDATE_ARMS", "on")
    sr._SEEN.clear()
    doc = lm.LeafMap({"leaves": {_lid(): {"arm": "NO_BET", "thin": False, "test": None}}})
    monkeypatch.setattr(lm, "default_splits", lambda: _Splits("RIDE"))
    monkeypatch.setattr(sr, "_cand_ev", lambda version, dep: (Evidence(ride=ride.load(), leaf_map=doc, depth_on=dep), "t.json", "0" * 64))
    return monkeypatch


def _go(monkeypatch, cands, depth=None):
    monkeypatch.setattr(sr, "CANDIDATES", cands)
    return sr.candidate_fields(ROW, "KXNBATOTAL", 0.70, {"f": "x"}, None, depth)


def test_split_override_is_logged_but_map_arm_is_the_maps(setup):
    rec = _go(setup, {"router_v2": ("v2", None, False)})["router_v2"]
    assert rec["arm"] == "RIDE"               # legacy field: post-override, unchanged
    assert rec["map_arm"] == "NO_BET" and rec["map_side"] is None
    assert rec["filter_split_overrode"] is True and rec["arm_after_filter"] == "RIDE"
    assert own_arm(rec) == "NO_BET" and split_overrode(rec) is True and not is_legacy(rec)
    json.dumps(rec)


def test_no_override_means_map_arm_equals_arm(setup):
    setup.setattr(lm, "default_splits", lambda: _Splits(None))
    rec = _go(setup, {"router_v2": ("v2", None, False)})["router_v2"]
    assert rec["arm"] == rec["map_arm"] == "NO_BET" and rec["filter_split_overrode"] is False


def test_depth_candidate_keeps_its_own_depth_override_and_strips_the_filter_split(setup):
    setup.setattr(lm, "default_depth_splits", lambda: _Depth("FADE"))
    rec = _go(setup, {"nba_depth": ("v1+nba_depth", ("NBA",), True)}, depth={"leaves": {"d": "1"}})["nba_depth"]
    # the live filter split (RIDE) and the depth split (FADE) disagree: the filter-stripped arm is the depth arm
    assert rec["arm"] == "RIDE" and rec["map_arm"] == "FADE"


def test_legacy_row_reads_arm(setup):
    old = {"arm": "RIDE", "map_sha256": "x"}
    assert is_legacy(old) and own_arm(old) == "RIDE" and split_overrode(old) is None
    assert own_arm({"arm": "ERROR"}) == "ERROR" and own_arm(None) is None


def test_v1_block_is_byte_identical_with_candidates_on_or_off(setup):
    setup.setattr(sr, "CANDIDATES", {"router_v2": ("v2", None, False)})
    on = sr.router_fields(ROW, "KXNBATOTAL", prev_mid=0.7, filters={"f": "x"})
    setup.setenv("PM_CANDIDATE_ARMS", "off")
    sr._SEEN.clear()
    off = sr.router_fields(ROW, "KXNBATOTAL", prev_mid=0.7, filters={"f": "x"})
    assert json.dumps(on["router"], sort_keys=True) == json.dumps(off["router"], sort_keys=True)


def test_candidate_arms_read_counts_own_arm_and_legacy():
    import sys
    sys.path.insert(0, "scripts")
    import candidate_arms_read as car
    rows = [{"sport": "NBA", "router": {"arm": "NO_BET"}, "router_candidates": {"c": {"arm": "RIDE", "map_arm": "NO_BET", "filter_split_overrode": True}}},
            {"sport": "NBA", "router": {"arm": "NO_BET"}, "router_candidates": {"c": {"arm": "RIDE"}}}]
    x = car.count(rows)["candidates"]["NBA|c"]
    # W149.3: the legacy row names no frozen map, so its own arm cannot be recovered: excluded and counted, not read as RIDE
    assert x["arms"] == {"NO_BET": 1} and x["same_as_v1"] == 1
    assert x["rows_excluded_own_arm_unknown"] == {"excluded_leaf_not_in_artifact": 1}
    assert x["legacy_rows_arm_may_be_split_override"] == 1 and x["rows_split_overrode_post_arm"] == 1


def test_contamination_read_counts_legacy_vs_new():
    import sys
    sys.path.insert(0, "scripts")
    import map_arm_contamination_read as m
    from prediction_market_bot.decision_trees import leaf_map as lm2
    leaves = json.load(open(lm2.map_path("challenger_w141")))["leaves"]
    lid = next(k for k, v in leaves.items() if not v.get("thin"))
    art = m.artifact_arm("challenger_w141", lid)
    other = "RIDE" if art != "RIDE" else "FADE"
    mk = lambda **k: {"sport": "NBA", "ts_utc": "2026-12-01T00:00:00Z", "router_candidates": {"c": {"map_version": "challenger_w141", "leaf_id": lid, **k}}}
    x = m.tally([mk(arm=other), mk(arm=other, map_arm=art, filter_split_overrode=True)])["NBA|c"]
    assert x["rows_legacy"] == 1 and x["legacy_arm_ne_artifact"] == 1 and x["rows_new"] == 1 and x["new_map_arm_ne_artifact"] == 0
