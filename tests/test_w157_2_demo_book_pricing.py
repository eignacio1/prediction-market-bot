"""W157.2 (GG-2073, T-114): demo orders priced off the authenticated DEMO book behind DEMO_BOOK_PRICING (default OFF).

Golden tests: with the switch OFF (unset, or any value but ``demo_book``) behaviour is byte-identical to before: same getter,
same Decisions, same skip reasons, same meta keys, same order rows. With it ON the demo getter is the only book read; a failed or
empty demo book is a counted skip and production is never consulted. Everything is mocked; no network, no order."""
from __future__ import annotations

import inspect
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

_SRC = Path(__file__).parent.parent / "src"
if str(_SRC) not in sys.path:
    sys.path.insert(0, str(_SRC))
os.environ.setdefault("BOT_ENV", "paper")

from prediction_market_bot.c5_execution import demo_fill_policy as pol
from prediction_market_bot.c5_execution import kalshi_client as kc
from prediction_market_bot.c5_execution.kalshi_client import KalshiMarketClient
from prediction_market_bot.decision_trees import arm_orders as ao
from prediction_market_bot.decision_trees import props_arm_orders as pao


@pytest.fixture(autouse=True)
def _env(monkeypatch, tmp_path):
    for k in (pol.BOOK_PRICING_ENV, pol.SWITCH_ENV, pol.MAX_GAP_ENV):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.setenv(pol.OVERRIDE_FILE_ENV, str(tmp_path / "no_override.env"))  # absent file: nothing overrides
    monkeypatch.setenv(pol.LOG_ENV, str(tmp_path / "pol.jsonl"))


def _client(prod=(True, {"yes_bid": 0.40, "yes_ask": 0.44}), demo=(True, {"yes_bid": 0.30, "yes_ask": 0.34})):
    c = MagicMock()
    c.get_market_book.return_value = prod
    c.get_demo_market_book.return_value = demo
    return c


# --------------------------------------------------------------------------- OFF: golden, byte-identical
GOLDEN_OFF = [  # (prod book, direction, model mid) -> (action, mid_price, reason, meta)  [values produced by the git-HEAD (pre-W157.2) decide, float noise included]
    ((True, {"yes_bid": 0.40, "yes_ask": 0.44}), "yes", 0.42,
     ("SUBMIT", 0.40, "book_anchored_best_bid",
      {"yes_bid": 0.40, "yes_ask": 0.44, "model_mid": 0.42, "book_mid": 0.42000000000000004, "gap": 5.551115123125783e-17, "spread": 0.04,
       "yes_bid_size": None, "yes_ask_size": None})),
    ((True, {"yes_bid": 0.40, "yes_ask": 0.44, "yes_bid_size": 7.0, "yes_ask_size": 3.0}), "no", 0.42,
     ("SUBMIT", 0.44, "book_anchored_best_bid",
      {"yes_bid": 0.40, "yes_ask": 0.44, "model_mid": 0.42, "book_mid": 0.42000000000000004, "gap": 5.551115123125783e-17, "spread": 0.04,
       "yes_bid_size": 7.0, "yes_ask_size": 3.0})),
    ((True, {"yes_bid": 0.0, "yes_ask": 0.44}), "yes", 0.42, ("SKIP", 0.42, "one_sided_or_crossed_book", {"yes_bid": 0.0, "yes_ask": 0.44})),
    ((True, {"yes_bid": 0.44, "yes_ask": 0.40}), "yes", 0.42, ("SKIP", 0.42, "one_sided_or_crossed_book", {"yes_bid": 0.44, "yes_ask": 0.40})),
    ((False, {}), "yes", 0.42, ("SKIP", 0.42, "book_read_failed", {})),
]


@pytest.mark.parametrize("prod,direction,mid,want", GOLDEN_OFF)
def test_off_decide_is_byte_identical_and_never_touches_the_demo_getter(prod, direction, mid, want):
    c = _client(prod=prod)
    d = pol.decide(c, "T", direction, mid, "rid")
    assert (d.action, d.mid_price, d.reason, d.meta) == want
    c.get_market_book.assert_called_once_with("T")
    c.get_demo_market_book.assert_not_called()


