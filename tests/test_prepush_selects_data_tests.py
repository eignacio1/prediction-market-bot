"""W131: prepush must select tests by changed data file, and say so when its cap drops any."""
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
