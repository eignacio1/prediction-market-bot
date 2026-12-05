"""W144.3: a fixed replay slate for arm_orders.act, used (a) to record the golden under origin/main's code, before this change, and
(b) by tests/test_w144_3_placement_ab.py to prove that with the switch off the orders are byte-identical to that golden.
Uses only API that exists on origin/main (arm_orders.act, pol.*, pb.SWITCH_ENV)."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

NOW = datetime(2026, 12, 9, 1, 0, 0, tzinfo=timezone.utc)
SKIP_KEYS = ("ts", "ts_utc", "timestamp", "logged_at")


def slate():
    """32 rows: 8 games x 4 arms, both books, both sports. p_yes is extreme on the edge arms so the branch crosses on some."""
    games = ["26DEC10LALBOS", "26DEC10NYKMIA", "26DEC10DENPHX", "26DEC10GSWSAS", "26DEC10TORCHI", "26DEC10ORLATL", "26DEC10UTAPOR", "26DEC10MILIND"]
    rows = []
    for gi, g in enumerate(games):
        for ai, (arm, side, series) in enumerate([("RIDE", "yes", "KXNBAGAME"), ("FADE", "no", "KXNBASPREAD"),
                                                    ("MOMENTUM", "yes", "KXNBATOTAL"), ("MODEL_FADE", "yes", "KXNBASPREAD")]):
            i = gi * 4 + ai
            bid = 0.40 + 0.01 * (i % 9)
            ask = bid + 0.02 + 0.01 * (i % 3)
            mid = round((bid + ask) / 2, 4)
            if arm == "RIDE":
                side = "yes" if mid >= 0.5 else "no"
            if arm == "FADE":
                side = "no" if mid >= 0.5 else "yes"
            rows.append({"run_id": f"r{i}", "market_ticker": f"{series}-{g}-T{i}", "event_ticker": f"{series}-{g}", "sport": "NBA" if i % 5 else "NHL",
                         "market_type": "x", "band": "T1", "mid": mid, "yes_bid": round(bid, 4), "yes_ask": round(ask, 4),
                         "p_yes": 0.95 if side == "yes" else 0.05, "horizon_hours_to_start": [1, 3, 8, 30][ai],
                         "router": {"branch": arm, "arm": arm, "side": side, "leaf_id": f"L{ai}", "tier": "T2-6h", "filters_fired": ["rest"],
                                    "reason": f"leaf_arm:{arm}"}})
    return rows


class FakeClient:
    def __init__(self):
        self.calls = []

    def submit_order(self, **kw):
        self.calls.append(kw)
        return SimpleNamespace(ok=True, order_id=f"oid-{len(self.calls)}", error=None)


def _strip(d):
    return {k: v for k, v in d.items() if k not in SKIP_KEYS}


def replay(ao, monkeypatch, switches, tmp_path):
    """Run the slate through ao.act with ``switches`` as the effective switch values. Returns a JSON-able dict."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    cancels, rows = [], slate()
    book = {r["market_ticker"]: r for r in rows}
    monkeypatch.setattr(ao.pol, "switch_value", lambda n: switches.get(n, ""))
    monkeypatch.setattr(ao, "demo_host_ok", lambda: True)
    monkeypatch.setattr(ao.ksw, "halt_reason", lambda band_name=None: None)
    monkeypatch.setattr(ao.pol, "listing_skip_reason", lambda c, t: None)
    monkeypatch.setattr(ao.pol, "cash_skip_reason", lambda c, s: None)
    monkeypatch.setattr(ao.pol, "schedule_cancel", lambda *a, **k: cancels.append([str(x) for x in a[1:]] + [repr(k)]))
    # decide anchors as demo_fill_policy.decide does: YES at yes_bid, NO at yes_ask (the YES-frame value of our own bid)
    monkeypatch.setattr(ao.pol, "decide", lambda c, t, d, mid, rid: SimpleNamespace(
        action="SUBMIT", mid_price=book[t]["yes_bid"] if d.lower() == "yes" else book[t]["yes_ask"], reason="ok", meta={"yes_bid": book[t]["yes_bid"], "yes_ask": book[t]["yes_ask"]}))
    monkeypatch.setattr(ao, "feed_exposure_gate", lambda p=None: None)
    monkeypatch.setattr(ao, "size_for", lambda arm, cell, ctx: 1.0)
    cl = FakeClient()
    results = [_strip(ao.act(r, cl, log=tmp_path / "o.jsonl", now=NOW)) for r in rows]
    return json.loads(json.dumps({"results": results, "calls": cl.calls, "cancels": cancels}, default=str, sort_keys=True))
