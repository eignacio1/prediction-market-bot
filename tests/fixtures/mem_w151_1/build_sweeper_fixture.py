"""W153.1 (GG-2060): a box-sized logs/demo_fill_policy.jsonl, deterministic and synthetic. Not a test (pytest does not collect it).

    python tests/fixtures/mem_w151_1/build_sweeper_fixture.py <out.jsonl> [box|small]

Size target read from the box: logs/demo_fill_policy.jsonl 116.2 MB (box_memory_read_w134 20261203T134143Z; 106 MB on 11-18).
Row SHAPES come from demo_fill_policy.py (cancel_scheduled, cancel_ok / cancel_failed / cancel_already_terminal with a ``response``);
the filler rows (decide / shadow_order) and the response body are synthetic, so the share of cancel rows in the real log is NOT
verified. Each order gets a cancel_scheduled then a final row; a few orders at the end are left pending so the cancels are non-empty.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

TARGET_BYTES = {"box": 116_000_000, "small": 400_000}
PENDING = 3


def rows(target: int):
    n, size = 0, 0
    while size < target:
        oid, pid, tk = f"ord-{n:07d}-aaaaaaaa-bbbb-cccc", f"pos-{n:07d}", f"KXNBAGAME-26DEC{n % 28 + 1:02d}BOSNYK-BOS"
        ts = f"2026-12-0{n % 8 + 1}T01:{n % 60:02d}:00.000000+00:00"
        due = 1.7e9 + n
        out = [{"ts": ts, "event": "decide", "position_id": pid, "ticker": tk, "arm": "ride", "mid": 0.41 + (n % 9) / 100,
                "context": {"book": {"yes_bid": 40, "yes_ask": 43, "depth": [[40, 12], [39, 30], [38, 55]] * 4}, "tag": "x" * 120}},
               {"ts": ts, "event": "cancel_scheduled", "order_id": oid, "position_id": pid, "ticker": tk, "cancel_after_s": 60.0, "due_ts": due}]
        if n >= 0:
            fin = "cancel_ok" if n % 7 else "cancel_already_terminal"
            out.append({"ts": ts, "event": fin, "order_id": oid, "position_id": pid, "ticker": tk, "reason": "unfilled_after_N",
                        "response": {"order": {"order_id": oid, "ticker": tk, "status": "canceled", "side": "yes", "action": "buy",
                                               "yes_price": 41, "remaining_count": 3, "client_order_id": "c" * 36,
                                               "created_time": ts, "last_update_time": ts}, "reduced_by": 3}})
        yield n, out
        n += 1
        size += sum(len(json.dumps(r)) + 1 for r in out)


def build(path: Path, kind: str) -> int:
    all_rows = list(rows(TARGET_BYTES[kind]))
    last = all_rows[-1][0]
    with path.open("w") as fh:
        for n, out in all_rows:
            if n > last - PENDING:
                out = out[:2]  # still pending
            for r in out:
                fh.write(json.dumps(r) + "\n")
            if n % 5000 == 0:
                fh.write("{not json\n")  # a torn line: the reader must skip it
    return last + 1


if __name__ == "__main__":
    out = Path(sys.argv[1])
    kind = sys.argv[2] if len(sys.argv) > 2 else "box"
    n = build(out, kind)
    print(f"{out}: {n} orders, {out.stat().st_size / 1e6:.1f} MB")
