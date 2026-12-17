"""Point-in-time Kalshi quotes for the anchor (W161.2): ``Quote``, ``quotes_at`` over PRICE_ARCHIVE rows, the same from historical candles,
and the consistency projection that runs BEFORE anchoring. Public data only, $0; reads files, places no order, touches no ledger.

A quote is the YES book of one market as read at ``ts``: ``yes_bid`` / ``yes_ask`` in dollars, None when that side is empty (a bid of 0 or
an ask of 1 is an empty side, as ``quant.props_candles.quote_at`` already treats it). Its *band* is [bid or 0, ask or 1]: the market's own
statement of where the probability can sit, which is what the anchor matches (inside the band, not to a midpoint).

POINT IN TIME. A row counts only when ``ts <= decision_ts`` and ``decision_ts - ts <= max_age_s``; the latest such row per ticker wins. A
row stamped after the decision is never read, whatever the file says.

STALENESS DEFAULT (``DEFAULT_MAX_AGE_S`` = 5400 s). The PRICE_ARCHIVE cron ran every 20 min early in the season and hourly (:18) from
mid-October (measured on prices_2026-10-28: 29 runs, hourly spacing 12:18-14:18Z); a decision at tip - 1 h therefore always has a row no
older than ~60 min plus run jitter, so 90 min (1.5 cadences) admits the latest hourly row and refuses a missed cycle. Tighten it for a
denser feed; never loosen it past two cadences.

DEPTH. The archive does not carry book depth for every ticker (``depth_*.jsonl`` samples a few per family per run), so ``Quote.depth`` for
``source="price_archive"`` is the market's TRADED VOLUME in contracts (a liquidity proxy, labelled as such here), and ``kalshi_candles``
quotes carry None. Depth is used to break ties when choosing the main line (``anchor.select_main``) and by ``depth_filter``; an unknown
depth is never a reason to drop a quote, a known-thin one can be (``DEFAULT_MIN_DEPTH`` = 0: off until a measured threshold exists).

CONSISTENCY PROJECTION (``project_consistent``). Raw books disagree with themselves (a 220 total priced above the 219; home and away
moneylines summing past 1). Anchoring to an inconsistent set has no solution or a bad one, so BEFORE anchoring:
  1. tie-free sports (not NFL): the home and away moneyline bands are intersected on the simplex p_home + p_away = 1; an empty
     intersection collapses both to the point inside the gap that splits it evenly.
  2. every ladder is made monotone with isotonic regression (pool-adjacent-violators) on the bids and on the asks separately:
     - margin ladder per period: ``F(m) = P(home margin >= m)``, non-increasing in m, built from the home spreads (m = line), the away
       spreads (P(away margin >= k) = 1 - F(1 - k)) and the moneylines (home: m = 1; away: m = 1 in a tie-free sport, m = 0 otherwise);
     - total ladder per period; team-total ladder per period and side; player ladder per (side, player, stat, period).
   Isotonic regression is monotone in its input, so the projected bid never exceeds the projected ask.
Each adjustment is recorded: ``residuals["proj:<ticker>"]`` = new band midpoint - old band midpoint (signed, in the quote's own YES
orientation). A crossed book (bid > ask) is dropped and recorded as ``residuals["drop_crossed:<ticker>"] = bid - ask``.

Where it applies: bands of ONE game's tickers. Where it does not: pushes. Kalshi strikes are x.5 in effect (``>= N`` on integers), so a
pushing integer line is not a market shape here; the draws' ties at the moneyline are the engine's (the anchor reports the tie mass).
"""
from __future__ import annotations

import glob
import gzip
import json
import os
import re
from dataclasses import dataclass, replace
from datetime import datetime, timezone
from typing import Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

from prediction_market_bot.board_draws import legs as L

DEFAULT_MAX_AGE_S = 5400
DEFAULT_MIN_DEPTH = 0
_SPORTS_SERIES = re.compile(r'"series_ticker": "KX(?:NBA|NFL|NHL|MLB)')
NO_TIES = ("nba", "nhl", "mlb")            # sports whose moneyline cannot tie (an NHL ML includes OT / shootout)


@dataclass(frozen=True)
class Quote:
    ticker: str
    yes_bid: Optional[float]                 # dollars 0..1, None when that side is empty
    yes_ask: Optional[float]
    ts: str                                  # UTC ISO, when the book was read
    depth: Optional[int] = None
    source: str = ""                         # "price_archive" | "kalshi_candles" | "live_book" | "stub"


def band(q: Quote) -> Tuple[float, float]:
    """[lo, hi] of the YES probability the book allows: an empty bid side is 0, an empty ask side is 1."""
    return (q.yes_bid if q.yes_bid is not None else 0.0, q.yes_ask if q.yes_ask is not None else 1.0)


def two_sided(q: Quote) -> bool:
    return q.yes_bid is not None and q.yes_ask is not None


def parse_ts(s: str) -> float:
    """UTC ISO ('...Z' or '+00:00', optional fraction) -> epoch seconds."""
    s = s.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    d = datetime.fromisoformat(s)
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return d.timestamp()


