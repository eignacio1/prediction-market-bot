"""W141.5: the pure parts of scripts/placement_brief_read.py (read-only; no network, no box)."""
import importlib.util
import pathlib
from datetime import datetime, timezone

SPEC = importlib.util.spec_from_file_location("pbr", pathlib.Path(__file__).resolve().parents[1] / "scripts" / "placement_brief_read.py")
pbr = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(pbr)


def test_hours_bucket_edges_and_unknown():
    assert [pbr.hours_bucket(h) for h in (0.0, 1.99, 2.0, 5.99, 6.0, 23.9, 24.0, None, "x")] == \
        ["0-2h", "0-2h", "2-6h", "2-6h", "6-24h", "6-24h", "24h+", "unk", "unk"]


def test_game_key_is_shared_across_series():
    assert pbr.game_of("KXNBASPREAD-26DEC04PHIATL") == pbr.game_of("KXNBATOTAL-26DEC04PHIATL") == "26DEC04PHIATL"


def test_clustered_interval_needs_two_games_and_widens_with_clustering():
    one = pbr.clustered([0.1, 0.1, 0.1], ["g", "g", "g"])
    assert one["mean"] == 0.1 and one["lo"] is None and one["games"] == 1
    spread = pbr.clustered([0.5, 0.5, -0.5, -0.5], ["a", "a", "b", "b"])      # whole games move together
    indep = pbr.clustered([0.5, -0.5, 0.5, -0.5], ["a", "b", "c", "d"])       # same values, independent games
    assert spread["mean"] == indep["mean"] == 0.0
    assert (spread["hi"] - spread["lo"]) > 0 and (indep["hi"] - indep["lo"]) > 0
    assert pbr.clustered([], [])["n"] == 0


def test_own_prints_reads_the_own_side_and_the_window():
    tr = [{"created_time": "2026-12-01T10:00:10Z", "yes_price_dollars": "0.40", "no_price_dollars": "0.60"},
          {"created_time": "2026-12-01T10:00:20Z", "yes_price_dollars": "0.41", "no_price_dollars": "0.59"},
          {"created_time": "2026-12-01T10:05:00Z", "yes_price_dollars": "0.30", "no_price_dollars": "0.70"}]
    t0 = datetime(2026, 12, 1, 10, 0, 0, tzinfo=timezone.utc).timestamp()
    assert pbr.own_prints(tr, "yes", t0, t0 + 60) == [40, 41]
    assert pbr.own_prints(tr, "no", t0, t0 + 60) == [60, 59]


def test_cf_nets_cross_pays_ask_plus_taker_fee_and_improve_stays_below_ask():
    cf = pbr.cf_nets(True, 0.39, 0.39, 0.41, "KXNBASPREAD")
    assert cf["cross"] < 1 - 0.41 and cf["cross"] > 1 - 0.41 - 0.03       # win pays 1; ask 0.41 and a fee under 3c
    assert cf["k1"] is not None and cf["k2"] is None                       # 0.40 is inside the spread, 0.41 is the ask
    lose = pbr.cf_nets(False, 0.39, 0.39, 0.41, "KXNBASPREAD")
    assert lose["cross"] < -0.41 and lose["k1"] <= -0.40


def test_box_task_is_allowlisted_read_only():
    import sys
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
    import box_tasks
    assert box_tasks.TASKS["placement_brief_read"].endswith("scripts/placement_brief_read.py")
