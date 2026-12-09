"""W154.3: MUSE_CONSUMERS.toml is a mapping count tied to the registry: one row per muse_group asset, a closed status vocabulary, counts
that match the rows, and no row that claims 'reader built OFF' without a named caller."""
import pathlib

try:
    import tomllib
except ModuleNotFoundError:  # py < 3.11
    import tomli as tomllib

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAP = tomllib.loads((ROOT / "02_ARCHITECTURE_DESIGN" / "MUSE_CONSUMERS.toml").read_text())
REG = tomllib.loads((ROOT / "02_ARCHITECTURE_DESIGN" / "ASSET_REGISTRY.toml").read_text())
STATUS = {"consumer exists", "reader built OFF", "R&D"}
PIT = ("yes", "no", "unknown", "n/a")


def test_one_row_per_registry_group():
    reg = {a["id"] for a in REG["asset"] if a.get("kind") == "muse_group"}
    rows = [g["id"] for g in MAP["group"]]
    assert len(rows) == len(set(rows))
    assert set(rows) == reg


def test_vocabulary_and_required_fields():
    for g in MAP["group"]:
        assert g["status"] in STATUS, g["id"]
        assert g["point_in_time"].startswith(PIT), g["id"]
        for k in ("sport", "holds", "where", "seat", "split", "reader"):
            assert g[k].strip(), (g["id"], k)


def test_meta_counts_match_rows():
    m = MAP["meta"]
    n = {s: sum(1 for g in MAP["group"] if g["status"] == s) for s in STATUS}
    assert m["groups"] == len(MAP["group"])
    assert (m["consumer_exists"], m["reader_built_off"], m["rd"]) == (n["consumer exists"], n["reader built OFF"], n["R&D"])
    assert m["kind"] == "mapping count, not a running count"


def test_consumer_rows_name_code_and_off_rows_name_a_caller():
    for g in MAP["group"]:
        if g["status"] in ("consumer exists", "reader built OFF"):
            assert g["reader"] != "none", g["id"]
        if g["status"] == "reader built OFF":
            assert "caller" in g["reader"].lower(), g["id"]


def test_pinned_sha_is_full():
    assert len(MAP["meta"]["archive_sha"]) == 40
