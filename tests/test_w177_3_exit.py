"""W177.3: exit rules, the reduce-only close, and the exit manager (double run, partial fill, unreadable venue)."""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(REPO / "src"), str(REPO / "scripts")]

import run_exit_manager as em  # noqa: E402
from prediction_market_bot.c5_execution import kalshi_client as kc  # noqa: E402
from prediction_market_bot.c5_execution import kill_switch_state as ksw  # noqa: E402
from prediction_market_bot.decision_trees import exit_rules as xr  # noqa: E402

NOW = datetime(2026, 12, 24, 20, 0, tzinfo=timezone.utc)
INJ = REPO / "12_EXPLORATORY" / "20261013_nba_games_availability" / "inj2026"


# ---- rules

def test_every_rule_holds_without_a_bid_and_hold_always_holds():
    for name, rule in xr.RULES.items():
        d = xr.evaluate(rule, entry=0.5, contracts=4, bid=None)
        assert d.action == xr.HOLD, name
    assert xr.evaluate(xr.RULES["hold"], entry=0.5, contracts=4, bid=0.01).action == xr.HOLD


def test_stop_and_take():
    assert xr.evaluate(xr.RULES["stop19"], entry=0.60, contracts=3, bid=0.41).action == xr.OUT
    assert xr.evaluate(xr.RULES["stop19"], entry=0.60, contracts=3, bid=0.42).action == xr.HOLD
    d = xr.evaluate(xr.RULES["take70"], entry=0.30, contracts=10, bid=0.72, whole=True)
    assert (d.action, d.contracts, d.mark) == (xr.TRIM, 7.0, "trimmed")
    assert xr.evaluate(xr.RULES["take70"], entry=0.30, contracts=10, bid=0.72, done=("trimmed",)).action == xr.HOLD
    assert xr.evaluate(xr.RULES["take70"], entry=0.68, contracts=10, bid=0.72).action == xr.HOLD


# ---- reason is dead, on a real 2025-26 report day

def _flip_to_out():
    """(day, t0, t1, player): a player Questionable at one report and Out at a later one the same day."""
    for f in sorted(INJ.glob("inj_*.json")):
        day = json.loads(f.read_text())
        times = sorted(day)
        for i, t0 in enumerate(times):
            for t1 in times[i + 1:]:
                for p, s in day[t0].items():
                    if s == "Questionable" and day[t1].get(p) == "Out":
                        return f.stem[4:], t0, t1, p
    raise AssertionError("no Questionable to Out in the saved reports")


def test_reason_dead_on_a_real_report():
    day, t0, t1, player = _flip_to_out()
    order = {"side": "yes", "limit": 0.40, "ts": f"{day}T{t0}:00Z", "team": "AAA", "who_out": [], "reasons": []}
    later = [{"team": "AAA", "player": player, "status": "out", "report_at": f"{day}T{t1}:00Z"}]
    assert xr.reason_dead(order, latest_who_out=later, own_bid=0.42, own_ask=0.44) == f"{player} is now out"
    assert xr.reason_dead(dict(order, team="BBB"), latest_who_out=later, own_bid=0.42, own_ask=0.44) is None
    assert xr.reason_dead(order, latest_who_out=None, own_bid=None, own_ask=None) is None          # unknown holds
    assert "below" in xr.reason_dead(order, latest_who_out=None, own_bid=0.30, own_ask=0.34)


def test_reason_dead_when_the_absent_player_returns():
    day, t0, t1, player = _flip_to_out()
    was = [{"team": "BBB", "player": player, "status": "out", "report_at": f"{day}T{t0}:00Z"}]
    order = {"side": "yes", "limit": 0.40, "ts": f"{day}T{t0}:30Z", "team": "AAA", "who_out": was,
             "reasons": [{"name": "key_player_out", "side": "yes", "words": f"{player} is out"}]}
    newer = [{"team": "BBB", "player": "someone else", "status": "out", "report_at": f"{day}T{t1}:00Z"}]
    assert xr.reason_dead(order, latest_who_out=newer, own_bid=0.45, own_ask=0.47) == f"{player} is back"
    assert xr.reason_dead(order, latest_who_out=was, own_bid=0.45, own_ask=0.47) is None            # no newer report


# ---- the close order

