"""W175.3: the memory fixes keep each job's output identical."""
import json

from prediction_market_bot.c4_risk_engine import exposure_gate as xg


def _log(tmp_path, n=50):
    p = tmp_path / "orders.jsonl"
    rows = [{"event": "shadow_order", "ok": i % 7 != 0, "order_id": f"o{i}", "ticker": f"KX-{i % 9}",
             "stake_usd": 0.1 + i / 3} for i in range(n)]
    p.write_text("".join(json.dumps(r) + "\n" for r in rows) + "torn{\n")
    return p


def test_lazy_shadow_state_gives_the_same_book(tmp_path):
    p, settled = _log(tmp_path), {"KX-1", "KX-4"}
    eager = xg.book_exposure(xg.shadow_state(p), settled)
    lazy = xg.book_exposure(xg.shadow_state(p, lazy=True), settled)
    assert lazy == eager and eager["open_stake_usd"] > 0 and eager["settled_unresolved_stake_usd"] > 0


def test_lazy_shadow_state_missing_log_is_empty(tmp_path):
    assert xg.book_exposure(xg.shadow_state(tmp_path / "none.jsonl", lazy=True))["open_stake_usd"] == 0.0
