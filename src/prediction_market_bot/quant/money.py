"""Money: ONE net-edge and ONE fill-priced P&L definition (Kalshi taker, fee k007 = 0.07*q*(1-q), ADR-0016)."""
from __future__ import annotations

K007 = 0.07


def fee_k007(q: float) -> float:
    """Per-contract taker fee at entry price q in dollars. Applies to taker fills; maker/rebate schedules differ."""
    return K007 * q * (1.0 - q)


def net_edge(p_yes: float, yes_bid: float, yes_ask: float) -> dict:
    """Model-expected net edge per contract at entry. YES is bought at the ask, NO at 1 - yes_bid.
    Returns {'yes', 'no', 'side', 'edge'} with edge = the better side. Applies when a two-sided quote exists;
    with a one-sided or crossed book the caller must not call this."""
    q_no = 1.0 - yes_bid
    ey = p_yes - yes_ask - fee_k007(yes_ask)
    en = (1.0 - p_yes) - q_no - fee_k007(q_no)
    return {"yes": ey, "no": en, "side": "yes" if ey >= en else "no", "edge": max(ey, en)}


def taker_rate(ticker, price: float) -> float:
    """Per-contract taker fee for an entry on `ticker` (its series' multiplier today). No ticker = the standard fee (k007)."""
    return fee_rate(str(ticker), price) if ticker else fee_k007(price)


def fill_pnl(side: str, fill_price_yes: float, y: float) -> float:
    """Realised P&L per contract net of fee. `fill_price_yes` is the YES-contract price paid for side='yes',
    or the YES-equivalent price (1 - NO price paid) for side='no'. y is the YES outcome (0, 0.5 push, 1)."""
    if side == "yes":
        return y - fill_price_yes - fee_k007(fill_price_yes)
    q = 1.0 - fill_price_yes
    return (1.0 - y) - q - fee_k007(q)


# ---- Exact Kalshi fee (W92.2; W172.6 rebuilt the table from Kalshi's endpoints, with dates). fee_k007 above is unchanged; it equals
# the exact taker fee only where the multiplier is 1.
import json as _json
import os as _os
import sys as _sys
from collections import Counter as _Counter
from datetime import datetime as _dt, timezone as _tz
from decimal import ROUND_CEILING as _CEIL, Decimal as _D

_HERE = _os.path.dirname(_os.path.abspath(__file__))
_FEE_TABLE_PATH = _os.path.join(_HERE, "kalshi_fees.json")
_FEE_TABLE: dict = {}
_W92_PATH = _os.path.join(_HERE, "kalshi_fees_w92.json")
_W92_TABLE: dict = {}
# The table before W172.6, kept byte for byte for frozen scorers (retro_route, the H-DESK scorer, the H-EXEC-4 export's fallback):
# version=W92 reproduces their numbers exactly. Nothing new should use it.
W92 = "w92"
# Series charged because they are not in the table (never zero): count per series, read by callers and tests.
UNLISTED: _Counter = _Counter()


def _load_fee_table() -> dict:
    if not _FEE_TABLE:
        with open(_FEE_TABLE_PATH) as fh:
            doc = _json.load(fh)
        series = dict(doc["series"])
        for alias, target in doc["aliases"].items():
            series.setdefault(alias, series[target])
        _FEE_TABLE.update({"coef": {k: float(v) for k, v in doc["coefficients"].items()}, "series": series,
                           "fetched_at": doc["fetched_at"]})
    return _FEE_TABLE


def _load_w92() -> dict:
    if not _W92_TABLE:
        with open(_W92_PATH) as fh:
            doc = _json.load(fh)
        by_series = {}
        for g in doc["groups"]:  # later groups override earlier ones
            for s in g["series"]:
                by_series[s] = {"taker": g["taker"], "maker": g["maker"]}
        _W92_TABLE.update({"defaults": doc["defaults"], "series": by_series})
    return _W92_TABLE


def _epoch(at) -> float:
    if isinstance(at, (int, float)):
        return float(at)
    if isinstance(at, str):
        at = _dt.fromisoformat(at.replace("Z", "+00:00"))
    return (at if at.tzinfo else at.replace(tzinfo=_tz.utc)).timestamp()