def _side(x, empty: float) -> Optional[float]:
    """A book side in dollars; None when absent, out of range, or the 'empty' value (bid 0 / ask 1)."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return None if (v == empty or v < 0.0 or v > 1.0) else v


def _mk(ticker, bid, ask, ts, depth, source) -> Optional[Quote]:
    b, a = _side(bid, 0.0), _side(ask, 1.0)
    if b is None and a is None:
        return None
    if b is not None and a is not None and b > a:
        return None                                   # crossed: not a book (project_consistent never sees it)
    return Quote(ticker, b, a, ts, depth, source)


# ------------------------------------------------------------------------------------------------ PRICE_ARCHIVE
_DAY_CACHE: Dict[tuple, Dict[str, list]] = {}


def _open(path: str):
    return gzip.open(path, "rt") if path.endswith(".gz") else open(path)


def _load_day(root: str, day: str) -> Dict[str, list]:
    """{ticker: [(epoch, ts_iso, bid, ask, volume), ...] sorted by time} for one UTC day of sports rows. Cached per (root, day)."""
    key = (os.path.abspath(root), day)
    if key in _DAY_CACHE:
        return _DAY_CACHE[key]
    out: Dict[str, list] = {}
    for p in (os.path.join(root, f"prices_{day}.jsonl"), os.path.join(root, f"prices_{day}.jsonl.gz")):
        if not os.path.exists(p):
            continue
        with _open(p) as fh:
            for line in fh:
                if not _SPORTS_SERIES.search(line[:140]):
                    continue
                try:
                    r = json.loads(line)
                    out.setdefault(r["ticker"], []).append((parse_ts(r["run_ts"]), r["run_ts"], r.get("yes_bid"), r.get("yes_ask"), r.get("volume")))
                except (ValueError, KeyError):
                    continue
        break                                          # the .jsonl wins over its .gz twin
    for v in out.values():
        v.sort(key=lambda t: t[0])
    _DAY_CACHE[key] = out
    return out


def clear_cache() -> None:
    _DAY_CACHE.clear()


def _days(t0: float, t1: float) -> List[str]:
    d0, d1 = int(t0 // 86400), int(t1 // 86400)
    return [datetime.fromtimestamp(d * 86400, timezone.utc).strftime("%Y-%m-%d") for d in range(d0, d1 + 1)]


def quotes_at(tickers: Iterable[str], decision_ts: str, *, max_age_s: int, root: str) -> List[Quote]:
    """The latest archive book of each ticker with ``ts <= decision_ts`` and age <= ``max_age_s``; a ticker with none is absent.
    ``root`` is the PRICE_ARCHIVE directory (``prices_YYYY-MM-DD.jsonl``, UTC days, run_ts inside)."""
    t = parse_ts(decision_ts)
    want = set(tickers)
    best: Dict[str, tuple] = {}
    for day in _days(t - max_age_s, t):
        for tk, rows in _load_day(root, day).items():
            if tk not in want:
                continue
            for r in rows:
                if r[0] <= t and t - r[0] <= max_age_s and (tk not in best or r[0] >= best[tk][0]):
                    best[tk] = r
    out = []
    for tk in sorted(best):
        _, ts, bid, ask, vol = best[tk]
        try:
            depth = int(float(vol)) if vol not in (None, "") else None
        except ValueError:
            depth = None
        q = _mk(tk, bid, ask, ts, depth, "price_archive")
        if q is not None:
            out.append(q)
    return out


# ------------------------------------------------------------------------------------------------ historical candles
def quotes_from_candles(candles: Mapping[str, Sequence[dict]], decision_ts: str, *, max_age_s: int) -> List[Quote]:
    """Quotes from Kalshi candlesticks ({ticker: [candle, ...]}, ``quant.props_candles`` shape): the carried-forward two-sided quote at
    the decision time, using only candles that END at or before it; older than ``max_age_s`` is no quote. Candles carry no depth."""
    from prediction_market_bot.quant.props_candles import quote_at
    t = int(parse_ts(decision_ts))
    out = []
    for tk in sorted(candles):
        q = quote_at(sorted(candles[tk], key=lambda c: c["end_period_ts"]), t)
        if q is None or q["age_s"] > max_age_s:
            continue
        ts = datetime.fromtimestamp(t - q["age_s"], timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        out.append(Quote(tk, q["bid"], q["ask"], ts, None, "kalshi_candles"))
    return out


def depth_filter(quotes: Sequence[Quote], min_depth: int = DEFAULT_MIN_DEPTH) -> List[Quote]:
    """Drop quotes whose KNOWN depth is below ``min_depth``; unknown depth passes."""
    return [q for q in quotes if q.depth is None or q.depth >= min_depth]


# ------------------------------------------------------------------------------------------------ projection
def _pava_nonincreasing(y: Sequence[float]) -> List[float]:
    """Isotonic fit, non-increasing, unit weights (pool adjacent violators)."""
    blocks: List[list] = []                           # [sum, count]
    for v in y:
        blocks.append([float(v), 1])
        while len(blocks) > 1 and blocks[-2][0] / blocks[-2][1] < blocks[-1][0] / blocks[-1][1]:
            s, c = blocks.pop()
            blocks[-1][0] += s
            blocks[-1][1] += c
    out: List[float] = []
    for s, c in blocks:
        out += [s / c] * c
    return out


def _ladder_key(l: L.Leg, no_ties: bool):
    """(group key, abscissa, orient) for a leg that sits on a monotone ladder; orient -1 means the quote is of the COMPLEMENT of the
    ladder's cumulative (an away spread / away ML on the home-margin ladder)."""
    if l.kind is None or l.kind in ("btts", "tie", "winmargin"):
        return None
    if l.kind in ("spread", "ml"):
        k = l.line if l.kind == "spread" else 1.0
        if l.side == "home":
            return ("margin", l.game_key, l.period), k, +1
        m = 1.0 - k
        if l.kind == "ml" and no_ties:
            m = 1.0
        elif no_ties and m == 0.0:
            m = 1.0                                    # tie-free: F(0) = F(1)
        return ("margin", l.game_key, l.period), m, -1
    if l.kind == "total":
        return ("total", l.game_key, l.period), l.line, +1
    if l.kind == "team_total":
        return ("tt", l.game_key, l.period, l.side), l.line, +1
    if l.kind == "player":
        return ("pl", l.game_key, l.side, l.player, l.stat), l.line, +1
    return None


