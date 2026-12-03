"""W137.2: NBA engine props (rebounds / assists / threes, T1-T3) get layer 1 from PREGAME_SHADOW_EXP047, nothing else changes."""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import d6_read  # noqa: E402
from prediction_market_bot.decision_trees import coverage  # noqa: E402

SINCE = datetime(2026, 1, 1, tzinfo=timezone.utc)
TS = "2026-12-01T18:00:00+00:00"


def _write(tmp_path, name, rows):
    d = tmp_path / "exp_output" / "PREGAME_SHADOW_EXP047"
    d.mkdir(parents=True, exist_ok=True)
    (d / name).write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def test_rows_credited_per_own_band_and_type(tmp_path):
    _write(tmp_path, "NBAENG_NBA_PLAYER_ASSISTS_T2.jsonl", [
        {"ts_utc": TS, "market_type": "NBA_PLAYER_ASSISTS", "band": "T2", "p_yes": 0.4, "router": {"split_logged_only": ["x"]}},
        {"ts_utc": "2025-01-01T00:00:00+00:00", "market_type": "NBA_PLAYER_ASSISTS", "band": "T2", "p_yes": 0.4},   # too old
        {"ts_utc": TS, "market_type": "NBA_PLAYER_POINTS", "band": "T2", "p_yes": 0.4},                            # not a props cell
        {"ts_utc": TS, "market_type": "NBA_PLAYER_ASSISTS", "band": "T4", "p_yes": 0.4},                           # not pre-game
    ])
    got = list(d6_read.nba_props_rows(SINCE, repo=tmp_path))
    assert got == [{"market_type": "NBA_PLAYER_ASSISTS", "band": "T2", "p_yes": 0.4,
                    "router": {"split_kept": None, "split_logged_only": ["x"]}}]


def test_missing_dir_is_empty(tmp_path):
    assert list(d6_read.nba_props_rows(SINCE, repo=tmp_path)) == []


def test_layer1_count_before_after_on_fixture(tmp_path):
    rows = []
    for mt in d6_read.NBA_PROPS_CELLS:
        for b in ("T1", "T2", "T3"):
            _write(tmp_path, f"NBAENG_{mt}_{b}.jsonl", [{"ts_utc": TS, "market_type": mt, "band": b, "p_yes": 0.5, "router": {}}])
    kw = dict(filter_sports=set(), box_evidence={})
    before = coverage.d6_layers(**kw)
    ev = coverage.ledger_evidence(d6_read.nba_props_rows(SINCE, repo=tmp_path))
    after = coverage.d6_layers(filter_sports=set(), box_evidence=ev)
    n = lambda cs: sum(c["layers"][0] for c in cs if str(c["sport"]).lower() == "nba")
    w = lambda cs: sum(c["wired"] for c in cs if str(c["sport"]).lower() == "nba")
    print("NBA layer-1 before/after:", n(before), n(after), "wired", w(before), w(after))
    assert n(after) - n(before) == 9
    assert w(after) == w(before)           # layer 1 alone wires nothing: no probability, order or other layer moved
    assert not any(c["layers"][0] for c in after if c["market_type"] == "NBA_PLAYER_POINTS" and c["band"] == "T4")
