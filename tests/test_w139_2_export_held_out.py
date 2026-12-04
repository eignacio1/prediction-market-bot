"""W139.2 (GG-2022): export_leaf_map carries held-out game counts results.json has; routing is byte-identical."""
import importlib.util
import json
import os

from prediction_market_bot.decision_trees import coverage as cov
from prediction_market_bot.decision_trees import leaf_map as lm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RR = os.path.join(ROOT, "12_EXPLORATORY", "retro_route")


def _export():
    spec = importlib.util.spec_from_file_location("export_leaf_map_w139", os.path.join(RR, "export_leaf_map.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _new_doc():
    return _export().build(json.load(open(os.path.join(RR, "results.json")))["route"])


def _frozen():
    return json.load(open(os.path.join(ROOT, "src/prediction_market_bot/decision_trees/leaf_map.json")))


def test_no_leaf_loses_held_out_games_it_has():
    for l in json.load(open(os.path.join(RR, "results.json")))["route"]["leaves"]:
        t = _export().held_out(l)
        if l["test_games"] > 0:
            assert t is not None and t["test_n_games"] > 0


def test_scored_leaves_and_every_non_test_field_unchanged():
    old, new = _frozen()["leaves"], _new_doc()["leaves"]
    assert set(old) == set(new)
    for k in old:
        if old[k]["test"] is not None:
            assert old[k]["test"] == new[k]["test"]
        assert {a: b for a, b in old[k].items() if a != "test"} == {a: b for a, b in new[k].items() if a != "test"}


def test_every_routed_arm_is_byte_identical_on_a_fixed_fixture():
    old, new = lm.LeafMap(_frozen()), lm.LeafMap(_new_doc())
    n = 0
    for k in old.leaves:
        sport, mt, band = k.split("|")[:3]
        for mid in (0.12, 0.30, 0.45, 0.55, 0.65, 0.80, 0.92):
            for prev in (None, mid, mid - 0.06, mid + 0.06):
                r = lm.LeafMap.row_for(sport, mt, band, mid, prev, "KXNBATOTAL-26NOV12AAABBB-T220", mid - 0.01, mid + 0.01)
                for p in (None, 0.2, 0.8):
                    a, b = old.decide(r, p), new.decide(r, p)
                    assert (a.leaf_id, a.arm, a.side, a.reason, a.thin, a.known, a.fit, a.bh) == \
                           (b.leaf_id, b.arm, b.side, b.reason, b.thin, b.known, b.fit, b.bh)
                    n += 1
    assert n > 5000


def test_what_if_d6_layer5_only_moves_the_cells_with_unscored_held_out_games():
    a, b = cov.d6_layers(_frozen()), cov.d6_layers(_new_doc())
    for x, y in zip(a, b):
        assert x["layers"][:4] == y["layers"][:4] and x["layers"][5:] == y["layers"][5:]
        assert not (x["layers"][4] and not y["layers"][4])


def test_w140_3_out_flag_never_defaults_into_the_frozen_path():
    m = _export()
    src, out = m.parse_args([])
    assert out == os.path.join(RR, "leaf_map.json") and src == os.path.join(RR, "results.json")
    src, out = m.parse_args(["--out", "12_EXPLORATORY/leaf_map_export/"])
    assert out == os.path.join("12_EXPLORATORY/leaf_map_export/", "leaf_map.json") and src == os.path.join(RR, "results.json")
    src, out = m.parse_args(["x.json", "--out", "d"])
    assert (src, out) == ("x.json", os.path.join("d", "leaf_map.json"))