def _state(entry: dict, at) -> tuple:
    """(fee_type, multiplier) in force at `at` (None = now, the table's current fee). Before a series' first recorded change the
    fee was the standard one (quadratic, 1): every first change on file either added maker fees or lowered the multiplier."""
    history = entry.get("history")
    if at is None or not history:
        return entry["type"], entry["m"]
    t, state = _epoch(at), ("quadratic", 1)
    for h in history:
        if _epoch(h["at"]) > t:
            break
        state = (h["type"], h["m"])
    return state


def series_of(name: str, table: dict) -> str:
    """The table key for a series or a full market ticker. Combo shards carry a dash in the series name itself
    (KXMVECROSSCATEGORY-SHARD1), so the longest listed dashed name wins before the part before the first '-'."""
    if name in table:
        return name
    base = name.split("-")[0]
    shards = [k for k in table if "-" in k and name.startswith(k + "-")]
    return max(shards, key=len) if shards else base


def fee_multiplier(series: str, side: str = "taker", phase: str = "prelive", at=None, version=None) -> float:
    """M such that the fee is M * coef[side] * P(1-P), for side (taker|maker), phase (prelive|live), on the day `at` (datetime,
    ISO string or epoch seconds; None = today). `series` may be a full ticker (see series_of).
    Combo maker is half the taker fee, i.e. M = 2 on the maker coefficient. A series not in the table is printed UNLISTED once,
    counted in UNLISTED, and charged the standard taker AND maker fee: never zero."""
    if side not in ("taker", "maker") or phase not in ("prelive", "live"):
        raise ValueError(f"side={side!r} phase={phase!r}")
    if version == W92:
        s, t = series.split("-")[0], _load_w92()
        return float(t["series"].get(s, t["defaults"])[side][0 if phase == "prelive" else 1])
    if version is not None:
        raise ValueError(f"unknown fee table version {version!r}")
    table = _load_fee_table()["series"]
    s = series_of(series, table)
    entry = table.get(s)
    if entry is None:
        if not UNLISTED[s]:
            print(f"UNLISTED fee series {s}: charged the standard fee; run scripts/refresh_kalshi_fees.py", file=_sys.stderr)
        UNLISTED[s] += 1
        return 1.0
    kind, m = _state(entry, at)
    # MLB ran at half from 2026-08-07 to 2026-12-14, pre-game only: the web schedule (10-27) charged in-play MLB in full, and the
    # endpoint has no phase.
    if phase == "live" and m == 0.5 and s.startswith("KXMLB"):
        m = 1
    if side == "taker":
        return float(m)
    if kind == "quadratic_with_combo_maker_fees":
        return float(2 * m)
    return float(m) if kind == "quadratic_with_maker_fees" else 0.0


def fee_rate(series: str, price: float, side: str = "taker", phase: str = "prelive", at=None, version=None) -> float:
    """Unrounded per-contract fee in dollars: M * coef * P * (1-P). Use for analytics on per-contract P&L; fee() is the order-level charge."""
    m = fee_multiplier(series, side, phase, at, version)  # first: it rejects a bad side
    return m * _load_fee_table()["coef"][side] * price * (1.0 - price)


def fee(series: str, price: float, contracts: int, side: str = "taker", phase: str = "prelive", at=None, version=None) -> float:
    """Kalshi fee in dollars for one matched order: round-up(M * coef * C * P * (1-P)) to a centicent ($0.0001), the
    definition in the July 2026 schedule. Decimal arithmetic so an exact tie does not round up through float noise.
    The schedule's printed examples are cent-rounded displays; this follows the definition sentence."""
    m = fee_multiplier(series, side, phase, at, version)  # first: it rejects a bad side
    coef = _load_fee_table()["coef"][side]
    p = _D(repr(price))
    raw = _D(repr(m)) * _D(repr(coef)) * _D(contracts) * p * (1 - p)
    return float((raw * 10000).to_integral_value(rounding=_CEIL) / 10000)