def project_consistent(quotes: Sequence[Quote], *, sport: str = "") -> Tuple[List[Quote], Dict[str, float]]:
    """Project one game's quotes onto a mutually consistent set of bands (module docstring). Returns (quotes, residuals). Quotes whose
    ticker is not a parseable game leg pass through unchanged. ``sport`` ('' = read from the tickers) selects the tie rule."""
    res: Dict[str, float] = {}
    qs: Dict[str, Quote] = {}
    for q in quotes:
        lo, hi = band(q)
        if lo > hi:
            res[f"drop_crossed:{q.ticker}"] = lo - hi
        else:
            qs[q.ticker] = q
    legs = {t: L.parse_ticker(t) for t in qs}
    sp = sport or next((l.sport for l in legs.values() if l.sport), "")
    no_ties = sp in NO_TIES
    bands: Dict[str, List[float]] = {t: list(band(q)) for t, q in qs.items()}
    orig = {t: list(b) for t, b in bands.items()}

    # (1) tie-free moneylines: home band ∩ complement of the away band
    mls = {}
    for t, l in legs.items():
        if l.kind == "ml" and l.period is None and l.side in ("home", "away") and l.yes:
            mls[l.side] = t
    if no_ties and len(mls) == 2:
        th, ta = mls["home"], mls["away"]
        lo = max(bands[th][0], 1.0 - bands[ta][1])
        hi = min(bands[th][1], 1.0 - bands[ta][0])
        if lo > hi:
            lo = hi = (lo + hi) / 2.0
        bands[th], bands[ta] = [lo, hi], [1.0 - hi, 1.0 - lo]

    # (2) ladders
    groups: Dict[tuple, list] = {}
    for t, l in legs.items():
        k = _ladder_key(l, no_ties) if l.yes else None
        if k is not None:
            groups.setdefault(k[0], []).append((k[1], k[2], t))
    for pts in groups.values():
        if len(pts) < 2:
            continue
        by_x: Dict[float, list] = {}
        for x, o, t in pts:                             # bands on the cumulative's own orientation, merged where abscissae coincide
            lo, hi = bands[t] if o > 0 else [1.0 - bands[t][1], 1.0 - bands[t][0]]
            by_x.setdefault(x, []).append((lo, hi))
        xs = sorted(by_x)
        lo_x, hi_x = [], []
        for x in xs:
            lo = max(b[0] for b in by_x[x])
            hi = min(b[1] for b in by_x[x])
            if lo > hi:
                lo = hi = (lo + hi) / 2.0
            lo_x.append(lo)
            hi_x.append(hi)
        flo, fhi = _pava_nonincreasing(lo_x), _pava_nonincreasing(hi_x)
        fit = {x: (a, b) for x, a, b in zip(xs, flo, fhi)}
        for x, o, t in pts:
            a, b = fit[x]
            bands[t] = [a, b] if o > 0 else [1.0 - b, 1.0 - a]

    out = []
    for q in quotes:
        if q.ticker not in qs:
            continue
        lo, hi = bands[q.ticker]
        lo = min(max(lo, 0.0), 1.0)
        hi = min(max(hi, lo), 1.0)
        o_lo, o_hi = orig[q.ticker]
        if abs(lo - o_lo) < 1e-12 and abs(hi - o_hi) < 1e-12:
            out.append(q)
            continue
        res[f"proj:{q.ticker}"] = (lo + hi) / 2.0 - (o_lo + o_hi) / 2.0
        out.append(replace(q, yes_bid=(lo if (lo > 0.0 or q.yes_bid is not None) else None),
                           yes_ask=(hi if (hi < 1.0 or q.yes_ask is not None) else None)))
    return out, res
