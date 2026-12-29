"""GG-2206: Kalshi serves reads and trading from different hosts. A GET goes to the read host; an order or a cancel never does."""
from types import SimpleNamespace

import pytest

from prediction_market_bot.c5_execution import kalshi_client as kc
from prediction_market_bot.c5_execution import kalshi_rfq as rfq


class Session:
    def __init__(self):
        self.calls, self.headers = [], {}

    def _answer(self, method, url):
        self.calls.append((method, url))
        return SimpleNamespace(status_code=200, content=b"{}", text="{}", json=lambda: {})

    def get(self, url, **kw):
        return self._answer("GET", url)

    def post(self, url, **kw):
        return self._answer("POST", url)

    def delete(self, url, **kw):
        return self._answer("DELETE", url)

    def request(self, method, url, **kw):
        return self._answer(method, url)


@pytest.fixture
def paper(monkeypatch):
    monkeypatch.setenv("BOT_ENV", "paper")
    monkeypatch.setattr(kc, "_auth_headers", lambda *a: {})
    c = kc.KalshiMarketClient.__new__(kc.KalshiMarketClient)
    c._session, c._private_key, c._key_id = Session(), object(), "k"
    return c


def test_account_reads_leave_the_trading_host_and_writes_stay_on_it(paper):
    paper._get("/portfolio/orders", authenticated=True)
    paper._post("/portfolio/orders", {})
    paper._delete("/portfolio/orders/x")
    assert paper._session.calls == [("GET", "https://external-api-read.demo.kalshi.co/trade-api/v2/portfolio/orders"),
                                    ("POST", "https://external-api.demo.kalshi.co/trade-api/v2/portfolio/orders"),
                                    ("DELETE", "https://external-api.demo.kalshi.co/trade-api/v2/portfolio/orders/x")]


def test_parlay_quotes_follow_the_same_rule(paper):
    c = rfq.DemoRfqClient("k", object(), session=Session())
    c._call("GET", "/markets/T")
    c._call("POST", "/communications/rfqs", {})
    assert ["-read." in u for _, u in c._s.calls] == [True, False]


def test_a_read_host_is_never_a_trading_host():
    assert not set(kc._READ_BASE) & set(kc._READ_BASE.values())
    assert all("-read." in v for v in kc._READ_BASE.values())


def test_market_prices_leave_the_production_trading_host_before_it_stops_answering(paper):
    paper._get("/markets/T")
    assert paper._session.calls == [("GET", "https://external-api-read.kalshi.com/trade-api/v2/markets/T")]


def test_the_trading_hosts_are_written_down_once():
    """A script that spells out a trading host can only be reading from it by mistake: orders go through the client."""
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    hit = [str(f.relative_to(root)) for d in ("src", "scripts", "deploy") for f in (root / d).rglob("*") if f.suffix in (".py", ".sh", ".env") and f.name != "kalshi_client.py"
           and any(("//external-api.kalshi.com" in ln or "//external-api.demo.kalshi.co" in ln) and not ln.lstrip().startswith("#") for ln in f.read_text(encoding="utf-8", errors="replace").splitlines())]
    assert not hit, f"use kalshi_client._read_base: {hit}"
