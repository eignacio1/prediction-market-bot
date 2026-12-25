"""W131: prepush must select tests by changed data file, and say so when its cap drops any."""
import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import prepush_check  # noqa: E402


def test_a_changed_data_file_selects_the_tests_that_read_it():
    got = prepush_check.tests_for(["02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml"], 500)
    assert "tests/test_visual_dashboard_muse_web.py" in got


def test_a_capped_list_is_reported(capsys):
    prepush_check.tests_for(["02_ARCHITECTURE_DESIGN/ASSET_REGISTRY.toml"], 1)
    assert "NOT run" in capsys.readouterr().out


def test_the_expert_is_loaded_before_the_code():
    H, S, C = "11_MEMORY_HANDOFF/SESSION_HANDOFF_x_W174_1.md", "12_EXPLORATORY/x/SPEC.md", "12_EXPLORATORY/x/run.py"
    text = {H: "LIBRARY: nothing new", S: "## Expert sheet", C: ""}
    run = lambda order, names=(H, S, C): prepush_check.expert_findings(list(names), text.get, order.get)
    assert run({S: 0, C: 1}) == [] and run({S: 0, C: 0}) == []
    assert run({S: 2, C: 1}) == ["the expert sheet was committed after the code"]
    assert "no '## Expert sheet'" in run({C: 0}, (H, C))[0]
    old = H.replace("W174", "W173")
    assert prepush_check.expert_findings([old, C], lambda f: "", {}.get) == []


def test_a_data_file_read_through_a_module_selects_that_modules_tests():
    """W139: theses.toml is named only in research_desk/theses.py, whose test is test_w167_6_desk.py."""
    assert "tests/test_w167_6_desk.py" in prepush_check.tests_for(["12_EXPLORATORY/research_desk/theses.toml"], 500)


def test_a_changed_hypothesis_list_always_selects_the_ledger_and_scoreboard_tests():
    """Both sit past the 40-reader cut; CI on main caught the first (12-23, W143)."""
    got = prepush_check.tests_for(["02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md"], 400)
    assert {"tests/test_w171_1_forward_look_ledger.py", "tests/test_w170_2_proof_scoreboard.py"} <= set(got)


def test_a_broken_data_file_or_a_leftover_marker_is_refused():
    files = {"a.toml": "x = 1\nx = 2\n", "b.json": "{", "c.md": "<" * 7 + " HEAD\n", "ok.toml": "x = 1\n", "ok.json": "{}"}
    out = prepush_check.parse_findings(list(files), files.get)
    want = 3 if importlib.util.find_spec("tomllib") else 2      # no toml parser on Python 3.9 / 3.10
    assert len(out) == want and not any("ok." in o for o in out)
