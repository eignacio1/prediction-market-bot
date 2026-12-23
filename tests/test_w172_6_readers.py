"""W172.6: GG-2024 (the order trace reads the complete fill join) and GG-2065 (the tree page parser reads every fill-join row)."""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
for p in (REPO / "src", REPO / "scripts", REPO / "tests"):
    sys.path.insert(0, str(p))

import d6_read  # noqa: E402
import d6_trace_read as tr  # noqa: E402
import visual_tree_data as vtd  # noqa: E402

BODY = ("placed {p}  unres 0  filled {f} (full {f}/part 0) rate 0.500 n{p} | settled 1 E2 {b}/{a} (n2) | "
        "E3 win fills - n0 vs non-fills - n0")


def _text():
    def line(head, p, f, b="0.0100", a="-0.0100"):
        return head + " " + BODY.format(p=p, f=f, b=b, a=a)
    return "\n".join(["- ran: 2026-12-23T00:00:00Z on box", "- exit code: 0", "```", "fill join 2026-12-23T00:00:00Z  epoch 2026-11-06T01:03:42Z",
                      line("ALL all", 10, 4), line("NFL", 6, 3), line("TAKER NFL spread earned-leaf taker", 2, 2, "-", "-"), "```"])


def test_parser_reads_the_earned_leaf_row_as_its_own_row():
    from distance_to_optimum import _RAN_RE, _EXIT_RE
    text = _text()
    assert _RAN_RE.search(text) and _EXIT_RE.search(text), "fixture must carry the box header"
    out = vtd._parse_fill_join(text)
    assert out["ALL"]["placed"] == 10 and out["NFL"]["placed"] == 6 and out["NFL"]["filled"] == 3
    assert out["NFL"]["taker"] == [{"placed": 2, "filled": 2, "e2_gross": "-", "e2_net": "-", "e2_n": 2.0,
                                    "name": "NFL spread earned-leaf taker"}]


def test_trace_counts_every_order_past_the_listing_budget():
    orders = [{"event": "arm_order", "ok": True, "order_id": str(i), "ts": "2026-12-20T00:00:00Z"} for i in range(5)]
    answers = {"0": {"fills": 3.0}, "1": {"fills": 0.0}, "2": None, "3": {"fills": 1.0}, "4": {"fills": 0.0}}
    got = tr.order_layers(orders, lambda oid, tk: answers[oid], [1])
    assert len(got["L7_fill_lookups"]) == 1
    assert got["L7_orders_by_fill"] == {"filled": 2, "unfilled": 2, "unresolved": 1}


def test_trace_takes_fills_from_the_complete_join(monkeypatch, tmp_path):
    client = type("C", (), {"_get": staticmethod(lambda *a, **k: None)})()
    monkeypatch.setattr(tr.aor, "demo_client", lambda: (client, ""))
    monkeypatch.setattr(tr.aor, "make_fills_for", lambda rows: (_ for _ in ()).throw(AssertionError("per-order path used")))
    monkeypatch.setattr(d6_read, "join_fills_for", lambda log, get: ("join", {"fills_complete": False, "fills_error": "503"}))
    assert tr.fill_source(tmp_path / "o.jsonl", False) == ("join", "fills pull incomplete: 503")
    assert tr.fill_source(tmp_path / "o.jsonl", True)[0] is None
