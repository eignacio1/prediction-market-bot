"""W157.1 golden test: the 29 LEAF-MAP-FWD first looks that the box's 60 KB bound cut are recorded as scored; nothing is re-scored.

Reads only committed artifacts (the 12-05 box results, the looks file, the frozen map). No forward ledger row is read or scored.
"""
import importlib.util
import json
import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
RR = REPO / "12_EXPLORATORY" / "retro_route"
LOOKS = RR / "LEAF_MAP_FORWARD_LOOKS.json"
FIXTURE = RR / "tests_fixture" / "leaf_map_forward_tail_0849Z.md"
R0849 = REPO / "04_EXECUTION/BOX_TASKS/results/20261205T0849Z_leaf_map_forward_read.md"
R0952 = REPO / "04_EXECUTION/BOX_TASKS/results/20261205T095219Z_leaf_map_forward_read.md"

spec = importlib.util.spec_from_file_location("transcribe_cut_tail", RR / "transcribe_cut_tail.py")
tct = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tct)


def _looks():
    return json.loads(LOOKS.read_text())["looks"]


def test_parser_on_fixture_skips_the_cut_entry_and_rounds_to_4dp():
    got = tct.parse_tail(FIXTURE.read_text())
    assert sorted(got) == ["L|NFL|NFL_SPREAD|T3|4|down", "L|NHL|NHL_GAME_TOTAL|T2|2|up",
                           "L|NHL|NHL_PUCK_LINE|T3|4|flat", "POOLED|NBA", "POOLED|NHL"]
    e = tct.to_entry(got["L|NHL|NHL_GAME_TOTAL|T2|2|up"], "src")
    assert (e["mean"], e["lo90"], e["hi90"], e["p_gt0"]) == (0.0763, -0.0184, 0.1663, 0.0985)
    assert (e["arm"], e["games"], e["games_with_position"], e["rows"], e["bh"]) == ("MOMENTUM", 77, 77, 138, False)
    p = tct.to_entry(got["POOLED|NHL"], "src")
    assert p["bh"] is None and p["kind"] == "pooled" and p["scored_at"] == "2026-12-05T08:50Z"
    assert (p["mean"], p["lo90"], p["hi90"], p["p_gt0"]) == (-0.0265, -0.0446, -0.009, 0.995)


def test_merge_never_changes_a_recorded_entry_and_aborts_on_disagreement():
    got = tct.parse_tail(FIXTURE.read_text())
    rec = {"L|NFL|NFL_SPREAD|T3|4|down": tct.to_entry(got["L|NFL|NFL_SPREAD|T3|4|down"], "orig")}
    merged, added = tct.merge(rec, got, "new")
    assert "L|NFL|NFL_SPREAD|T3|4|down" not in added and merged["L|NFL|NFL_SPREAD|T3|4|down"]["source"] == "orig"
    assert len(added) == 4
    bad = {k: dict(v) for k, v in rec.items()}
    bad["L|NFL|NFL_SPREAD|T3|4|down"]["mean"] = 0.0
    with pytest.raises(SystemExit):
        tct.merge(bad, got, "new")


def test_all_112_reached_tests_are_recorded_as_scored():
    looks = _looks()
    reached = []
    for m in re.finditer(r"^  (\S+) \| \w+ \| (\d+)/(\d+) \| \w", R0952.read_text(), re.M):
        tid, games, n = m.group(1), int(m.group(2)), int(m.group(3))
        if games >= n:
            reached.append(tid)
    assert len(reached) == 112 and len(set(reached)) == 112
    assert set(reached) == set(looks)
    assert all(v["scored"] and v["scored_at"] == "2026-12-05T08:50Z" for v in looks.values())
    kinds = [v["kind"] for v in looks.values()]
    assert (kinds.count("family"), kinds.count("leaf"), kinds.count("pooled")) == (3, 107, 2)
    assert all(v["bh"] is None for k, v in looks.items() if k.startswith("POOLED|"))


def test_the_29_match_both_box_results_at_4dp():
    looks = _looks()
    tail = tct.parse_tail(R0849.read_text())
    new = [k for k in looks if "transcribed W157.1" in looks[k]["source"]]
    assert len(new) == 29 and sum(k.startswith("POOLED|") for k in new) == 2
    for k in new:
        for f in ("mean", "lo90", "hi90", "p_gt0"):
            assert looks[k][f] == round(tail[k][f], 4)
    n = 0
    for m in re.finditer(r"^\s+(L\|\S+) \| (\w+) \| (\d+) \((\d+)\) (\d+) \| ([+-]\d\.\d{4}) \[([+-]\d\.\d{4}), ([+-]\d\.\d{4})\] p (\d\.\d{4})",
                         R0952.read_text(), re.M):
        e = looks[m.group(1)]
        assert (e["arm"], e["games"], e["games_with_position"], e["rows"]) == (m.group(2), int(m.group(3)), int(m.group(4)), int(m.group(5)))
        assert (e["mean"], e["lo90"], e["hi90"], e["p_gt0"]) == tuple(float(m.group(i)) for i in (6, 7, 8, 9))
        n += 1
    assert n == 27


def test_dry_run_of_the_scorer_finds_no_test_left_at_first_look(monkeypatch):
    """With every reached test marked reached, the scorer's look() scores nothing: all 112 are carried, none is re-scored."""
    from prediction_market_bot.quant import leaf_map_forward as lmf
    looks = _looks()
    doc = json.loads((REPO / "src/prediction_market_bot/decision_trees/leaf_map.json").read_text())
    tests = lmf.tabulate([], doc)
    assert set(looks) <= set(tests)  # every recorded id is a test of the frozen map
    reached = {k: dict(v, reached=True) for k, v in tests.items() if k in looks}
    monkeypatch.setattr(lmf, "tabulate", lambda rows, d: reached)
    res = lmf.look([], doc, looks, "2026-12-10T00:00Z")
    assert res["new_looks"] == {}
    assert res["bh_pool"] == 110  # 112 minus the 2 pooled tests; one BH pass
