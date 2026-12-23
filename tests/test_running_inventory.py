"""W153.3: RUNNING inventory, R1 / R2. Guards: every PM_* key in the code is classified; the committed inventory matches the code;
running needs a row inside the window (a registry status never counts); R1 is per kind, never pooled."""
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "src"))
import running_inventory as ri  # noqa: E402

NOW = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)


def test_every_pm_key_in_code_is_classified():
    found = ri.discover_pm_keys(REPO)
    missing = [k for k in found if k not in ri.SWITCHES and k not in ri.ENV_SWITCHES and k not in ri.EXCLUDED]
    assert not missing, f"classify in running_inventory.py (switch or excluded with a reason): {missing}"


def test_classified_keys_exist_in_code_or_env():
    found = ri.discover_pm_keys(REPO)
    gone = [k for k in list(ri.SWITCHES) + list(ri.EXCLUDED) if k not in found]
    assert not gone, f"classified but no longer in the code: {gone}"


def test_every_switch_has_a_known_gate_kind_phase():
    for k, d in {**ri.SWITCHES, **ri.ENV_SWITCHES}.items():
        assert d["gate"] in ri.GATES and d["kind"] in ri.KINDS and d["phase"] in ri.PHASES, k


def test_committed_inventory_matches_code():
    p = REPO / ri.INVENTORY_REL
    assert p.exists(), "python3 scripts/running_inventory.py --write"
    cur = json.loads(p.read_text())
    assert not cur["unclassified_pm_keys"]
    ids = [i["id"] for i in cur["items"]]
    assert len(ids) == len(set(ids))
    assert {i["kind"] for i in cur["items"]} <= set(ri.KINDS)


def test_cron_window_and_season():
    assert ri.cron_window_h("*/20 0-5 * * *", None) == 36.0
    assert ri.cron_window_h("0 10 * * 2", None) == 8 * 24.0
    assert ri.cron_window_h("0 10 * * 2", "5") == 5.0
    assert ri.cron_out_of_season("10 14,17,20,23 * 3-10 *", NOW)        # December, MLB months 3-10
    assert not ri.cron_out_of_season("10 14 * 3-10 *", datetime(2026, 6, 1, tzinfo=timezone.utc))
    assert not ri.cron_out_of_season("0 * * * *", NOW)


def _inv(items):
    return {"items": items}


def test_ledger_row_inside_window_runs_and_old_row_does_not(tmp_path):
    d = tmp_path / "exp_output" / "PREGAME_SHADOW"
    d.mkdir(parents=True)
    f = d / "NBA_x.jsonl"
    f.write_text(json.dumps({"ts_utc": "2026-12-09T10:00:00Z", "router": {"filter_leaves": {"a": 1}}}) + "\n")
    ev = {"type": "ledger", "dir": "exp_output/PREGAME_SHADOW", "glob": "NBA_*.jsonl", "field": "router.filter_leaves"}
    cls, t = ri.ledger_last_row(tmp_path, ev, NOW)
    assert cls == "rows" and t == datetime(2026, 12, 9, 10, 0, tzinfo=timezone.utc)
    f.write_text(json.dumps({"ts_utc": "2026-12-09T10:00:00Z", "router": {}}) + "\n")      # row without the switch's field: not evidence
    assert ri.ledger_last_row(tmp_path, ev, NOW)[0] == "no_rows"
    assert ri.ledger_last_row(tmp_path, {**ev, "dir": "nope"}, NOW)[0] == "n/a"           # no ledgers here: n/a, never 0


def test_r1_is_per_kind_never_pooled_and_off_is_not_running():
    res = {"items": [
        dict(id="a", kind="tree_split", phase="incident", state="off", gate="switch", text="", age_days=3, age_basis="x"),
        dict(id="b", kind="tree_split", phase="incident", state="running", gate=None, text="", age_days=None, age_basis=None),
        dict(id="c", kind="cell_runner", phase="incident", state="not_writing", gate="defect", text="", age_days=9, age_basis="x"),
        dict(id="d", kind="cell_runner", phase="incident", state="out_of_season", gate=None, text="", age_days=None, age_basis=None),
        dict(id="e", kind="cell_runner", phase="incident", state="identity_copy", gate=None, text="", age_days=None, age_basis=None)]}
    rows = {r["kind"]: r for r in ri.r1_table(res)}
    assert rows["tree_split"]["built"] == 2 and rows["tree_split"]["running"] == 1
    assert rows["cell_runner"]["built"] == 1 and rows["cell_runner"]["running"] == 0       # out of season / identity copy are not counted
    r2 = ri.r2_rows(res)
    assert [r["id"] for r in r2] == ["c", "a"]                                              # oldest first
    assert len(rows) == 2                                                                   # no pooled row


