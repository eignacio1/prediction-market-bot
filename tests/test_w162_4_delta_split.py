"""W162.4: the engine-delta split (Situation.engine_delta, leaf_map.DeltaSplits, route_dual's delta record). Golden: with the split config empty,
route() and route_dual().record() over the frozen leaf maps are byte-identical to the pre-change code (tests/golden_w162_4/route_golden.json)."""
import json
import sys
from dataclasses import replace
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w162_4_golden_fixture as gf  # noqa: E402
from prediction_market_bot.decision_trees import leaf_map as lm, router as rt  # noqa: E402

GOLDEN = Path(__file__).resolve().parent / "golden_w162_4" / "route_golden.json"
V1 = lm.LeafMap.load(lm.map_path("v1"))
PROPOSED = Path(__file__).resolve().parents[1] / "12_EXPLORATORY" / "anchored_delta" / "PROPOSED_delta_split_config_nba_ml.json"


def test_golden_route_and_record_byte_identical_with_the_split_absent():
    assert json.loads(json.dumps(gf.build(), sort_keys=True, separators=(",", ":"))) == json.loads(GOLDEN.read_text())


def test_golden_unchanged_with_an_empty_config_and_an_engine_delta_supplied():
    """engine_delta on every situation + Evidence.delta_splits = the shipped (bins only, no arm) config: route() and every serving / engine
    section of record() stay byte-identical; record() gains exactly engine_delta and delta_leaf."""
    shipped = lm.DeltaSplits.load()
    assert shipped.is_empty and shipped.labels and not shipped.arms
    for ver in gf.MAPS:
        m = lm.LeafMap.load(lm.map_path(ver))
        base, cand = rt.Evidence(leaf_map=m), rt.Evidence(leaf_map=m, delta_splits=shipped)
        n = 0
        for lid, s in gf.situations(m.doc):
            s2 = replace(s, engine_delta=0.07)
            assert rt.route_record(rt.route(s2, cand)) == rt.route_record(rt.route(s, base))
            ep = 0.5 if s.model_p is None else round(1 - s.model_p, 4)
            a, b = rt.route_dual(s, base, ep).record(), rt.route_dual(s2, cand, ep).record()
            assert set(b) - set(a) == {"engine_delta", "delta_leaf"}
            assert {k: b[k] for k in a} == a
            assert b["engine_delta"] == 0.07 and b["delta_leaf"]["bin"] == "engine_much_above" and b["delta_leaf"]["arm"] is None
            n += 1
        assert n > 1000


def test_record_keys_only_when_engine_delta_is_not_none():
    s = next(s for _, s in gf.situations(V1.doc))
    ev = rt.Evidence(leaf_map=V1)
    assert "engine_delta" not in rt.route_dual(s, ev, 0.5).record() and "delta_leaf" not in rt.route_dual(s, ev, 0.5).record()
    rec = rt.route_dual(replace(s, engine_delta=-0.03), ev, 0.5).record()
    assert rec["engine_delta"] == -0.03 and rec["delta_leaf"]["bin"] == "engine_below" and rec["delta_leaf"]["applied"] is False


def test_bins_follow_the_frozen_edges():
    d = lm.DeltaSplits.load()
    assert d.edges == [-0.05, -0.02, 0.02, 0.05]
    cases = {-0.9: "engine_much_below", -0.05: "engine_much_below", -0.0499: "engine_below", -0.02: "engine_below", 0.0: "agree", 0.02: "agree",
             0.0201: "engine_above", 0.05: "engine_above", 0.0501: "engine_much_above", 0.9: "engine_much_above"}
    for x, lab in cases.items():
        assert d.bin_of(x) == lab, x
    assert d.bin_of(None) is None and lm.DeltaSplits.empty().bin_of(0.3) is None


def _first_leaf(arm_not):
    for lid, s in gf.situations(V1.doc):
        rec = V1.leaves[lid]
        if not rec["thin"] and rec["arm"] not in ("NO_BET", arm_not) and s.model_p is not None:
            return lid, s
    raise AssertionError


def test_a_nonempty_config_overrides_the_arm_only_on_its_scope_and_bin():
    lid, s = _first_leaf("RIDE")
    scope = lm.DeltaSplits.scope_of(lid)
    cfg = {"bin_edges": [-0.05, -0.02, 0.02, 0.05], "bin_labels": ["a", "b", "c", "d", "e"], "splits": [{"scope": scope, "bin": "e", "arm": "RIDE"}]}
    ev = rt.Evidence(leaf_map=V1, delta_splits=lm.DeltaSplits(cfg))
    off = rt.route(s, rt.Evidence(leaf_map=V1))
    on = rt.route(replace(s, engine_delta=0.2), ev)
    assert on.tree == "RIDE" and on.delta_split["bin"] == "e" and on.reasons[0].startswith("delta_arm:RIDE")
    assert off.tree != "RIDE" or V1.leaves[lid]["arm"] == "RIDE"
    assert rt.route(replace(s, engine_delta=0.0), ev).tree == off.tree                  # another bin: no arm, the leaf's arm stands
    assert rt.route(s, ev).tree == off.tree                                             # no engine_delta supplied: today
    assert rt.route(replace(s, engine_delta=0.2), rt.Evidence(leaf_map=V1)).tree == off.tree   # delta_splits None: OFF
    other = dict(cfg, splits=[{"scope": "NBA|NBA_MONEYLINE|T3", "bin": "e", "arm": "RIDE"}])
    if scope != "NBA|NBA_MONEYLINE|T3":
        assert rt.route(replace(s, engine_delta=0.2), rt.Evidence(leaf_map=V1, delta_splits=lm.DeltaSplits(other))).tree == off.tree


def test_a_delta_no_bet_arm_routes_no_bet_and_a_conflict_changes_nothing():
    lid, s = _first_leaf("NO_BET")
    scope = lm.DeltaSplits.scope_of(lid)
    cfg = {"bin_edges": [0.0], "bin_labels": ["lo", "hi"], "splits": [{"scope": scope, "bin": "hi", "arm": "NO_BET"}]}
    r = rt.route(replace(s, engine_delta=0.1), rt.Evidence(leaf_map=V1, delta_splits=lm.DeltaSplits(cfg)))
    assert r.tree == "NO_BET" and r.reasons[0].startswith("delta_arm:NO_BET")
    cfg2 = dict(cfg, splits=cfg["splits"] + [{"scope": scope, "bin": "hi", "arm": "RIDE"}])
    c = rt.route(replace(s, engine_delta=0.1), rt.Evidence(leaf_map=V1, delta_splits=lm.DeltaSplits(cfg2)))
    assert c.tree == rt.route(s, rt.Evidence(leaf_map=V1)).tree and c.delta_split["conflict"] is True


def test_bad_config_is_refused_and_the_proposed_config_loads():
    with pytest.raises(ValueError):
        lm.DeltaSplits({"bin_edges": [0.0], "bin_labels": ["only_one"], "splits": []})
    p = lm.DeltaSplits.load(str(PROPOSED))
    assert not p.is_empty and {a for v in p.arms.values() for a in v} == {"RIDE"} and p.edges == lm.DeltaSplits.load().edges
