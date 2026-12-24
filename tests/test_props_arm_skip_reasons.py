"""The counts read says WHY nothing was ordered (12-24: 98,000 skips, 0 orders, no reason shown)."""
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_every_skip_lands_under_a_reason(tmp_path):
    sp = importlib.util.spec_from_file_location("par", ROOT / "scripts" / "props_arm_orders_read.py")
    m = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(m)
    log = tmp_path / "orders.jsonl"
    rows = [{"ts": "2026-12-23T23:47:00Z", "event": "arm_skip", "reason": why, "market_type": "NBA_PLAYER_POINTS", "band": b}
            for why, b in (("outside_band", "T3"), ("outside_band", "T3"), ("no_split_applied", "T2"))]
    log.write_text("".join(json.dumps(r) + "\n" for r in rows))
    rep = m.counts_report(*m.counts_from_log(log, "2026-12-04"), {}, {})
    assert rep["skip_reasons"] == {"outside_band": {"total": 2, "T3": 2}, "no_split_applied": {"total": 1, "T2": 1}}
    assert sum(v["total"] for v in rep["skip_reasons"].values()) == sum(r["skipped"] for r in rep["per_day_cell"])