def _client(monkeypatch, reply=None, halt=None):
    c = kc.KalshiMarketClient("k" * 20, private_key=object())
    sent = []
    monkeypatch.setattr(c, "_post", lambda path, body: sent.append((path, body)) or (True, reply or {"order_id": "c1", "fill_count": "3.00"}))
    monkeypatch.setattr(ksw, "halt_reason", lambda *a, **k: halt)
    return c, sent


def test_close_is_reduce_only_ioc_for_the_exact_count(monkeypatch):
    c, sent = _client(monkeypatch)
    o = c.close_position("T", "yes", 3, 0.05)
    b = sent[0][1]
    assert (b["side"], b["count"], b["price"], b["reduce_only"], b["time_in_force"]) == ("ask", "3.00", "0.05", True, "immediate_or_cancel")
    assert o.ok and o.contracts == 3 and o.status == "executed"
    c.close_position("T", "no", 3, 0.30)
    assert (sent[1][1]["side"], sent[1][1]["price"]) == ("bid", "0.70")


def test_close_is_stopped_by_the_kill_switch_and_bad_input(monkeypatch):
    c, sent = _client(monkeypatch, halt="kill_switch_flag:x")
    assert not c.close_position("T", "yes", 3, 0.5).ok and not sent
    c, sent = _client(monkeypatch)
    for args in (("T", "yes", 0, 0.5), ("T", "yes", 2.5, 0.5), ("T", "maybe", 2, 0.5), ("T", "yes", 2, 0.0)):
        assert not c.close_position(*args).ok
    assert not sent


# ---- the manager

class Venue:
    def __init__(self, orders, positions, bid=0.20, ask=0.22, fill=None, unreadable=()):
        self.orders, self.positions, self.bid, self.ask = orders, positions, bid, ask
        self.fill, self.unreadable = fill, set(unreadable)
        self.closed, self.cancelled = [], []

    def get_order(self, oid):
        if "order" in self.unreadable:
            return False, {"error": "HTTP 500"}
        filled, left, status = self.orders[oid]
        return True, {"order": {"status": status, "fill_count_fp": f"{filled}.00", "remaining_count_fp": f"{left}.00"}}

    def _get(self, path, params, authenticated=False):
        if "position" in self.unreadable:
            return False, {"error": "HTTP 500"}
        return True, {"market_positions": [{"ticker": params["ticker"], "position_fp": str(self.positions.get(params["ticker"], 0))}]}

    def get_demo_market_book(self, ticker):
        if "book" in self.unreadable:
            return False, {}
        return True, {"yes_bid": self.bid, "yes_ask": self.ask}

    def cancel_order(self, oid, market_ticker=None):
        self.cancelled.append(oid)
        return True, {}

    def close_position(self, ticker, side, n, bid, client_order_id=None, band=None):
        self.closed.append((ticker, side, n, bid))
        got = n if self.fill is None else self.fill
        self.positions[ticker] = self.positions.get(ticker, 0) - (got if side == "yes" else -got)
        return kc.KalshiOrder(True, "x1", client_order_id, ticker, side, got, 20, 0.0, "executed" if got == n else "partial")


def _order(oid, ticker="KXNBAGAME-26DEC24AAABBB-AAA", side="yes", price=0.50, **kw):
    return {"event": "arm_order", "ok": True, "order_id": oid, "ticker": ticker, "side": side, "price_yes": price,
            "ts": "2026-12-24T18:00:00Z", "event_ticker": ticker.rsplit("-", 1)[0], **kw}


def _log(root, stream, rows):
    p = root / em.STREAMS.get(stream, stream) / "orders.jsonl"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("".join(json.dumps(r) + "\n" for r in rows))
    return p


def _rows(root):
    return [json.loads(x) for x in (root / "exit_manager" / "decisions.jsonl").read_text().splitlines()]


@pytest.fixture
def stop_rule(monkeypatch, tmp_path):
    monkeypatch.setitem(xr.RULE_MAP, "favourite", "stop19")
    monkeypatch.setattr(ksw, "halt_reason", lambda *a, **k: None)
    monkeypatch.setattr(em.pol, "log_path", lambda: tmp_path / "flat.jsonl")
    return tmp_path


