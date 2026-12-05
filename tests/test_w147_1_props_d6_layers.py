"""W147.1: NBA props cells get D6 layers 3-5 from their own evidence (prop_split_kept on rows; leaf_maps/nba_props_v2.json), nothing else moves."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import d6_read  # noqa: E402
from prediction_market_bot.decision_trees import coverage  # noqa: E402

SINCE = datetime(2026, 1, 1, tzinfo=timezone.utc)
TS = "2026-12-01T18:00:00+00:00"
DOC = json.loads(d6_read.PROPS_MAP.read_text())
PROPS = coverage.PROPS_MAP_TYPES


def _write(tmp_path, mt, band, rows):
    d = tmp_path / "exp_output" / "PREGAME_SHADOW_EXP047"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"NBAENG_{mt}_{band}.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def _cells(**kw):
    return {(c["market_type"], c["band"]): c for c in coverage.d6_layers(filter_sports=set(), **kw)}


def test_adapter_maps_props_schema_to_game_leaf_shape():
    by = coverage.props_leaves_by_cell(DOC)
    assert set(mt for mt, _ in by) == set(PROPS) and not any(mt == "NBA_PLAYER_POINTS" for mt, _ in by)
    x = next(l for l in by[("NBA_PLAYER_ASSISTS", "T3")] if l["arm"] == "RIDE")
    assert x["test"]["test_n_games"] == 22 and x["test"]["test_lo"] < 0 and x["test"]["test_mean"] < 0
    assert all(isinstance(v, list) and len(v) == 2 for l in by[("NBA_PLAYER_ASSISTS", "T3")] for v in l["fit"].values())
    assert all(l["fit"] == {} for l in by[("NBA_PLAYER_REBOUNDS", "T1")])   # thin leaves carry no fit
    assert coverage.props_leaves_by_cell(None) == {}


def test_layers_4_5_from_map_and_layer_5_stays_honest():
    before, after = _cells(box_evidence={}), _cells(box_evidence={}, props_map_doc=DOC)
    moved = [k for k in after if after[k]["layers"] != before[k]["layers"]]
    assert moved and all(k[0] in PROPS and k[1] in ("T2", "T3") for k in moved)
    for k in moved:   # only layer 4 (index 3) moves; every other layer is byte-identical
        diff = [i for i in range(7) if after[k]["layers"][i] != before[k]["layers"][i]]
        assert diff == [3] and after[k]["l4_props"]
    # every armed props leaf in the three engine cells has held-out mean <= 0: layer 5 is NOT credited, and says so
    for k in after:
        if k[0] in PROPS:
            assert after[k]["layers"][4] is False and after[k]["l5"]["profitable"] == 0
    assert after[("NBA_PLAYER_ASSISTS", "T3")]["l5"]["scored"] == 1
    assert not any(c["l4_props"] for c in after.values() if c["market_type"] == "NBA_PLAYER_POINTS")
    assert sum(c["wired"] for c in after.values()) == sum(c["wired"] for c in before.values())
    print("props layer-4 cells before/after:", sum(c["layers"][3] for k, c in before.items() if k[0] in PROPS),
          sum(c["layers"][3] for k, c in after.items() if k[0] in PROPS))


def test_profitable_props_leaf_credits_layer_5():
    doc = json.loads(json.dumps(DOC))
    k = "NBA|NBA_PLAYER_ASSISTS|T3|4|up"
    doc["leaves"][k]["test"]["mean"] = 0.03
    c = _cells(box_evidence={}, props_map_doc=doc)[("NBA_PLAYER_ASSISTS", "T3")]
    assert c["layers"][3] and c["layers"][4] and c["l5"]["profitable"] == 1


def test_layer3_from_prop_split_kept_not_from_v1_router(tmp_path):
    _write(tmp_path, "NBA_PLAYER_ASSISTS", "T2", [
        {"ts_utc": TS, "market_type": "NBA_PLAYER_ASSISTS", "band": "T2", "p_yes": 0.4, "router": {},
         "router_candidates": {"nba_props": {"prop_split_kept": ["rest@player=rested->RIDE"], "prop_split_applied": True}}}])
    _write(tmp_path, "NBA_PLAYER_REBOUNDS", "T2", [
        {"ts_utc": TS, "market_type": "NBA_PLAYER_REBOUNDS", "band": "T2", "p_yes": 0.4, "router": {},
         "router_candidates": {"nba_props": {"prop_split_kept": [], "prop_leaves": {"rest@player": "normal"}}}}])
    ev = coverage.ledger_evidence(d6_read.nba_props_rows(SINCE, repo=tmp_path))
    cs = _cells(box_evidence=ev, props_map_doc=DOC)
    assert cs[("NBA_PLAYER_ASSISTS", "T2")]["layers"][2] and cs[("NBA_PLAYER_ASSISTS", "T2")]["l3_kept"]
    assert not cs[("NBA_PLAYER_REBOUNDS", "T2")]["layers"][2]          # no kept split logged: uncredited
    assert not cs[("NBA_PLAYER_THREES", "T2")]["layers"][2]            # no rows: uncredited


def test_v1_router_value_wins_when_present(tmp_path):
    _write(tmp_path, "NBA_PLAYER_ASSISTS", "T2", [
        {"ts_utc": TS, "market_type": "NBA_PLAYER_ASSISTS", "band": "T2", "p_yes": 0.4, "router": {"split_kept": ["a"]},
         "router_candidates": {"nba_props": {"prop_split_kept": ["b"]}}}])
    got = list(d6_read.nba_props_rows(SINCE, repo=tmp_path))
    assert got[0]["router"]["split_kept"] == ["a"]


def test_props_skip_counts(tmp_path):
    p = tmp_path / "orders.jsonl"
    p.write_text("\n".join(json.dumps(r) for r in [
        {"event": "arm_skip", "reason": "no_split_applied"}, {"event": "arm_skip", "reason": "no_split_applied"},
        {"event": "arm_skip", "reason": "outside_band"}, {"event": "arm_would_order", "price_yes": 0.4}]) + "\nnot json\n")
    out = d6_read.props_skip_counts(p)
    assert out["rows"] == 4 and out["with_price_yes"] == 1
    assert out["skip_reasons"] == {"no_split_applied": 2, "outside_band": 1}
    assert d6_read.props_skip_counts(tmp_path / "missing.jsonl")["rows"] == 0


def test_build_reports_props_cells():
    out = d6_read.build([], None, "t", "src", props_map_doc=DOC, props_skips={"rows": 3})
    assert out["props_order_skips"] == {"rows": 3}
    assert set(out["props_cells"]) == {f"{m}|{b}" for m in PROPS for b in ("T1", "T2", "T3")}