def test_off_mid_gap_skip_is_unchanged_and_has_no_book_source():
    d = pol.decide(_client(), "T", "yes", 0.60, "rid")
    assert d.reason == "mid_gap_above_threshold" and "book_source" not in d.meta and d.meta["max_gap"] == 0.05


@pytest.mark.parametrize("val", ["", "on", "true", "demo", "DEMO_BOOK", "demo_book ", "1", "production"])
def test_anything_but_the_exact_value_is_off(monkeypatch, val):
    monkeypatch.setenv(pol.BOOK_PRICING_ENV, val)
    if val.strip() == "demo_book":      # switch_value strips, like every switch here: the trailing-space form is the exact value
        assert pol.book_pricing_on()
        return
    assert not pol.book_pricing_on()
    c = _client()
    pol.decide(c, "T", "yes", 0.42, "rid")
    c.get_demo_market_book.assert_not_called()


def test_override_file_beats_environment(monkeypatch, tmp_path):
    f = tmp_path / "ov.env"
    monkeypatch.setenv(pol.OVERRIDE_FILE_ENV, str(f))
    monkeypatch.setenv(pol.BOOK_PRICING_ENV, "demo_book")
    f.write_text("DEMO_BOOK_PRICING=off\n")
    assert not pol.book_pricing_on()
    f.write_text("# x\n")
    assert pol.book_pricing_on()


def test_the_production_getter_is_unchanged_and_still_production():
    """The W156.5 pin, kept: ``get_market_book`` has no authenticated=True and goes through the production ``_get``."""
    src = inspect.getsource(KalshiMarketClient.get_market_book)
    assert "authenticated=True" not in src and "self._get(" in src
    assert "get_market_book" in inspect.getsource(pol.decide)
    assert "_price_discovery_url()" in inspect.getsource(KalshiMarketClient._get)


class _Rec(KalshiMarketClient):
    """Real client class, network replaced: records every _get call."""
    def __init__(self, payload, ok=True):
        super().__init__(api_key_id="x" * 20)
        self.calls, self._payload, self._ok = [], payload, ok

    def _get(self, path, params=None, authenticated=False):
        self.calls.append((path, params, authenticated))
        return self._ok, self._payload


PAYLOAD = {"market": {"yes_bid_dollars": "0.4000", "yes_ask_dollars": "0.4400", "yes_bid_size_fp": "12.00", "yes_ask_size_fp": "5.00"}}
CENTS = {"market": {"yes_bid": 40, "yes_ask": 44}}


def test_off_getter_golden_call_and_parse():
    c = _Rec(PAYLOAD)
    assert c.get_market_book("T") == (True, {"yes_bid": 0.4, "yes_ask": 0.44, "yes_bid_size": 12.0, "yes_ask_size": 5.0})
    assert c.calls == [("/markets/T", None, False)]
    assert _Rec(CENTS).get_market_book("T") == (True, {"yes_bid": 0.4, "yes_ask": 0.44})
    assert _Rec({"market": {"yes_bid_dollars": "x"}}).get_market_book("T") == (False, {})
    assert _Rec({}, ok=False).get_market_book("T") == (False, {})


# --------------------------------------------------------------------------- the demo getter
def test_demo_getter_is_authenticated_and_parses_like_the_production_getter(monkeypatch):
    monkeypatch.setenv("BOT_ENV", "paper")
    for payload in (PAYLOAD, CENTS):
        a, b = _Rec(payload), _Rec(payload)
        assert a.get_demo_market_book("T") == b.get_market_book("T")
        assert a.calls == [("/markets/T", None, True)]


