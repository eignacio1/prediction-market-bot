"""W157.4 (B-149, GG-2060): a box-sized SYNTHETIC input tree for scripts/demo_fill_forward_report.py. Not a test (pytest does not collect it).

    python tests/fixtures/mem_w157_4/build_report_fixture.py <outdir> [box|small]

Everything is generated from a seeded RNG; no byte of box output is read (COMMON_RULES_W157 rule 3). SPEC provenance: policy log ~116 MB and
87,813 orders (SESSION_HANDOFF_20261209T0400Z_W153_1, pending_cancels fixture); forward cache 31.1 MB (state_sizes_read 20261208T013441Z).
Arm-order log and markout sizes are NOT read from the box: set from the 11-06 epoch's order rate (estimates, marked not verified).
"""
from __future__ import annotations

import json
import random
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

NOW = datetime(2026, 12, 9, 11, 30, tzinfo=timezone.utc)
SPECS = {"box": dict(orders=87813, skips=45000, arm_orders=26000, arm_skips=60000, markouts=20000),
         "small": dict(orders=1500, skips=900, arm_orders=500, arm_skips=700, markouts=300)}
SERIES = ("KXNHLGAME", "KXNHLTOTAL", "KXNBAGAME", "KXNBASPREAD", "KXNFLGAME", "KXMLBHIT")
REASONS = ("control_arm", "not_listed_on_demo", "no_edge_after_cost", "spread_too_wide", "stake_cap", "no_book")
PAD = "x" * 70


def _iso(t):
    return t.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z"


def _ticker(rng, i):
    return f"{rng.choice(SERIES)}-26DEC{(i % 28) + 1:02d}{rng.choice('ABCDEFGH')}{rng.choice('QRSTUVWX')}{(i // 28) % 90:02d}-{rng.choice(['A', 'B', 'T220', 'T225'])}"


