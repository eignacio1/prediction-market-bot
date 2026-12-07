"""W150.3 (B-196, D14): earned-leaf taker orders are outside H-EXEC-4's judged population from Look 3, proved END TO END.

The cut lives in ``ab_read.look_3_cut`` (W148.1), which ``scripts/look_3_cut.py`` (the Look 3 export) calls. No new filter is added; these
tests run the real script ``main`` with only the venue pull (``fj.run``) and the demo client replaced by fixtures, and assert:
  (1) with 6 taker orders added, the header counts them (look_3_cut.dropped_earned_leaf_taker == 6) and every exported row is
      byte-identical to the run without them - with no switch recorded AND with one;
  (2) the ``placement`` tag survives the REAL loader and join (load_placed -> join_orders), so the cut sees it on production records;
  (3) the Look 2 export script never sees ``placement`` at all (its COLS), so the exclusion cannot touch Look 2.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(Path(__file__).parent))

import pytest  # noqa: E402

import look_3_cut as l3  # noqa: E402
import exec_fills_export as ee  # noqa: E402
import arm_orders_read as aor  # noqa: E402
from prediction_market_bot.c5_execution.placement import ab_read as ar  # noqa: E402
from prediction_market_bot.c5_execution.placement import fill_join as fj  # noqa: E402
from prediction_market_bot.decision_trees import earned_leaf_taker as elt  # noqa: E402

T = "2026-12-15T00:00:00Z"
BEFORE, AFTER = "2026-12-14T12:00:00+00:00", "2026-12-15T06:00:00+00:00"
FILL_TS = "2026-12-14T13:00:00+00:00"        # after the H-EXEC-4 freeze (2026-11-20T20:00Z): exported
N_TAKER = 6
LEAF_SERIES = "KXNFLSPREAD"


def order(i, *, placement="rest_touch", ts=BEFORE, filled=True, series="KXNBASPREAD"):
    return {"order_id": f"O{i}", "arm": "RIDE", "sport": "NFL" if placement == elt.PLACEMENT else "NBA", "ts": ts,
            "ticker": f"{series}-G{i}-AAA5", "series": series, "side": "yes", "hours": 3.0 + i, "placement": placement,
            "filled": filled, "contracts": 1.0 if filled else 0.0, "fill_price": 0.4 if filled else None,
            "fee_per_contract": 0.01 if filled else None, "won": bool(i % 2) if filled else None,
            "fill_ts": FILL_TS if filled else None}


def base_records():
    return [order(i) for i in range(10)]


def taker_records():
    return [order(100 + i, placement=elt.PLACEMENT, series=LEAF_SERIES) for i in range(N_TAKER)]


class FakeClient:
    _get = staticmethod(lambda *a, **k: {})


def run_main(monkeypatch, capsys, tmp_path, records, *, switch):
    """Run look_3_cut.main with the venue pull replaced by ``records``; returns (exit code, header dict, row lines)."""
    log = tmp_path / "orders.jsonl"
    rows = [{"event": "arm_order", "ok": True, "order_id": r["order_id"], "ts": r["ts"]} for r in records]
    if switch:  # every order carries the switch fields the recorded request names (placed before T_switch: kept by the ts cut)
        for row, r in zip(rows, records):  # the taker module never writes ab fields (test_w148_1), so its log rows carry none
            if r["placement"] != elt.PLACEMENT:
                row.update(ab_arm=None, T_switch=T, ab_game=None)
        req = tmp_path / "SWITCH_REQUEST.md"
        req.write_text(f"T_switch: {T}\n")
        monkeypatch.setattr(ar, "SWITCH_REQUEST", req)
    else:
        monkeypatch.setattr(ar, "SWITCH_REQUEST", tmp_path / "no_request.md")
    log.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    monkeypatch.setattr(ee, "LOG", log)
    monkeypatch.setattr(aor, "demo_client", lambda: (FakeClient(), None))
    monkeypatch.setattr(fj, "load_placed", lambda path: ([{"order_id": r["order_id"]} for r in records], {}))
    monkeypatch.setattr(fj, "run", lambda orders, get: {"records": records, "read_utc": "2026-12-15T10:00:00Z", "horizon": {"fixture": True}})
    code = l3.main()
    lines = capsys.readouterr().out.splitlines()
    return code, json.loads(lines[0]), lines[1:]


@pytest.mark.parametrize("switch", [False, True], ids=["no_switch_recorded", "switch_recorded"])
def test_look_3_export_drops_and_counts_six_taker_orders_rows_byte_identical(monkeypatch, capsys, tmp_path, switch):
    base = base_records()
    code0, head0, rows0 = run_main(monkeypatch, capsys, tmp_path, base, switch=switch)
    code1, head1, rows1 = run_main(monkeypatch, capsys, tmp_path, base + taker_records(), switch=switch)
    assert code0 == code1 == 0
    assert rows0 and rows1 == rows0                                          # byte-identical export rows (the string lines themselves)
    assert head1["look_3_cut"]["dropped_earned_leaf_taker"] == N_TAKER      # the header's count, nested under look_3_cut
    assert head1["look_3_cut"]["dropped_earned_leaf_taker_filled"] == N_TAKER
    assert "dropped_earned_leaf_taker" not in head0["look_3_cut"]            # no taker orders -> no key, nothing else moves
    strip = lambda h: {k: v for k, v in h["look_3_cut"].items() if not k.startswith("dropped_earned_leaf_taker")}  # noqa: E731
    assert strip(head1) == strip(head0)
    for k in ("rows", "row_bytes", "forward_filled", "fits_bridge_cap", "cols"):
        assert head1[k] == head0[k], k
    assert not any(LEAF_SERIES in x for x in rows1)                          # not one taker row on the wire


def test_taker_orders_after_t_switch_are_counted_once_not_twice(monkeypatch, capsys, tmp_path):
    """A taker order placed after T_switch is dropped by the taker rule first, so it is counted as a taker drop and not also by timestamp."""
    late_taker = [order(200 + i, placement=elt.PLACEMENT, series=LEAF_SERIES, ts=AFTER) for i in range(N_TAKER)]
    base = base_records()
    _, head0, rows0 = run_main(monkeypatch, capsys, tmp_path, base, switch=True)
    _, head1, rows1 = run_main(monkeypatch, capsys, tmp_path, base + late_taker, switch=True)
    assert rows1 == rows0
    assert head1["look_3_cut"]["dropped_earned_leaf_taker"] == N_TAKER
    assert head1["look_3_cut"]["dropped_by_ts"] == head0["look_3_cut"]["dropped_by_ts"]


def test_the_placement_tag_survives_the_real_loader_and_join(tmp_path):
    """The cut keys on records' ``placement``. Prove production records carry it: real log -> fill_join.load_placed -> join_orders."""
    from datetime import datetime, timezone
    now = datetime(2026, 12, 15, 10, tzinfo=timezone.utc)
    log = tmp_path / "orders.jsonl"
    rows = []
    for i in range(N_TAKER + 4):
        tag = elt.PLACEMENT if i < N_TAKER else "rest_touch"
        rows.append({"event": "arm_order", "ok": True, "order_id": f"R{i}", "ts": "2026-12-09T12:00:00+00:00", "arm": "RIDE",
                     "sport": "NFL", "leaf_id": "L", "ticker": f"{LEAF_SERIES}-G{i}-AAA5", "side": "yes", "entry_price": 0.12,
                     "stake_usd": 5.0, "placement": tag, "hours_to_start": 4.0, "client_order_id": "dropped-by-slimming"})
    log.write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    orders, _ = fj.load_placed(log)
    recs = fj.join_orders(orders, {"fills": [], "complete": True, "oldest": None}, lambda tk: None, now)
    assert len(recs) == N_TAKER + 4
    assert sum(r["placement"] == elt.PLACEMENT for r in recs) == N_TAKER
    kept, info = ar.look_3_cut(recs, {}, None)
    assert info["dropped_earned_leaf_taker"] == N_TAKER and len(kept) == 4
    assert all(r["placement"] != elt.PLACEMENT for r in kept)


def test_look_2_export_never_carries_placement():
    """exec_fills_export.COLS has no placement, and its record shape (to_record) cannot hold the tag: Look 2's reader cannot filter on it,
    and the amendment excludes the orders from Look 3 only (no such order can exist before 2026-12-08T10:00Z)."""
    assert "placement" not in ee.COLS and "placement" not in ee.FIELDS
    assert "placement" not in ee.to_record(["RIDE", 3.0, 0.4, 0.01, True, FILL_TS, "KXNBASPREAD-G1-AAA5"])
