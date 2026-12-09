import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "12_EXPLORATORY" / "archive_nba_split"))
import w153_6_profile as PR  # noqa: E402


def test_cuts_and_arm_map_are_w151_4s_fixed_constants():
    assert PR.LO == -0.01591052000000004 and PR.HI == 0.009643353333333613
    assert PR.ARM == {"away_edge": "ride", "neutral": "no_bet", "home_edge": "ride"}


def test_leaf_boundaries():
    assert PR.leaf(-0.02) == "away_edge" and PR.leaf(0.0) == "neutral" and PR.leaf(0.02) == "home_edge"
    assert PR.leaf(PR.LO) == "neutral" and PR.leaf(PR.HI) == "neutral"


def test_spec_was_written_before_the_fetcher():
    d = pathlib.Path(PR.HERE)
    assert (d / "SPEC_W153_6.md").exists() and "2026-03-17" in (d / "SPEC_W153_6.md").read_text()
