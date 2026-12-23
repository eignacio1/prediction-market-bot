"""W164.5 item 1: the execution BACKFILL, a pure function. LABEL: a backfill from archived books and the production tape; NEVER live execution
evidence (GG-527). It enters no E1-E3 row, no H-EXEC-4 row, no frozen test.

What it answers. For one decision (ticker, side, limit, arm, ts, lifetime, contracts) and the history that existed at ts:
  TAKER    would crossing to the far touch at ts have filled, at what price, at what fee?
  RESTING  would an order resting at ``limit`` for ``lifetime`` seconds have filled? A RANGE, never a point:
             sure   prints strictly THROUGH the limit during the life carry >= the order's contracts (queue priority cannot stop a trade
                    that went past our price, so it is a fill whatever the queue; fill_cause.trade_through's rule, W156.1's a_thr)
             maybe  prints at the limit (the queue ahead of us may have taken them) or through it with less size than the order
             no     no print at or through the limit in [ts, ts + lifetime]
             unknown_tape  the tape was not being captured then (the dense capture keeps only PRINT_SERIES inside a market's 3 h pre-start window,
                    forward from 2026-11-10): not a "no", never counted as one
           ``at_or_through`` is demo_fill_counterparty_read.at_or_through's rule (taker_side is ignored: a print through our price cannot have
           been a lift of an ask below our bid unless our bid was marketable, in which case the taker path already filled us).

Adverse selection is UNDERSTATED by construction on the resting side: the tape shows that a trade happened at our price, not that we were
at the front of the queue, so every "sure" and "maybe" is a fill the real queue may not have given us, and the fills the backfill adds are
the ones that print through us (the ones that move against us). Read the resting column as a range and as an upper bound on fills.

Taker details.
  * The price is the archived FAR touch at the latest book row at or before ts and no older than ``book_max_age_s`` (default 300 s: the dense
    capture's 5-minute game cadence, the finest the archive has; the 20-minute rows are inside it only by luck, and a quote older than the
    dense cadence has drifted by a tick or more on NBA/NHL boards). No row inside the window -> ``no_book``, never a stale price.
  * Marketable only when ``limit`` is None (the decision IS to cross) or the far touch is at or inside the limit; otherwise ``no``.
  * Size: the archived rows carry NO size. A two-sided quote proves >= 1 contract at each touch, so a 1-contract decision is ``yes`` from the
    quote alone (``taker_size_src = "quote"``). A larger decision needs a depth sample (the archiver's sampled orderbook rows) at or before ts,
    no older than ``depth_max_age_s``, whose own far touch is within one tick of the book row's; size >= contracts -> ``yes``,
    less -> ``no``; no usable sample -> ``unknown_depth`` (depth is sampled per family, not continuous: this is the common case, counted).
  * Fee: quant.money.fee at the series' own schedule, taker side, on the contracts and price above.
Times are epoch seconds. Prices are dollars on the side's own scale (a NO order's limit is its NO price). Python 3.9-safe.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, List, Optional, Sequence, Tuple

LIFE_S = 60.0                 # ADR-0072 demo cancel (fill_cause.LIFE_S)
BOOK_MAX_AGE_S = 300.0        # see module doc
DEPTH_MAX_AGE_S = 300.0
TICK = 0.01
EPS = 1e-9

# taker states
YES, NO, UNKNOWN_DEPTH, NO_BOOK = "yes", "no", "unknown_depth", "no_book"
# resting states
SURE, MAYBE, NO_FILL, UNKNOWN_TAPE, NA = "sure", "maybe", "no", "unknown_tape", "na"


@dataclass(frozen=True)
class Decision:
    ticker: str
    side: str                       # "yes" | "no"
    limit: Optional[float]          # own-side dollars; None = cross at whatever the far touch is
    arm: str
    ts: float
    lifetime: float = LIFE_S
    contracts: int = 1
    series: Optional[str] = None    # fee schedule key; defaults to the ticker's first dash-separated token


Book = Tuple[float, float, float]   # (ts, yes_bid, yes_ask) dollars, two-sided
# depth sample: {"ts", "yes_bid", "yes_ask", "size_yes_bid", "size_no_bid"} sizes in contracts at the TOP bid of each side
# (a YES buyer's far touch is the YES ask = the best NO bid's level, so its size is size_no_bid; a NO buyer's is size_yes_bid)


def far_touch(side: str, yes_bid: float, yes_ask: float) -> float:
    """Price a taker pays for ``side``: the YES ask, or 1 - the YES bid for NO."""
    return yes_ask if side == "yes" else 1.0 - yes_bid


def latest_at_or_before(rows: Sequence, ts: float, max_age: float, key=lambda r: r[0]):
    """The newest row with key <= ts and ts - key <= max_age. ``rows`` sorted by key. None when there is none (never a future row)."""
    lo, hi = 0, len(rows)
    while lo < hi:
        mid = (lo + hi) // 2
        if key(rows[mid]) <= ts:
            lo = mid + 1
        else:
            hi = mid
    if lo == 0:
        return None
    r = rows[lo - 1]
    return r if ts - key(r) <= max_age else None


def at_or_through(prints: Iterable[dict], side: str, limit_c: int, t0: float, t1: float) -> Tuple[float, float]:
    """(contracts strictly THROUGH, contracts AT) the limit among public prints in [t0, t1] on ``side``'s own price, for a resting buy.
    demo_fill_counterparty_read.at_or_through's rule, volume-weighted (a print with no size counts 1)."""
    thr = at = 0.0
    for t in prints:
        if not (t0 <= t["ts"] <= t1):
            continue
        p = t["yes"] if side == "yes" else t["no"]
        n = t.get("n")
        n = 1.0 if n is None or n <= 0 else float(n)
        if p < limit_c:
            thr += n
        elif p == limit_c:
            at += n
    return thr, at


