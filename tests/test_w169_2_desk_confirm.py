"""W169.2: DESK confirm forward scorer and its box keys."""
import importlib.util
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]


def _load(name, rel):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


rd = _load("desk_confirm_read_t", "scripts/desk_confirm_read.py")
sc = rd.scorer
START = datetime(2026, 12, 27, 18, 0, tzinfo=timezone.utc)


def _row(hours_before, bid, ask, run, start=START, ticker="KXNFLTEAMTOTAL-26DEC27AAABBB-AAA20"):
    z = "%Y-%m-%dT%H:%M:%SZ"
    return {"market_ticker": ticker, "run_id": run, "ts_utc": (start - timedelta(hours=hours_before)).strftime(z), "sport": "NFL",
            "market_type": "NFL_TEAM_TOTAL", "event_ticker": "KXNFLTEAMTOTAL-26DEC27AAABBB", "start_time_utc": start.strftime(z),
            "yes_bid": bid, "yes_ask": ask, "mid": (bid + ask) / 2}


def _ride_yes(_r):
    return {"arm": "RIDE", "side": "yes"}


def test_wait_is_cost_saved_and_needs_no_outcome():
    recs = sc.pairs([_row(48, 0.50, 0.56, "a"), _row(1, 0.50, 0.52, "b")], _ride_yes)
    late = [r for r in recs if r["test"] == "H-DESK-LATE-1"]
    assert len(late) == 1 and late[0]["diff"] > 0.039          # 4c better ask, plus any fee change
    assert not [r for r in recs if r["test"] == "H-DESK-MID-1"]   # no quote 6-24h out


def test_first_decision_before_forward_start_or_inside_bucket_counts_nothing():
    early = sc.FORWARD_START - timedelta(days=1)
    assert sc.pairs([_row(48, 0.50, 0.56, "a", start=early), _row(1, 0.50, 0.52, "b", start=early)], _ride_yes) == []
    assert sc.pairs([_row(1.5, 0.50, 0.56, "a"), _row(1, 0.50, 0.52, "b")], _ride_yes) == []


def test_no_statistic_before_a_look_and_first_n_games_only():
    def recs(n):
        return [{"test": "H-DESK-MID-1", "game": "g%03d" % i, "start": float(i), "diff": 0.01 if i < 32 else -1.0,
                 "spread_first": 0.02, "spread_late": 0.01} for i in range(n)]
    assert sc.report(recs(31))["H-DESK-MID-1"] == {"games": 31, "looks_planned": [32, 48], "looks": []}
    look = sc.report(recs(40))["H-DESK-MID-1"]["looks"]
    assert len(look) == 1 and look[0]["mean"] == 0.01          # games after the 32nd are not in look 1


def test_gate1_passes_only_positive_cells_under_bh():
    def cell(net, lo, hi):
        c = {"net": net, "lo": lo, "hi": hi, "games": 100}
        return {"taker": c, "taker_plus_sure_rest": c}
    res = {"by_arm": {"RIDE": cell(0.05, 0.04, 0.06)}, "by_family_arm": {"f|RIDE": cell(-0.05, -0.06, -0.04)},
           "by_leaf_arm": {"l|RIDE": cell(0.01, -0.05, 0.07)}}
    got = rd.gate1_table(res)
    assert {s["cell"] for s in got["survivors"]} == {"RIDE"}


def test_box_keys():
    bt = _load("box_tasks_w1692", "scripts/box_tasks.py")
    for k in ("desk_confirm_read", "desk_confirm_gate1_read"):
        assert "scripts/desk_confirm_read.py" in bt.TASKS[k]
