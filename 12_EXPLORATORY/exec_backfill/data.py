"""W164.5: archive loaders for the backfill. READ-ONLY, streaming, restricted to the tickers asked for (memory is bounded by one UTC day's
tickers; the callers load a day at a time). Python 3.9-safe.

Sources (all production; the demo venue is a separate exchange, GG-2073):
  books   exp_output/PRICE_ARCHIVE/prices_<day>.jsonl[.gz]             top of book, ~20 min cadence, NO size  (run_ts, yes_bid, yes_ask)
          exp_output/PRICE_ARCHIVE_DENSE/{games,props}/<day>.jsonl[.gz]  5-min snapshots near start (W124.4)    (yes_bid_dollars, yes_ask_dollars)
  depth   exp_output/PRICE_ARCHIVE/depth_<day>.jsonl[.gz]              SAMPLED per family per run (not continuous): top-of-book contracts per side
  prints  exp_output/TRADE_PRINTS/<day>.jsonl[.gz]                     public production trades, forward from 2026-11-10, PRINT_SERIES only, inside
                                                                        a market's 3 h pre-start window (archive_dense_capture.PRINT_SERIES)
          exp_output/TRADE_PRINTS/history/<day>.jsonl.gz               pulled after the fact per ticker (archive_dense_capture --mode history, W169.5);
          exp_output/TRADE_PRINTS/_covered.jsonl                       the tickers and spans that pull covers
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Set, Tuple

from prediction_market_bot.io_jsonl import open_jsonl
from prediction_market_bot.timeparse import parse_ts

ALIVE_PAD_MIN = 5   # tape is "being captured" at ts when some print (any ticker) landed within this many minutes of the order's life


def _f(x) -> Optional[float]:
    try:
        return None if x is None or x == "" else float(x)
    except (TypeError, ValueError):
        return None


def day_of(ts: float) -> str:
    return datetime.fromtimestamp(ts, timezone.utc).strftime("%Y-%m-%d")


def days_around(day: str, before: int = 1, after: int = 1) -> List[str]:
    d = datetime.strptime(day, "%Y-%m-%d")
    return [(d + timedelta(days=k)).strftime("%Y-%m-%d") for k in range(-before, after + 1)]


def _lines(path: Path) -> Iterable[dict]:
    try:
        fh = open_jsonl(path)
    except OSError:
        return
    with fh:
        for line in fh:
            if not line.strip():
                continue
            try:
                r = json.loads(line)
            except ValueError:
                continue
            if isinstance(r, dict):
                yield r


def load_books(archive: Path, dense: Path, tickers: Set[str], days: Iterable[str]) -> Dict[str, List[Tuple[float, float, float]]]:
    """ticker -> [(ts, yes_bid, yes_ask)] sorted; two-sided and uncrossed only, from the 20-min archive and the dense snapshots."""
    out: Dict[str, List[Tuple[float, float, float]]] = {}
    for day in days:
        paths = [Path(archive) / ("prices_%s.jsonl" % day), Path(dense) / "games" / ("%s.jsonl" % day), Path(dense) / "props" / ("%s.jsonl" % day)]
        for p in paths:
            for r in _lines(p):
                tk = r.get("ticker")
                if tk not in tickers:
                    continue
                t = parse_ts(r.get("run_ts"))
                yb = _f(r.get("yes_bid") if r.get("yes_bid") is not None else r.get("yes_bid_dollars"))
                ya = _f(r.get("yes_ask") if r.get("yes_ask") is not None else r.get("yes_ask_dollars"))
                if t is None or yb is None or ya is None or not (0.0 < yb < ya <= 1.0):
                    continue
                out.setdefault(tk, []).append((t.timestamp(), yb, ya))
    for v in out.values():
        v.sort()
    return out


def load_depth(archive: Path, tickers: Set[str], days: Iterable[str]) -> Dict[str, List[dict]]:
    """ticker -> depth samples sorted by ts: {ts, yes_bid, yes_ask, size_yes_bid, size_no_bid}. Rows the survey marked unusable are dropped."""
    out: Dict[str, List[dict]] = {}
    for day in days:
        for r in _lines(Path(archive) / ("depth_%s.jsonl" % day)):
            tk = r.get("ticker")
            if tk not in tickers or not r.get("usable"):
                continue
            t = parse_ts(r.get("run_ts"))
            mid, half = _f(r.get("mid_cents")), _f(r.get("half_spread_cents"))
            top = r.get("top_of_book_contracts") or {}
            sy, sn = _f(top.get("yes")), _f(top.get("no"))
            if t is None or mid is None or half is None or sy is None or sn is None:
                continue
            out.setdefault(tk, []).append({"ts": t.timestamp(), "yes_bid": (mid - half) / 100.0, "yes_ask": (mid + half) / 100.0,
                                           "size_yes_bid": sy, "size_no_bid": sn})
    for v in out.values():
        v.sort(key=lambda x: x["ts"])
    return out


def _norm_print(t: dict) -> Optional[dict]:
    ts = parse_ts(t.get("created_time"))
    yc = _f(t.get("yes_price_dollars"))
    nc = _f(t.get("no_price_dollars"))
    yc = None if yc is None else round(yc * 100)
    nc = None if nc is None else round(nc * 100)
    if yc is None:
        y2 = _f(t.get("yes_price"))
        yc = None if y2 is None else round(y2)
    if nc is None:
        n2 = _f(t.get("no_price"))
        nc = None if n2 is None else round(n2)
    if ts is None or (yc is None and nc is None):
        return None
    if yc is None:
        yc = 100 - nc
    if nc is None:
        nc = 100 - yc
    n = _f(t.get("count_fp"))
    if n is None:
        n = _f(t.get("count"))
    return {"ts": ts.timestamp(), "yes": yc, "no": nc, "n": n, "taker": t.get("taker_side")}


def load_prints(tape: Path, tickers: Set[str], days: Iterable[str]) -> Tuple[Dict[str, List[dict]], Set[int]]:
    """(ticker -> prints sorted by ts, alive) where ``alive`` is the set of UTC minutes in which the forward capture wrote ANY print (any ticker):
    the proxy for "the tape was being recorded then". Per-ticker history prints are read too but never mark a minute alive; a trade_id is kept once."""
    out: Dict[str, List[dict]] = {}
    alive: Set[int] = set()
    seen: Set[str] = set()
    for day in days:
        for sub in ("", "history"):
            for r in _lines(Path(tape) / sub / ("%s.jsonl" % day)):
                n = _norm_print(r)
                if n is None:
                    continue
                if not sub:
                    alive.add(int(n["ts"] // 60))
                if r.get("ticker") not in tickers:
                    continue
                tid = r.get("trade_id")
                if tid:
                    if tid in seen:
                        continue
                    seen.add(tid)
                out.setdefault(r["ticker"], []).append(n)
    for v in out.values():
        v.sort(key=lambda x: x["ts"])
    return out, alive


def load_coverage(tape: Path) -> Dict[str, List[Tuple[float, float]]]:
    """ticker -> spans the per-ticker history pull holds every print of."""
    out: Dict[str, List[Tuple[float, float]]] = {}
    for r in _lines(Path(tape) / "_covered.jsonl"):
        try:
            out.setdefault(r["ticker"], []).append((float(r["from"]), float(r["to"])))
        except (KeyError, TypeError, ValueError):
            continue
    return out


def covered(ticker: str, ts: float, lifetime: float, alive: Set[int], print_series, coverage: dict, tape_from: float = 0.0) -> bool:
    """True when a missing print is a real "no": the history pull holds the ticker over the order's whole life, or the forward capture was running."""
    if any(a <= ts and ts + lifetime <= b for a, b in coverage.get(ticker, ())):
        return True
    return ts >= tape_from and tape_covered(ticker, ts, lifetime, alive, print_series)


def tape_covered(ticker: str, ts: float, lifetime: float, alive: Set[int], print_series) -> bool:
    """True when ``ticker``'s series is one the capture keeps AND the capture wrote a print within ALIVE_PAD_MIN minutes of the order's life."""
    if ticker.split("-")[0] not in print_series or not alive:
        return False
    a, b = int(ts // 60) - ALIVE_PAD_MIN, int((ts + lifetime) // 60) + ALIVE_PAD_MIN
    return any(m in alive for m in range(a, b + 1))