def _series(d: Decision) -> str:
    return d.series or d.ticker.split("-")[0]


def fee_of(series: str, price: float, contracts: int, kind: str, at=None, version: Optional[str] = None) -> Optional[float]:
    """Exact schedule fee (quant.money.fee, the fee in force at ``at``) in dollars; None when the series or price cannot be priced (counted by the caller, never zero)."""
    try:
        from prediction_market_bot.quant import money
        return float(money.fee(series, min(max(price, 0.01), 0.99), max(1, int(contracts)), kind, at=at, version=version))
    except Exception:  # noqa: BLE001
        return None


def taker(d: Decision, books: Sequence[Book], depths: Sequence[dict] = (), *, book_max_age_s: float = BOOK_MAX_AGE_S,
          depth_max_age_s: float = DEPTH_MAX_AGE_S) -> dict:
    b = latest_at_or_before(books, d.ts, book_max_age_s)
    out = {"taker_fill": NO_BOOK, "taker_price": None, "taker_size_src": None, "book_age_s": None, "marketable": None, "depth_age_s": None}
    if b is None:
        return out
    _, yb, ya = b
    out["book_age_s"] = d.ts - b[0]
    if not (0.0 < yb < ya < 1.0 + EPS):
        return out
    px = far_touch(d.side, yb, ya)
    out["taker_price"] = round(px, 4)
    out["marketable"] = d.limit is None or px <= d.limit + EPS
    if not out["marketable"]:
        out["taker_fill"] = NO
        return out
    if d.contracts <= 1:
        out.update(taker_fill=YES, taker_size_src="quote")
        return out
    s = latest_at_or_before(depths, d.ts, depth_max_age_s, key=lambda r: r["ts"])
    if s is not None:
        spx = far_touch(d.side, s["yes_bid"], s["yes_ask"])
        size = s.get("size_no_bid") if d.side == "yes" else s.get("size_yes_bid")
        if size is not None and abs(spx - px) <= TICK + EPS:
            out.update(taker_fill=YES if size >= d.contracts else NO, taker_size_src="depth", depth_age_s=d.ts - s["ts"])
            return out
    out.update(taker_fill=UNKNOWN_DEPTH)
    return out


def resting(d: Decision, prints: Sequence[dict], tape_covered: bool = True) -> dict:
    if d.limit is None:
        return {"resting": NA, "resting_price": None, "resting_thr": None, "resting_at": None}
    if not tape_covered:
        return {"resting": UNKNOWN_TAPE, "resting_price": None, "resting_thr": None, "resting_at": None}
    lim_c = int(round(d.limit * 100))
    thr, at = at_or_through(prints, d.side, lim_c, d.ts, d.ts + d.lifetime)
    state = SURE if thr >= d.contracts else MAYBE if (thr + at) > 0 else NO_FILL
    return {"resting": state, "resting_price": round(d.limit, 4) if state != NO_FILL else None, "resting_thr": thr, "resting_at": at}


def backfill(d: Decision, books: Sequence[Book], depths: Sequence[dict] = (), prints: Sequence[dict] = (), *, tape_covered: bool = True,
             book_max_age_s: float = BOOK_MAX_AGE_S, depth_max_age_s: float = DEPTH_MAX_AGE_S) -> dict:
    """{taker_fill: yes|no|unknown_depth|no_book, taker_price, resting: sure|maybe|no|unknown_tape|na, resting_price, fee, resting_fee, ...}.
    ``fee`` is the TAKER fee on the taker price (None when no taker price); ``resting_fee`` the MAKER fee at the limit when the order fills."""
    out = {"arm": d.arm, "ticker": d.ticker, "side": d.side, "contracts": d.contracts}
    out.update(taker(d, books, depths, book_max_age_s=book_max_age_s, depth_max_age_s=depth_max_age_s))
    out.update(resting(d, prints, tape_covered))
    sr = _series(d)
    out["fee"] = fee_of(sr, out["taker_price"], d.contracts, "taker", at=d.ts) if out["taker_price"] is not None else None
    out["resting_fee"] = fee_of(sr, d.limit, d.contracts, "maker", at=d.ts) if out["resting_price"] is not None else None
    return out


def net_per_contract(won: float, price: float, fee_total: Optional[float], contracts: int) -> Optional[float]:
    """Net per contract after the fee: won (1.0 / 0.0) - price - fee / contracts. None when the fee could not be priced."""
    if fee_total is None or contracts <= 0:
        return None
    return won - price - fee_total / contracts


def sorted_books(rows: Iterable[Tuple[float, float, float]]) -> List[Book]:
    return sorted(rows)