def test_log_mode_sends_nothing_and_on_mode_closes_once(stop_rule):
    root = stop_rule
    _log(root, "props", [_order("a")])
    v = Venue({"a": (10, 0, "executed")}, {"KXNBAGAME-26DEC24AAABBB-AAA": 10})
    em.run(v, NOW, em.LOG, ["props"], root)
    assert not v.closed and not v.cancelled and _rows(root)[-1]["action"] == xr.OUT
    em.run(v, NOW, em.ON, ["props"], root)
    assert v.closed == [("KXNBAGAME-26DEC24AAABBB-AAA", "yes", 10, 0.20)]
    v.positions["KXNBAGAME-26DEC24AAABBB-AAA"] = 10          # even if the venue still shows the position
    em.run(v, NOW, em.ON, ["props"], root)
    assert len(v.closed) == 1 and "already sent" in _rows(root)[-1]["reason"]


def test_partial_fill_never_sells_more_than_held_and_is_not_resent(stop_rule):
    root = stop_rule
    _log(root, "props", [_order("a")])
    v = Venue({"a": (6, 4, "resting")}, {"KXNBAGAME-26DEC24AAABBB-AAA": 6}, fill=2)
    em.run(v, NOW, em.ON, ["props"], root)
    assert v.cancelled == ["a"] and v.closed[0][2] == 6
    row = _rows(root)[-1]
    assert row["sent"]["filled"] == 2 and row["sent"]["close"] == "partial"
    v.orders["a"] = (6, 0, "canceled")
    em.run(v, NOW, em.ON, ["props"], root)
    assert len(v.closed) == 1 and _rows(root)[-1]["held_contracts"] == 4


@pytest.mark.parametrize("what", ["order", "position", "book"])
def test_unreadable_venue_holds(stop_rule, what):
    root = stop_rule
    _log(root, "props", [_order("a")])
    v = Venue({"a": (10, 0, "executed")}, {"KXNBAGAME-26DEC24AAABBB-AAA": 10}, unreadable=[what])
    em.run(v, NOW, em.ON, ["props"], root)
    assert not v.closed and not v.cancelled and _rows(root)[-1]["action"] == xr.HOLD


def test_shared_ticker_untested_series_and_kill_switch_are_not_sold(stop_rule, monkeypatch):
    root = stop_rule
    prop = "KXNBAPTS-26DEC24AAABBB-X-10"
    _log(root, "props", [_order("a"), _order("p", ticker=prop)])
    _log(root, "arm_orders", [_order("z")])
    v = Venue({"a": (5, 0, "executed"), "p": (5, 0, "executed")}, {"KXNBAGAME-26DEC24AAABBB-AAA": 10, prop: 5})
    em.run(v, NOW, em.ON, ["props"], root)
    assert not v.closed
    assert {r["ticker"]: r["action"] for r in _rows(root)} == {"KXNBAGAME-26DEC24AAABBB-AAA": xr.HOLD, prop: xr.HOLD}
    (root / "arm_orders" / "orders.jsonl").write_text("")
    monkeypatch.setattr(ksw, "halt_reason", lambda *a, **k: "kill_switch_flag:x")
    em.run(v, NOW, em.ON, ["props"], root)
    assert not v.closed and not v.cancelled


def test_off_by_default_and_arm_orders_cannot_be_named(monkeypatch, capsys):
    monkeypatch.delenv(em.MODE_ENV, raising=False)
    monkeypatch.setenv(em.STREAMS_ENV, "arm_orders,props")
    assert em.mode() == em.OFF and em.streams() == ["props"]
    assert em.main([], client=object()) == 0 and "nothing sent" in capsys.readouterr().out


def test_saved_log_gives_exactly_one_decision_per_open_bet(tmp_path):
    p = _log(tmp_path, "props", [_order("a"), _order("b"), _order("c", ticker="KXNBAPTS-26DEC24AAABBB-X-10"),
                                 _order("d", side="no"), _order("e", ticker="KXNBAPTS-26DEC24AAABBB-Y-10"),
                                 {"event": "x_cancel", "order_id": "e", "ok": True, "ticker": "KXNBAPTS-26DEC24AAABBB-Y-10"},
                                 {"event": "arm_skip", "ticker": "KXNBAPTS-26DEC24AAABBB-Z-10"}])
    got = em.saved_decisions(p, NOW)
    keys = [(d["ticker"], d["side"]) for d in got]
    assert len(keys) == len(set(keys)) == 4
