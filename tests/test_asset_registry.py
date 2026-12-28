"""W135.1: the asset registry cannot lie in either direction (scripts/asset_registry.py)."""
import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import asset_registry as ar  # noqa: E402



def reg():
    return copy.deepcopy(ar.load())


def probs(r):
    return ar.problems(r, origin=(ar.allowlist(), "test"))


def core(r, aid):
    return next(a for a in r["asset"] if a["id"] == aid)


def test_registry_is_green():
    assert probs(reg()) == []


def test_every_asset_has_required_fields():
    for a in reg()["asset"]:
        assert not [f for f in ar.REQUIRED if f not in a], a.get("id")


def test_missing_field_fails():
    r = reg()
    del core(r, "leaf_map")["layer"]
    assert any("missing fields" in p for p in probs(r))


def test_new_orphan_fails():
    r = reg()
    r["asset"].append({**core(r, "pam_taxonomies"), "id": "brand_new_orphan", "consumers": []})
    assert any("brand_new_orphan: NEW asset with no consumer" in p for p in probs(r))


def test_allowlist_entry_with_a_consumer_fails(monkeypatch):
    r = reg()
    monkeypatch.setattr(ar, "allowlist", lambda text=None: {"filter_splits"})  # has consumers
    assert any("filter_splits: has a consumer now" in p for p in ar.problems(r, origin=({"filter_splits"}, "t")))


def test_allowlist_growth_against_origin_fails():
    current = ar.allowlist()
    smaller = set(sorted(current)[1:])
    assert any("allowlist grew" in p for p in ar.problems(reg(), origin=(smaller, "t")))


def test_declared_consumer_that_does_not_read_fails():
    r = reg()
    core(r, "leaf_map")["consumers"].append("scripts/asset_registry.py")
    assert any("does not read it" in p for p in probs(r))


def test_reaches_tree_true_needs_a_tree_consumer():
    r = reg()
    core(r, "fill_join")["reaches_tree"] = True
    assert any("reaches_tree = true" in p for p in probs(r))


def test_reaches_tree_false_fails_when_a_tree_reads_it():
    r = reg()
    core(r, "leaf_map")["reaches_tree"] = False
    assert any("reaches_tree = false" in p for p in probs(r))


def test_unregistered_discovery_file_fails(tmp_path):
    r = reg()
    r["asset"] = [a for a in r["asset"] if a["id"] != "factor_seats"]
    assert any("unregistered asset file" in p for p in probs(r))


def test_display_only_never_counts_as_a_consumer():
    for a in reg()["asset"]:
        assert not set(a.get("display_only", [])) & set(a["consumers"]), a["id"]


def test_muse_spokes_carry_web_fields():
    spokes = [a for a in reg()["asset"] if a["kind"] == "muse_group"]
    assert len(spokes) == 39
    for a in spokes:
        assert a["web_name"] and a["web_tickets"] is not None and len(a["web_states"]) == len(reg()["web"]["ring"])


def test_table_prints_every_core_asset():
    t = ar.table(reg())
    for a in reg()["asset"]:
        if a["kind"] != "muse_group":
            assert a["id"] in t


def test_off_is_written_as_false():
    """184 audit: two rows said running = "built OFF", which the board read as ON (9 of 19 proven gains running, really 7)."""
    import tomllib
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    built = tomllib.loads((root / "02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml").read_text())["built"]
    bad = [b["id"] for b in built if isinstance(b.get("running"), str) and any(w in b["running"].lower() for w in ("off", "not run", "not installed"))]
    assert not bad, f"write running = false: {bad}"
