"""W153.2: order_attribution_read - per day x sport x family x arm x placement counts from the order and cancel logs only."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import order_attribution_read as oar  # noqa: E402


def order(i, ts, ticker="KXNBASPREAD-26DEC07AAA-X", side="yes", price=0.40, bid=0.40, ask=0.44, arm="FADE", placement="rest_touch"):
    return {"event": "arm_order", "ok": True, "order_id": f"O{i}", "ts": ts, "ticker": ticker, "sport": "NBA", "side": side,
            "price_yes": price, "arm": arm, "placement": placement, "book_at_submit": {"yes_bid": bid, "yes_ask": ask}}


def write(p, rows):
    p.write_text("\n".join(json.dumps(r) for r in rows) + "\n")


def test_dist_is_signed_from_own_touch():
    assert oar.dist_cents("yes", 0.40, {"yes_bid": 0.40, "yes_ask": 0.44}) == 0.0
    assert oar.dist_cents("yes", 0.42, {"yes_bid": 0.40, "yes_ask": 0.44}) == 2.0      # above the bid: toward crossing
    assert oar.dist_cents("no", 0.44, {"yes_bid": 0.40, "yes_ask": 0.44}) == 0.0       # NO rests on the ask
    assert oar.dist_cents("no", 0.41, {"yes_bid": 0.40, "yes_ask": 0.44}) == 3.0
    assert oar.dist_cents("yes", None, {}) is None


def test_attribution_counts_and_buckets(tmp_path, capsys):
    o, c = tmp_path / "o.jsonl", tmp_path / "c.jsonl"
    write(o, [order(1, "2026-12-06T10:00:00+00:00"), order(2, "2026-12-06T10:01:00+00:00", price=0.41),
              order(3, "2026-12-07T10:00:00+00:00"), order(4, "2026-12-07T11:00:00+00:00"), order(5, "2026-12-07T12:00:00+00:00"),
              {**order(6, "2026-12-07T13:00:00+00:00"), "ok": False}, order(7, "2026-10-01T00:00:00+00:00")])
    write(c, [{"event": "cancel_ok", "order_id": "O1", "ts": "2026-12-06T10:01:02+00:00"},
              {"event": "cancel_already_terminal", "order_id": "O2", "ts": "2026-12-06T10:01:10+00:00", "order_status": "executed"},
              {"event": "cancel_already_terminal", "order_id": "O3", "ts": "2026-12-07T10:02:00+00:00", "order_status": "expired"},
              {"event": "cancel_failed", "order_id": "O4", "ts": "2026-12-07T11:01:00+00:00"}])
    orders = oar.load_orders(o)
    assert set(orders) == {"O1", "O2", "O3", "O4", "O5"}      # not-ok and pre-epoch dropped
    cancels = oar.load_cancels(c, set(orders))
    cells, nd, nl = oar.aggregate(orders, cancels, {"O2"})     # venue says O2 filled
    d6 = cells[("2026-12-06", "NBA", "spread", "FADE", "rest_touch")]
    assert (d6["sent"], d6["filled"], d6["cancelled"]) == (2, 1, 1)
    d7 = cells[("2026-12-07", "NBA", "spread", "FADE", "rest_touch")]
    assert (d7["sent"], d7["ended"], d7["cancel_failed"], d7["no_cancel_row"]) == (3, 1, 1, 1)
    k6 = ("2026-12-06", "NBA", "spread", "FADE", "rest_touch")
    assert nl[k6] == {"(30,65]s": 1}                           # 62 s cancel delay on the one non-fill
    assert nd[k6] == {"<=0c": 1}
    assert sum(v["sent"] for v in cells.values()) == sum(v["filled"] + sum(v[x] for x in oar.NF) for v in cells.values())


def test_local_proxy_when_no_venue(tmp_path):
    o, c = tmp_path / "o.jsonl", tmp_path / "c.jsonl"
    write(o, [order(1, "2026-12-06T10:00:00+00:00")])
    write(c, [{"event": "cancel_already_terminal", "order_id": "O1", "ts": "2026-12-06T10:00:30+00:00", "order_status": "executed"}])
    orders = oar.load_orders(o)
    cells, _, _ = oar.aggregate(orders, oar.load_cancels(c, set(orders)), None)
    assert list(cells.values())[0]["filled"] == 1


def test_output_reads_no_outcome_and_fits_bridge(tmp_path, capsys):
    o, c = tmp_path / "o.jsonl", tmp_path / "c.jsonl"
    rows = [{**order(i, f"2026-12-{1 + i % 8:02d}T10:00:00+00:00", arm=f"A{i % 40}"), "won": True, "market_result": "yes"} for i in range(4000)]
    write(o, rows)
    write(c, [])
    assert oar.main(["--orders", str(o), "--policy", str(c), "--no-venue", "--since", "2026-12-01"]) == 0
    out = capsys.readouterr().out
    assert len(out.encode()) < 60_000
    assert "won=" not in out and "market_result" not in out and "won:" not in out
    src = Path(oar.__file__).read_text()
    for banned in ("pull_settlements", 'get("won")', 'get("market_result")'):
        assert banned not in src


def test_local_filled_cross_check_catches_a_blind_venue_pull(tmp_path):
    o, c = tmp_path / "o.jsonl", tmp_path / "c.jsonl"
    write(o, [order(1, "2026-12-06T10:00:00+00:00"), order(2, "2026-12-06T10:01:00+00:00"), order(3, "2026-12-06T10:02:00+00:00")])
    write(c, [{"event": "cancel_already_terminal", "order_id": "O1", "ts": "2026-12-06T10:01:00+00:00", "order_status": "executed"},
              {"event": "cancel_ok", "order_id": "O2", "ts": "2026-12-06T10:02:00+00:00", "response": {"order": {"fill_count": 2}}},
              {"event": "cancel_ok", "order_id": "O3", "ts": "2026-12-06T10:03:00+00:00", "response": {"order": {"fill_count": 0}}}])
    orders = oar.load_orders(o)
    cells, _, _ = oar.aggregate(orders, oar.load_cancels(c, set(orders)), set())   # a venue pull that returned no fills at all
    k = ("2026-12-06", "NBA", "spread", "FADE", "rest_touch")
    assert cells[k]["filled"] == 0 and cells[k]["local_filled"] == 2


def test_context_blocks_split_by_hours_and_spread(tmp_path):
    o = tmp_path / "o.jsonl"
    rows = [{**order(1, "2026-12-06T10:00:00+00:00"), "hours_to_start": 1.0},
            {**order(2, "2026-12-06T10:01:00+00:00"), "hours_to_start": 20.0, "book_at_submit": {"yes_bid": 0.40, "yes_ask": 0.50}}]
    write(o, rows)
    orders = oar.load_orders(o)
    ctx = oar.by_context(orders, {}, {"O1"})
    assert ctx[("2026-12-06", "h:<=2h")] == [1, 1] and ctx[("2026-12-06", "h:(12,24]h")] == [1, 0]
    assert ctx[("2026-12-06", "s:(2,4]c")] == [1, 1] and ctx[("2026-12-06", "s:>4c")] == [1, 0]
    assert "PER DAY x CONTEXT" in oar.render_context(ctx)