def test_demo_getter_refuses_a_non_demo_host_and_never_calls(monkeypatch):
    monkeypatch.setenv("BOT_ENV", "live")
    c = _Rec(PAYLOAD)
    assert c.get_demo_market_book("T") == (False, {"error": "not_demo_host"})
    assert c.calls == []
    monkeypatch.setenv("BOT_ENV", "ENV-01")
    ok, d = c.get_demo_market_book("T")
    assert not ok and d["error"] == "unrecognised BOT_ENV" and c.calls == []


def test_demo_getter_failure_carries_the_error_and_is_not_ok(monkeypatch):
    monkeypatch.setenv("BOT_ENV", "paper")
    c = _Rec({"error": "HTTP 404", "body": "x"}, ok=False)
    assert c.get_demo_market_book("T") == (False, {"error": "HTTP 404"})
    assert _Rec({"market": {"yes_bid_dollars": "x"}}).get_demo_market_book("T") == (False, {"error": "unparseable_book"})


# --------------------------------------------------------------------------- ON
@pytest.fixture
def on(monkeypatch):
    monkeypatch.setenv(pol.BOOK_PRICING_ENV, "demo_book")


def test_on_prices_off_the_demo_book_and_tags_it(on):
    c = _client()
    d = pol.decide(c, "T", "yes", 0.32, "rid")
    assert (d.action, d.mid_price, d.reason) == ("SUBMIT", 0.30, "book_anchored_best_bid")
    assert d.meta["book_source"] == "demo" and d.meta["yes_bid"] == 0.30 and d.meta["yes_ask"] == 0.34
    c.get_demo_market_book.assert_called_once_with("T")
    c.get_market_book.assert_not_called()
    assert pol.decide(c, "T", "no", 0.32, "rid").mid_price == 0.34


def test_on_the_production_book_is_ignored_even_when_it_is_better(on):
    c = _client(prod=(True, {"yes_bid": 0.40, "yes_ask": 0.44}), demo=(True, {"yes_bid": 0.30, "yes_ask": 0.34}))
    assert pol.decide(c, "T", "yes", 0.42, "rid").reason == "mid_gap_above_threshold"   # model 0.42 vs demo mid 0.32: not production's 0.42


@pytest.mark.parametrize("book", [
    {"yes_bid": 0.0, "yes_ask": 0.34},
    {"yes_bid": 0.30, "yes_ask": 0.0},
    {"yes_bid": 0.0, "yes_ask": 0.0},
    {"yes_bid": 0.30, "yes_ask": 0.34, "yes_bid_size": 0.0, "yes_ask_size": 4.0},
    {"yes_bid": 0.30, "yes_ask": 0.34, "yes_bid_size": 4.0, "yes_ask_size": 0.0},
])
def test_on_an_empty_demo_book_is_no_order_with_its_own_reason_and_no_production_fallback(on, book):
    c = _client(demo=(True, book))
    d = pol.decide(c, "T", "yes", 0.32, "rid")
    assert (d.action, d.reason) == ("SKIP", "demo_book_empty") and d.meta["book_source"] == "demo"
    c.get_market_book.assert_not_called()


def test_on_a_failed_demo_read_is_a_skip_never_a_production_order(on):
    c = _client(demo=(False, {"error": "HTTP 404"}))
    d = pol.decide(c, "T", "yes", 0.42, "rid")
    assert (d.action, d.reason) == ("SKIP", "demo_book_read_failed") and d.meta == {"book_source": "demo", "error": "HTTP 404"}
    c.get_market_book.assert_not_called()


def test_on_a_crossed_demo_book_keeps_the_existing_reason(on):
    d = pol.decide(_client(demo=(True, {"yes_bid": 0.36, "yes_ask": 0.34})), "T", "yes", 0.35, "rid")
    assert d.reason == "one_sided_or_crossed_book"


# --------------------------------------------------------------------------- the order rows (arm and props paths)
NOW = datetime(2026, 12, 1, 23, 30, tzinfo=timezone.utc)


