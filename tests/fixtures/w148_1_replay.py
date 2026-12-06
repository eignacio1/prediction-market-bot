"""W148.1: a fixed replay of a day of arm-order rows for arm_orders.act, used (a) to record the golden under origin/main's code BEFORE
this change (tests/fixtures/w148_1_off_golden.json) and (b) by tests/test_w148_1_earned_leaf_taker.py to prove that with the switch OFF
every order field is byte-identical to that golden.

The slate is the W144.3 slate (32 NBA / NHL rows) plus 8 NFL rows: the earned leaf's RIDE rows (one favouring NO, one favouring YES),
its neighbour leaf, the leaf with a FADE arm, a non-per-leaf NFL row, the leaf id on an NBA row, and a leaf row at a wide book.
Uses only API that exists on origin/main (arm_orders.act, pol.*, ao.is_nfl_per_leaf), so it runs against the old code to record the golden:
    PYTHONPATH=<export of origin/main src> python tests/fixtures/w148_1_replay.py <out.json>
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).parent))
import w144_3_replay as base  # noqa: E402

NOW = datetime(2026, 12, 9, 1, 0, 0, tzinfo=timezone.utc)   # after the taker's NOT_BEFORE (2026-12-08T10:00Z)
LEAF = "NFL|NFL_SPREAD|T3|4|down"


def nfl_rows():
    def row(i, series, game, bid, ask, arm, side, leaf, reason, sport="NFL"):
        mid = round((bid + ask) / 2, 4)
        return {"run_id": f"n{i}", "market_ticker": f"{series}-{game}-T{i}", "event_ticker": f"{series}-{game}", "sport": sport,
                "market_type": "NFL_SPREAD", "band": "T3", "mid": mid, "yes_bid": bid, "yes_ask": ask, "p_yes": 0.5,
                "horizon_hours_to_start": 30, "ts_utc": "2026-12-09T00:59:30Z", "start_time_utc": "2026-12-10T01:15:00Z",
                "router": {"branch": arm, "arm": arm, "side": side, "leaf_id": leaf, "tier": "T3", "filters_fired": ["rest"], "reason": reason}}
    return [
        row(1, "KXNFLSPREAD", "26DEC14BUFNYJ", 0.11, 0.13, "RIDE", "no", LEAF, "leaf_arm:RIDE"),                    # the leaf, favours NO
        row(2, "KXNFLSPREAD", "26DEC14KCDEN", 0.87, 0.89, "RIDE", "yes", LEAF, "leaf_arm:RIDE"),                    # the leaf, favours YES
        row(3, "KXNFLSPREAD", "26DEC14DALPHI", 0.11, 0.13, "RIDE", "no", "NFL|NFL_SPREAD|T3|4|up", "leaf_arm:RIDE"),  # a neighbour leaf
        row(4, "KXNFLSPREAD", "26DEC14GBCHI", 0.11, 0.13, "FADE", "yes", LEAF, "leaf_arm:FADE"),                     # the leaf id, a different arm
        row(5, "KXNFLSPREAD", "26DEC14SEALAR", 0.11, 0.13, "RIDE", "no", None, "tree:RIDE"),                         # NFL, not per-leaf
        row(6, "KXNBASPREAD", "26DEC14LALBOS", 0.11, 0.13, "RIDE", "no", LEAF, "leaf_arm:RIDE", sport="NBA"),        # the leaf id on another sport
        row(7, "KXNFLSPREAD", "26DEC14MIAATL", 0.80, 0.90, "RIDE", "yes", LEAF, "leaf_arm:RIDE"),                    # the leaf, a 10c-wide book
        row(8, "KXNFLSPREAD", "26DEC14PITCLE", 0.12, 0.14, "RIDE", "no", LEAF, "leaf_arm:RIDE"),                     # the leaf again (another game)
    ]


def replay(ao, monkeypatch, switches, tmp_path, lifted=False, now=NOW, skip=None):
    """Run the slate through ao.act with ``switches`` as the effective switch values. ``lifted`` models SW-10 D3's lift of the NFL
    per-leaf withholding (as shipped, the withholding returns before any placement). ``skip`` = {ticker: reason} for cap_reason."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    cancels, rows = [], base.slate() + nfl_rows()
    book = {r["market_ticker"]: r for r in rows}
    monkeypatch.setattr(ao.pol, "switch_value", lambda n: switches.get(n, ""))
    monkeypatch.setattr(ao, "demo_host_ok", lambda: True)
    monkeypatch.setattr(ao.ksw, "halt_reason", lambda band_name=None: None)
    monkeypatch.setattr(ao.pol, "listing_skip_reason", lambda c, t: None)
    monkeypatch.setattr(ao.pol, "cash_skip_reason", lambda c, s: None)
    monkeypatch.setattr(ao.pol, "schedule_cancel", lambda *a, **k: cancels.append([str(x) for x in a[1:]] + [repr(k)]))
    monkeypatch.setattr(ao.pol, "decide", lambda c, t, d, mid, rid: SimpleNamespace(
        action="SUBMIT", mid_price=book[t]["yes_bid"] if d.lower() == "yes" else book[t]["yes_ask"], reason="ok",
        meta={"yes_bid": book[t]["yes_bid"], "yes_ask": book[t]["yes_ask"]}))
    monkeypatch.setattr(ao, "feed_exposure_gate", lambda p=None: None)
    monkeypatch.setattr(ao, "size_for", lambda arm, cell, ctx: 1.0)
    if lifted:
        monkeypatch.setattr(ao, "is_nfl_per_leaf", lambda row, router: False)
    if skip:
        real = ao.cap_reason
        monkeypatch.setattr(ao, "cap_reason", lambda ev, stake, day, path=None, caps=None: skip.get(ev) or real(ev, stake, day, path, caps))
    cl = base.FakeClient()
    results = [base._strip(ao.act(r, cl, log=tmp_path / "o.jsonl", now=now)) for r in rows]
    return json.loads(json.dumps({"results": results, "calls": cl.calls, "cancels": cancels}, default=str, sort_keys=True))


if __name__ == "__main__":  # record the golden: run under the PRE-change code
    import tempfile

    import pytest
    from prediction_market_bot.decision_trees import arm_orders as ao

    out = {}
    for name, lifted in (("shipped", False), ("lifted", True)):
        mp = pytest.MonkeyPatch()
        try:
            out[name] = replay(ao, mp, {"ARM_ORDERS": "on"}, Path(tempfile.mkdtemp()) / name, lifted=lifted)
        finally:
            mp.undo()
    Path(sys.argv[1]).write_text(json.dumps(out, sort_keys=True, indent=1))
    print({k: len(v["results"]) for k, v in out.items()}, file=sys.stderr)
