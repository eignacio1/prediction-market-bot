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