def build(out: Path, spec: str = "box") -> Path:
    S = SPECS[spec]
    rng = random.Random(1157)
    out = Path(out)
    (out / "logs" / "arm_orders").mkdir(parents=True)
    (out / "exp_output" / "FORWARD_TEST").mkdir(parents=True)
    (out / "markouts").mkdir()
    t0 = datetime(2026, 10, 14, 1, 0, tzinfo=timezone.utc)
    span = (NOW - t0).total_seconds() - 3600
    oids, cache = [], {}
    events = []
    for i in range(S["orders"]):
        ts = t0 + timedelta(seconds=span * i / S["orders"])
        oid = "%08x-%04x-%04x-%04x-%012x" % (rng.getrandbits(32), rng.getrandbits(16), rng.getrandbits(16), rng.getrandbits(16), rng.getrandbits(48))
        tk = _ticker(rng, i)
        rid = f"RUN{ts:%Y%m%d%H%M}|{tk}"
        arm = "treatment" if rng.random() < 0.5 else "control"
        side = rng.choice(["yes", "no"])
        events.append((ts, {"ts": _iso(ts), "event": "shadow_order", "row_id": rid, "ok": rng.random() > 0.01, "order_id": oid, "ticker": tk,
                            "arm": arm, "side": side, "intended_side": side, "count": 1, "price": round(rng.uniform(.2, .8), 2), "pad": PAD,
                            "response": {"order": {"order_id": oid, "status": "resting", "pad": PAD}}}))
        cs = ts + timedelta(minutes=1)
        events.append((cs, {"ts": _iso(cs), "event": "cancel_scheduled", "order_id": oid, "position_id": rid, "ticker": tk, "pad": PAD}))
        kind = "cancel_ok" if rng.random() > 0.04 else rng.choice(["cancel_failed", "cancel_already_terminal"])
        ce = cs + timedelta(minutes=rng.randint(10, 14))
        events.append((ce, {"ts": _iso(ce), "event": kind, "order_id": oid, "position_id": rid, "ticker": tk, "pad": PAD,
                            "response": {"error": "order_not_found" if kind == "cancel_failed" else None, "pad": PAD}}))
        oids.append((oid, tk, side))
        if rng.random() < 0.85:   # most orders are already terminal in the forward cache
            fills = float(rng.random() < 0.3)
            rec = {"status": "executed" if fills else "canceled", "fills": fills, "side": side, "price": round(rng.uniform(.2, .8), 4),
                   "settled": True, "last_update": _iso(ce), "wire_side": side, "intended_side": side}
            rec["won" if fills else "nf_won"] = rng.random() < 0.5
            if rng.random() < 0.9:
                rec["terminal_ts"] = _iso(ce)
            cache[oid] = rec
    for i in range(S["skips"]):
        ts = t0 + timedelta(seconds=span * rng.random())
        tk = _ticker(rng, i)
        events.append((ts, {"ts": _iso(ts), "event": rng.choice(["shadow_skip", "skip"]), "reason": rng.choice(REASONS), "row_id": f"RUN|{tk}",
                            "ticker": tk, "pad": PAD}))
    events.sort(key=lambda p: p[0])
    with open(out / "logs" / "demo_fill_log.jsonl", "w") as fh:
        for _, r in events:
            fh.write(json.dumps(r) + "\n")
    arm_ids = []
    with open(out / "logs" / "arm_orders" / "orders.jsonl", "w") as fh:
        rows = []
        for i in range(S["arm_orders"]):
            ts = datetime(2026, 11, 6, 2, tzinfo=timezone.utc) + timedelta(seconds=(NOW - datetime(2026, 11, 6, 2, tzinfo=timezone.utc)).total_seconds() * i / S["arm_orders"])
            oid = "arm-%012x" % rng.getrandbits(48)
            tk = _ticker(rng, i)
            arm_ids.append(oid)
            if rng.random() < 0.9:    # the forward cache also holds the router-arm orders it has scored
                f = float(rng.random() < 0.25)
                cache[oid] = {"status": "executed" if f else "canceled", "fills": f, "side": "yes", "price": round(rng.uniform(.2, .8), 4), "settled": True,
                              "last_update": _iso(ts), "wire_side": "yes", "intended_side": "yes", "terminal_ts": _iso(ts), ("won" if f else "nf_won"): rng.random() < .5}
            rows.append((ts, {"ts": _iso(ts), "event": "arm_order", "ok": True, "order_id": oid, "side": rng.choice(["yes", "no"]),
                              "arm": rng.choice(["FADE", "RIDE", "MOMENTUM"]), "reason": None, "ticker": tk, "sport": rng.choice(["NHL", "NBA", "NFL"]),
                              "leaf_id": "L%02d" % rng.randint(0, 40), "placement": rng.choice(["rest", "taker", None]),
                              "entry_price": round(rng.uniform(.2, .8), 2), "hours_to_start": round(rng.uniform(.1, 20), 2),
                              "adr0072_assignment": rng.choice(["treatment", "control"]), "pad": PAD,
                              "book_at_submit": {"yes_bid": .4, "yes_ask": .45, "own_touch_size": 10, "ladder": [[.4, 10]] * 12}}))
        for i in range(S["arm_skips"]):
            ts = datetime(2026, 11, 6, 2, tzinfo=timezone.utc) + timedelta(seconds=(NOW - datetime(2026, 11, 6, 2, tzinfo=timezone.utc)).total_seconds() * rng.random())
            rows.append((ts, {"ts": _iso(ts), "event": rng.choice(["arm_skip", "arm_would_order"]), "arm": rng.choice(["FADE", "RIDE", "MOMENTUM"]),
                              "reason": rng.choice(REASONS), "ticker": _ticker(rng, i), "pad": PAD, "forecast": {"p": .5, "pad": PAD}}))
        rows.sort(key=lambda p: p[0])
        for _, r in rows:
            fh.write(json.dumps(r) + "\n")
    (out / "exp_output" / "FORWARD_TEST" / "demo_fill_forward_cache.json").write_text(json.dumps(cache))
    with open(out / "markouts" / "markouts.jsonl", "w") as fh:
        for i in range(S["markouts"]):
            oid = arm_ids[i % len(arm_ids)] if i % 2 else oids[i % len(oids)][0]
            fh.write(json.dumps({"order_id": oid, "book": "shadow", "ts": _iso(NOW - timedelta(hours=i % 900)), "h30": round(rng.uniform(-.1, .1), 4),
                                 "ticker": oids[i % len(oids)][1], "pad": PAD}) + "\n")
    (out / "markouts" / "EPOCH.json").write_text(json.dumps({"collection_start": "2026-10-20T00:00:00Z"}))
    (out / "demo_fill.env").write_text("DEMO_FILL_PLACEMENT_RULE=book_anchor_cancel\nSHADOW_FLAT_STAKE=on\nDEMO_FILL_SEED=w64-2\n")
    return out


if __name__ == "__main__":
    build(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else "box")
    print("built", sys.argv[1])