def test_registry_status_alone_never_means_running(tmp_path):
    inv = _inv([dict(id="install:x", kind="box_install", phase="incident", cfg="on", registry_status="live", schedule="* * * * *",
                     evidence={"type": "log", "path": "logs/x.log", "max_age_h": None})])
    res = ri.evaluate(inv, tmp_path, NOW)          # a checkout with no ledgers: the box decides
    assert res["items"][0]["state"] == "n/a"


def test_distance_table_carries_r1_and_r2():
    import distance_to_optimum as dto
    ms = {m["id"]: m for m in dto.running(REPO, NOW)}
    assert "R1" in ms and "R2" in ms


# ------------------------------------------------------------------------------------------------ W154.2: every built item has a readback or a named reason
def test_every_on_item_has_an_evidence_path_or_a_named_no_path_reason():
    cur = json.loads((REPO / ri.INVENTORY_REL).read_text())
    bare = [i["id"] for i in cur["items"] if i["cfg"] == "on" and not i.get("evidence")]
    assert not bare, f"give each an evidence path (EVIDENCE_PATHS) or list it with a reason (NO_PATH, one gap): {bare}"
    for i in cur["items"]:
        ev = i.get("evidence")
        if ev and ev["type"] == "none":
            assert ev["gg"] == ri.NO_PATH_GG and ev["why"], i["id"]


def test_evidence_and_no_path_tables_do_not_overlap_and_point_at_real_items():
    assert not set(ri.EVIDENCE_PATHS) & set(ri.NO_PATH)
    ids = {i["id"] for i in json.loads((REPO / ri.INVENTORY_REL).read_text())["items"]}
    assert set(ri.EVIDENCE_PATHS) <= ids and set(ri.NO_PATH) <= ids


def test_no_path_items_are_in_r2_and_never_running():
    inv = _inv([dict(id="asset:x", kind="engine_model", phase="preparation", cfg="on", sport=None,
                     evidence={"type": "none", "why": "no row names it", "gg": ri.NO_PATH_GG})])
    res = ri.evaluate(inv, REPO, NOW)
    it = res["items"][0]
    assert it["state"] == "unverifiable" and it["gate"] == "no_path" and "cannot count as running" in it["text"]
    assert [r["id"] for r in ri.r2_rows(res)] == ["asset:x"]
    assert ri.r1_table(res)[0]["running"] == 0


def test_ledger_equals_and_file_evidence(tmp_path):
    d = tmp_path / "logs" / "arm_orders"
    d.mkdir(parents=True)
    (d / "orders.jsonl").write_text(json.dumps({"ts": "2026-12-09T10:00:00Z", "placement": "ride"}) + "\n")
    ev = {"type": "ledger", "dir": "logs/arm_orders", "glob": "orders.jsonl", "field": "placement", "equals": "earned_leaf_taker"}
    assert ri.ledger_last_row(tmp_path, ev, NOW)[0] == "no_rows"          # another placement is not evidence of the taker
    (d / "orders.jsonl").write_text(json.dumps({"ts": "2026-12-09T10:00:00Z", "placement": "earned_leaf_taker"}) + "\n")
    assert ri.ledger_last_row(tmp_path, ev, NOW)[0] == "rows"


def test_nfl_arith_cells_are_named_with_the_memory_gate():
    assert set(ri.CELL_GATES) == {f"cell:NFL_{m}/T4NFL-ARITH" for m in ("MONEYLINE", "SPREAD", "GAME_TOTAL", "TEAM_TOTAL")}
    assert all(g == "memory" for g, _ in ri.CELL_GATES.values())


def test_w171_3_a_file_nothing_reads_is_gated_no_reader_not_switch():
    cur = json.loads((REPO / ri.INVENTORY_REL).read_text())
    muse_off = [i for i in cur["items"] if i["kind"] == "muse_intake" and i["cfg"] == "off"]
    assert muse_off and all(i["gate"] == ("no_reader" if not i["consumers"] else i["gate"]) for i in muse_off)
    assert not [i["id"] for i in muse_off if not i["consumers"] and i["gate"] == "switch"]
