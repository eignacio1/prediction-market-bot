"""W146.5: Kalshi's own market ``result`` as a settlement source, shared by the cross-check and the NBA settle fallback.

Public market data only (``GET /markets/<ticker>``), no key, no order path. Three guarantees the callers rely on:

  * one fetch per market_ticker, ever: a TERMINAL result (yes / no / anything non-empty) is appended to an on-disk cache
    (``data/cache/kalshi_settled_results.jsonl``) and never fetched again. An unresolved market is NOT cached (it may settle later);
  * a per-run call cap (``max_calls``): past it ``get`` returns ``{"_capped": True}`` and makes no call, so a run's cost is bounded;
  * the same pacing as ``scripts/kalshi_settlement_crosscheck.py`` (W59.2): ``pace_s`` between live calls.

``classify`` is the one place a Kalshi market becomes a y: 1.0 / 0.0 for a yes / no result on a settled market, else None
(open, void, scalar, fair-price). A void is explicit in the cross-check and is never turned into a y.
"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Callable, Optional

BASE = "https://api.elections.kalshi.com/trade-api/v2/markets/"
DEFAULT_CACHE = Path(__file__).resolve().parents[3] / "data" / "cache" / "kalshi_settled_results.jsonl"
SETTLED_STATUSES = ("settled", "finalized", "determined")


def http_fetch(ticker: str, retries: int = 4, timeout: float = 20.0) -> dict:
    """Live GET. 404 -> {"_missing": True}; exhausted retries -> {"_error": True}."""
    for i in range(retries):
        try:
            with urllib.request.urlopen(BASE + ticker, timeout=timeout) as r:  # noqa: S310 - fixed https host, public data
                return json.load(r).get("market", {})
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return {"_missing": True}
            time.sleep(2 * (i + 1))
        except Exception:  # noqa: BLE001 - network is best-effort; the caller reports FETCH_ERROR
            time.sleep(2 * (i + 1))
    return {"_error": True}


def classify(market: dict) -> Optional[float]:
    """1.0 / 0.0 when the market is settled with a yes / no result, else None."""
    if market.get("_missing") or market.get("_error") or market.get("_capped"):
        return None
    if market.get("status") not in SETTLED_STATUSES:
        return None
    return {"yes": 1.0, "no": 0.0}.get(market.get("result"))


def is_terminal(market: dict) -> bool:
    """A result that will not change: a non-empty ``result`` on a market that is no longer open."""
    if market.get("_missing") or market.get("_error") or market.get("_capped"):
        return False
    return bool(market.get("result")) and market.get("status") in SETTLED_STATUSES


class ResultCache:
    """Append-only ``{ticker, result, status}`` lines; loaded once, one dict in memory (a few hundred bytes per market)."""

    def __init__(self, path: Optional[Path] = None, fetch: Callable[[str], dict] = http_fetch,
                 max_calls: int = 1500, pace_s: float = 0.12, sleep: Callable[[float], None] = time.sleep) -> None:
        self.path = Path(path) if path else DEFAULT_CACHE
        self._fetch, self.max_calls, self.pace_s, self._sleep = fetch, max_calls, pace_s, sleep
        self.calls = 0
        self.hits = 0
        self.capped = 0
        self._mem: dict[str, dict] = {}
        if self.path.exists():
            with self.path.open() as fh:  # ledger-read-ok: the result cache itself, one short line per market, streamed
                for ln in fh:
                    try:
                        d = json.loads(ln)
                    except ValueError:
                        continue
                    if d.get("ticker"):
                        self._mem[d["ticker"]] = {"result": d.get("result"), "status": d.get("status")}

    def get(self, ticker: str) -> dict:
        if ticker in self._mem:
            self.hits += 1
            return dict(self._mem[ticker])
        if self.calls >= self.max_calls:
            self.capped += 1
            return {"_capped": True}
        self.calls += 1
        m = self._fetch(ticker)
        self._sleep(self.pace_s)
        if is_terminal(m):
            slim = {"result": m.get("result"), "status": m.get("status")}
            self._mem[ticker] = slim
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a") as fh:
                fh.write(json.dumps({"ticker": ticker, **slim}, sort_keys=True) + "\n")
        return m

    def known(self, ticker: str) -> Optional[dict]:
        """Cached terminal result without any call (the governance scan reads this offline)."""
        v = self._mem.get(ticker)
        return dict(v) if v else None
