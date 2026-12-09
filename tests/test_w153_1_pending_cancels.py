"""W153.1 / GG-2060: pending_cancels holds only pending orders; same result as the pre-change reader on any row order."""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "fixtures" / "mem_w151_1"))
from pending_cancels_reference import pending_cancels_reference  # noqa: E402
from prediction_market_bot.c5_execution import demo_fill_policy as pol  # noqa: E402


def _rows(rng):
    rows = []
    for i in range(60):
        oid = f"o{i}"
        rows.append({"event": "cancel_scheduled", "order_id": oid, "position_id": f"p{i}", "ticker": "T", "due_ts": i})
        k = rng.choice(["none", "ok", "failed", "term", "transient1", "transientN", "twice"])
        if k == "ok":
            rows.append({"event": "cancel_ok", "order_id": oid})
        elif k == "failed":
            rows.append({"event": "cancel_failed", "order_id": oid})
        elif k == "term":
            rows.append({"event": "cancel_already_terminal", "order_id": oid})
        elif k == "transient1":
            rows.append({"event": "cancel_failed", "order_id": oid, "venue_transient": True})
        elif k == "transientN":
            rows += [{"event": "cancel_failed", "order_id": oid, "venue_transient": True}] * pol.SWEEP_MAX_TRANSIENT
        elif k == "twice":
            rows.append({"event": "cancel_scheduled", "order_id": oid, "position_id": "later", "ticker": "T", "due_ts": 999})
        rows.append({"event": "decide", "order_id": oid, "note": "x"})
    return rows


def test_equal_to_reference_on_shuffled_logs(tmp_path):
    for seed in range(25):
        rng = random.Random(seed)
        rows = _rows(rng)
        rng.shuffle(rows)  # done-before-scheduled and scheduled-twice orders included
        p = tmp_path / f"l{seed}.jsonl"
        lines = [json.dumps(r) for r in rows]
        lines.insert(3, "{torn")
        p.write_text("\n".join(lines) + "\n")
        assert pol.pending_cancels(p) == pending_cancels_reference(p)


def test_missing_log_is_empty(tmp_path):
    assert pol.pending_cancels(tmp_path / "none.jsonl") == {}
