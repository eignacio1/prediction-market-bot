"""W175.3: synthetic ledgers for the forward report (policy log, arm-order log, forward cache) and a stub demo client."""
from __future__ import annotations

import json
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

NOW = datetime(2026, 12, 23, 11, 25, tzinfo=timezone.utc)
START = datetime(2026, 9, 1, tzinfo=timezone.utc)


def build(root: Path, orders: int = 600, skips: int = 2400, arm_orders: int = 300, arm_skips: int = 700, seed: int = 7) -> None:
    rnd = random.Random(seed)
    span = (NOW - START).total_seconds()
    cache: dict = {}

    def ts(i: int, n: int) -> datetime:
        return START + timedelta(seconds=span * i / max(n, 1))

    def ticker(i: int) -> str:
        sp = ("KXNBASPREAD", "KXNFLTOTAL", "KXNHLSPREAD", "KXMLBGAME")[i % 4]
        return f"{sp}-26DEC{10 + i % 13:02d}AAABBB{i % 97}-X{i % 9}"

    def entry(oid: str, t: datetime) -> None:
        kind = rnd.random()
        side = rnd.choice(("yes", "no"))
        at = t.strftime("%Y-%m-%dT%H:%M:%SZ")
        rec = {"status": "executed", "fills": 1.0, "side": side, "price": round(rnd.uniform(0.1, 0.9), 2), "settled": True,
               "last_update": at, "wire_side": side, "intended_side": side, "terminal_ts": at, "won": rnd.random() < 0.5}
        if kind < 0.4:
            rec.update(status="canceled", fills=0.0, nf_won=rnd.random() < 0.5)
            del rec["won"]
        if kind < 0.98:  # the rest are not cached yet: fetched from the stub client
            cache[oid] = rec

    pol = root / "policy.jsonl"
    step = max(skips // max(orders, 1), 1)
    with open(pol, "w") as fh:
        def put(r: dict) -> None:
            fh.write(json.dumps(r) + "\n")
        sk = 0
        for i in range(orders):
            t = ts(i, orders)
            oid = f"order-{i:08d}-aaaa-bbbb-cccc-{i:012d}"
            tk = ticker(i)
            paper = i % 50 == 0
            row = {"position_id": f"pos-{i}"} if paper else {"row_id": f"run-{i % 40}|{tk}"}
            arm = "control" if i % 3 == 0 else "treatment"
            side = rnd.choice(("yes", "no"))
            if not paper:
                put({"ts": t.isoformat(), "event": "shadow_order", "ok": i % 60 != 1, "order_id": oid, "ticker": tk, "arm": arm,
                     "side": side, "intended_side": side, "response": {"order_id": oid, "status": "resting"}, **row})
            if arm == "treatment" or paper:
                put({"ts": t.isoformat(), "event": "cancel_scheduled", "order_id": oid, "ticker": tk, **row})
                ev = ("cancel_ok", "cancel_ok", "cancel_ok", "cancel_failed", "cancel_already_terminal")[i % 5]
                put({"ts": (t + timedelta(seconds=60)).isoformat(), "event": ev, "order_id": oid, "ticker": tk,
                     "response": {"error": "HTTP 404" if i % 2 else "HTTP 500"} if ev == "cancel_failed" else {}, **row})
            entry(oid, t)
            for _ in range(step):
                put({"ts": t.isoformat(), "event": "shadow_skip", "reason": rnd.choice(("control_arm", "no_book", "market_closed")),
                     "ticker": tk, "row_id": f"run-{sk % 40}|{tk}"})
                sk += 1
    (root / "arm_orders").mkdir(exist_ok=True)
    every = max(arm_skips // max(arm_orders, 1), 1)
    with open(root / "arm_orders" / "orders.jsonl", "w") as fh:
        for i in range(arm_orders):
            t = ts(i, arm_orders)
            oid = f"armor-{i:08d}-aaaa-bbbb-cccc-{i:012d}"
            tk = ticker(i)
            side = rnd.choice(("yes", "no"))
            fh.write(json.dumps({"ts": t.isoformat(), "event": "arm_order", "ok": True, "order_id": oid, "side": side,
                                 "arm": rnd.choice(("ride", "fade", "momentum")), "ticker": tk, "sport": "NBA", "leaf_id": f"l{i % 30}",
                                 "placement": rnd.choice(("maker", "taker")), "entry_price": 0.4, "hours_to_start": 3.0,
                                 "adr0072_assignment": "treatment",
                                 "book_at_submit": {"yes_bid": 0.39, "yes_ask": 0.42, "own_touch_size": 12}}) + "\n")
            entry(oid, t)
            for _ in range(every):
                fh.write(json.dumps({"ts": t.isoformat(), "event": "arm_skip", "arm": "ride", "reason": "no_leaf", "ticker": tk}) + "\n")
    (root / "out").mkdir(exist_ok=True)
    (root / "out" / "demo_fill_forward_cache.json").write_text(json.dumps(cache))
    (root / "env").write_text("DEMO_FILL_SEED=s\nDEMO_FILL_ASSIGN_SHARE=0.66\n")


class StubClient:
    def has_signing_key(self) -> bool:
        return True

    def _get(self, path: str, authenticated: bool = False):
        if path.startswith("/portfolio/orders/"):
            return True, {"order": {"status": "canceled", "fill_count_fp": "0", "side": "yes", "action": "buy",
                                    "yes_price_dollars": "0.40", "last_update_time": "2026-12-20T00:00:00Z"}}
        if path.startswith("/markets/"):
            return True, {"market": {"result": "yes", "status": "finalized", "close_time": "2026-12-20T03:00:00Z"}}
        return False, None
