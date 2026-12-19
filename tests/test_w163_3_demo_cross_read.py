"""W163.3: demo_cross_read is counts + book states only and its projection arithmetic is exact."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
import demo_cross_read as dcr  # noqa: E402


def row(arm, side, oid, bid=0.40, ask=0.44, bs=60, asz=60, placement="rest_touch", stake=2.0):
    px = bid if side == "yes" else ask
    return {"event": "arm_order", "ok": True, "arm": arm, "side": side, "order_id": oid, "ts": "2026-12-18T10:00:00Z", "price_yes": px, "stake_usd": stake,
            "ticker": "KXNBASPREAD-26DEC18LALBOS-T1", "placement": placement,
            "book_at_submit": {"book_source": "demo", "yes_bid": bid, "yes_ask": ask, "yes_bid_size": bs, "yes_ask_size": asz}}


def test_state_and_scan(tmp_path):
    p = tmp_path / "o.jsonl"
    rows = [row("FADE", "yes", "a"), row("FADE", "no", "b", bs=0), row("RIDE", "yes", "c"), {**row("FADE", "yes", "d"), "book_at_submit": {"book_source": "prod"}}]
    p.write_text("\n".join(json.dumps(r) for r in rows))
    per, ids, nights = dcr.scan(p, None)
    assert per["FADE"]["orders"] == 2 and per["RIDE"]["orders"] == 1          # the production-priced row is not in the population
    assert per["FADE"]["far_size:50+"] == 1 and per["FADE"]["far_size:0-10"] == 1
    assert per["FADE"]["from_own_touch:0"] == 2                                 # both rest AT their own touch
    assert per["FADE"]["crossable@0.05"] == 1 and per["FADE"]["crossable_fillable@0.05"] == 1   # the zero-size far touch never counts
    assert ids["FADE|resting"] == {"a", "b"}


def test_projection_arithmetic():
    from collections import Counter
    per = {"FADE": Counter(orders=100, tagged_taker=0, **{"crossable@0.05": 40, "crossable_fillable@0.05": 30}),
           "RIDE": Counter(orders=70, tagged_taker=0)}
    fills = {"FADE|resting": Counter(filled_orders=2), "RIDE|resting": Counter(filled_orders=7)}
    out = {l["arm"]: l for l in dcr.project(per, fills, {"FADE": {"d1", "d2"}, "RIDE": {"d1", "d2"}})}
    f = out["FADE"]; assert f["orders_per_week"] == 350 and f["resting_fills_per_order"] == 0.02
    r = f["rows"]["0.05"]; assert r["cross_share"] == 0.4 and r["fully_fillable_share_of_crossed"] == 0.75
    assert r["e1_per_week"] == round(350 * (0.4 * 0.75 + 0.6 * 0.02), 1)
    assert out["RIDE"]["rows"]["0.05"]["cross_share"] == 0.0 and out["RIDE"]["rows"]["0.05"]["e1_per_week"] == 24.5


def test_no_outcome_columns():
    src = (ROOT / "scripts" / "demo_cross_read.py").read_text()
    code = src.split('"""', 2)[2]   # past the docstring, which names what is NOT read
    assert not any(k in code.lower() for k in ('get("won")', 'get("settle', 'get("result', "markout", "p_yes", "pnl", 'get("outcome'))