def test_submit_context_book_source_only_when_present():
    base = {"yes_bid": 0.4, "yes_ask": 0.44, "book_mid": 0.42, "model_mid": 0.42, "gap": 0.0, "spread": 0.04,
            "yes_bid_size": 1.0, "yes_ask_size": 2.0}
    off = ao.submit_context({}, "yes", dict(base), NOW)["book_at_submit"]
    on_ = ao.submit_context({}, "yes", {**base, "book_source": "demo"}, NOW)["book_at_submit"]
    assert "book_source" not in off and on_["book_source"] == "demo"
    assert {k: v for k, v in on_.items() if k != "book_source"} == off


class _Venue:
    def __init__(self, book):
        self.calls, self.book = [], book

    def get_market_book(self, t):
        self.calls.append(("prod", t))
        return True, {"yes_bid": 0.69, "yes_ask": 0.71}

    def get_demo_market_book(self, t):
        self.calls.append(("demo", t))
        return self.book

    def submit_order(self, **kw):
        self.calls.append(("order", kw["mid_price"]))
        return SimpleNamespace(ok=True, order_id="oid-1", error=None)


def _props_env(monkeypatch, tmp_path, sw):
    mp = monkeypatch.setattr
    mp(pao.pol, "switch_value", lambda n: sw.get(n, ""))
    mp(pao, "demo_host_ok", lambda: True)
    mp(pao.ksw, "halt_reason", lambda band_name=None: None)
    mp(pao.pol, "listing_skip_reason", lambda c, t: None)
    mp(pao.pol, "cash_skip_reason", lambda c, s: None)
    mp(pao.pol, "schedule_cancel", lambda *a, **k: None)
    mp(pao.pol, "refusal_context", lambda c, p: {})
    return tmp_path / "o.jsonl"


def _prop_row():
    sys.path.insert(0, str(Path(__file__).parent))
    from test_w130_2_props_arm_orders import row
    return row()


def test_props_path_off_prices_production_on_prices_demo(monkeypatch, tmp_path):
    sw = {"PROPS_ARM_ORDERS": "on"}
    log = _props_env(monkeypatch, tmp_path, sw)
    v = _Venue((True, {"yes_bid": 0.64, "yes_ask": 0.68}))
    r = pao.act(_prop_row(), v, now=NOW, log=log)
    assert r["event"] == pao.ORDER_EVENT and r["price_yes"] == 0.69 and "book_source" not in r["book_at_submit"]   # OFF: production touch
    assert [c[0] for c in v.calls] == ["prod", "order"]

    sw[pol.BOOK_PRICING_ENV] = "demo_book"                                    # ON (the stubbed switch_value serves it)
    v2 = _Venue((True, {"yes_bid": 0.64, "yes_ask": 0.68}))
    r2 = pao.act(_prop_row(), v2, now=NOW, log=tmp_path / "o2.jsonl")
    assert r2["event"] == pao.ORDER_EVENT and r2["price_yes"] == 0.64 and r2["book_at_submit"]["book_source"] == "demo"
    assert [c[0] for c in v2.calls] == ["demo", "order"]


def test_props_path_on_with_an_empty_demo_book_places_nothing(monkeypatch, tmp_path):
    sw = {"PROPS_ARM_ORDERS": "on", pol.BOOK_PRICING_ENV: "demo_book"}
    log = _props_env(monkeypatch, tmp_path, sw)
    v = _Venue((True, {"yes_bid": 0.0, "yes_ask": 0.0}))
    r = pao.act(_prop_row(), v, now=NOW, log=log)
    assert r["event"] == pao.SKIP_EVENT and r["reason"] == "placement:demo_book_empty"
    assert [c[0] for c in v.calls] == ["demo"]                                # no production read, no order
    v2 = _Venue((False, {"error": "HTTP 404"}))
    r2 = pao.act(_prop_row(), v2, now=NOW, log=tmp_path / "o3.jsonl")
    assert r2["reason"] == "placement:demo_book_read_failed" and [c[0] for c in v2.calls] == ["demo"]
