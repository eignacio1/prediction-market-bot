"""W141.1: the split calendar reproduces the judged n each PREREG pins and says 'never' where no leaf can be known."""
import importlib.util
from datetime import date
from pathlib import Path

spec = importlib.util.spec_from_file_location("w141cal", Path(__file__).resolve().parents[1] / "scripts" / "w141_1_split_calendar.py")
cal = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cal)
ROWS = {r["split"].split(" (")[0] + " " + r["split"].split("(")[1][:12]: r for r in cal.run(date(2026, 12, 4))}


def by(prefix):
    return [r for r in cal.run(date(2026, 12, 4)) if r["split"].startswith(prefix)]


def test_judged_n_matches_the_preregs():
    assert by("NBA PAM side")[0]["judged_n_per_leaf_3c"] == 1717        # H-DEPTH-PAM-7 section 4
    assert by("NBA PAM total")[0]["judged_n_per_leaf_3c"] == 1073
    assert by("NBA PAM player")[0]["judged_n_per_leaf_3c"] == 716
    assert by("NHL PAM")[0]["judged_n_per_leaf_3c"] == 1073             # H-DEPTH-PAM-8 section 3
    assert by("NHL goalie")[0]["judged_n_per_leaf_3c"] == 1030          # EXP-NHLDEPTH-001 section 4


def test_nba_pam_and_archive_have_no_known_leaf_today_so_no_date():
    for r in by("NBA PAM") + by("NBA archive"):
        assert r["known_share_today"] == 0.0 and r["leaf_reaches_n"].startswith("never") and "if_provider_at_60pct_known" in r


def test_nhl_pam_is_not_reachable_this_season_and_sides_never_are():
    assert "not reachable in 2026-27" in by("NHL PAM")[0]["leaf_reaches_n"]
    assert by("NHL PAM")[0]["share_of_judged_n_by_season_end"] < 0.2
