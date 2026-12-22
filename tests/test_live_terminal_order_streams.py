"""The Live Terminal shows every demo order stream (2026-12-22), tagged, in time order; a missing stream adds nothing."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "src"))
import web_dashboard as w  # noqa: E402


def test_streams_merge_tagged_and_sorted(tmp_path):
    for sub, row in (("arm_orders", {"ts": "2026-12-21T02:00:00Z", "event": "arm_order", "ok": True, "arm": "RIDE"}),
                     ("props_arm_orders", {"ts": "2026-12-21T01:00:00Z", "event": "arm_would_order", "arm": "FADE"})):
        (tmp_path / sub).mkdir()
        (tmp_path / sub / "orders.jsonl").write_text(json.dumps(row) + "\n")
    out = w._arm_orders(tmp_path)
    assert [r["stream"] for r in out["rows"]] == ["props", "arm"]
    assert out["per_arm"]["props:Fade"]["would"] == 1 and out["per_arm"]["Ride"]["orders"] == 1


def test_no_logs_is_empty(tmp_path):
    assert w._arm_orders(tmp_path)["rows"] == []
