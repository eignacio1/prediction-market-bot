"""W164.3 COPY of 162.2 / 163.2's ppl.py (edits: batch_candles falls back to /historical for empties; nfl props include KXNFLREC). Original header follows.

W162.2 library: player-prop ladders and combo (parlay) rows, scored admissibly. REPORT ONLY, no verdict, no src edits.

Population (COMMON_RULES_W161 §3): games whose tip is before FLOOR (2026-11-06T01:03Z). Decision time = tip - 1 h. A quote is the carried-forward
two-sided quote at the decision time from public Kalshi candlesticks ($0, read-only), never a candle that ends after it. Settlement is Kalshi's own
``result`` of the exact market, read only for the admissible population (``admissible()`` is asserted before any settlement is touched).

What is here
  fetch layer   ``batch_candles`` -- the batch endpoint answers EMPTY (not an error) when a call carries more than ~10 prop tickers (URL length), so
                batches are 10, a ``None`` answer is retried one ticker at a time, and a ticker that still fails is reported in ``failed``, never
                counted as "no quote". ``list_event`` -- live then /historical markets of one event.
  ladders       ``ladders`` groups player markets (legs.parse_ticker) into (side, player, stat) ladders of rungs; ``pick_main`` takes the rung whose mid
                is nearest 0.5; every other two-sided rung is HELD OUT.
  columns       mid (the bar) | standin (generic shape anchored to the ladder's own main rung, ``standin_p``) | engine (the engine's player draws,
                reweighted by the GAME anchor only, ``board_draws.anchor``) | engine_corr (same with the W161.4 correction version) | engine_rung /
                engine_corr_rung (supplement: the engine's draws tilted to the main rung, i.e. engine SHAPE at the market's LEVEL, ``engine_rung_p``).
  scoring       log loss and Brier (probabilities clipped to [0.005, 0.995], like W161.2), game-clustered percentile intervals on paired differences.
  parlays       ``lift_summary``: model lift = mean joint / mean product of its own marginals; realised lift = mean outcome / the same mean product.

The stand-in's coefficients of variation (``CV``) are constants fixed a priori from general knowledge of box-score variability, never fitted on
any outcome here; ``standin_p(..., cv_scale=)`` lets the report show how far the stand-in column moves when they are 20% lower / 25% higher.
"""
from __future__ import annotations

import math
import os
import random
import sys
import urllib.parse
from collections import defaultdict
from typing import Callable, Dict, Iterable, List, Mapping, Optional, Sequence, Tuple

import numpy as np
from scipy import stats
from scipy.optimize import brentq

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "src"))
from prediction_market_bot.board_draws import legs as L, quotes as Q  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402
from prediction_market_bot.quant import props_candles as PC  # noqa: E402

FLOOR = "2026-11-06T01:03:00Z"
MAX_AGE_S = 5400
BATCH = 10
CLIP = 0.005

# series per sport. props = the families this block scores; game = the families the game anchor reads (ML, main spread, main total)
SERIES = {
    "nba": dict(props=["KXNBAPTS", "KXNBAREB", "KXNBAAST", "KXNBA3PT"], game=["KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL"]),
    "nfl": dict(props=["KXNFLPASSYDS", "KXNFLRECYDS", "KXNFLRSHYDS", "KXNFLREC"], game=["KXNFLGAME", "KXNFLSPREAD", "KXNFLTOTAL"]),
    "nhl": dict(props=["KXNHLGOAL"], game=["KXNHLGAME", "KXNHLSPREAD", "KXNHLTOTAL"]),
}
COMBO_SERIES = ["KXMVENBASINGLEGAME", "KXMVENFLSINGLEGAME", "KXMVESPORTSMULTIGAMEEXTENDED"]

# Generic-shape stand-in: coefficient of variation of the stat around its mean, FIXED A PRIORI. Counts use a negative binomial with
# var = max(mean, (cv mean)^2) (Poisson when that is the mean); yards use a normal truncated at 0 on the integer lattice; goals are Poisson.
CV = {"points": 0.42, "rebounds": 0.55, "assists": 0.65, "threes": 0.85, "PASSYDS": 0.28, "RECYDS": 0.75, "RSHYDS": 0.70, "goals": None}
YARDS = {"PASSYDS", "RECYDS", "RSHYDS"}


# ---------------------------------------------------------------------------------------------------------------- admissibility
def admissible(tip_iso: str) -> bool:
    """W164.3 (operator addendum 12-18 15:01 PT): NO floor on props -- NFL props are in no frozen test. A game is collectable once it is OVER
    (tip + 8 h in the past), so a settlement is read only for a finished game. 163.2 / 162.2 used ``tip < FLOOR``; that rule is dropped here."""
    import time as _t
    return Q.parse_ts(tip_iso) + 8 * 3600 < _t.time()


def decision_ts(tip_iso: str) -> str:
    t = int(Q.parse_ts(tip_iso)) - 3600
    from datetime import datetime, timezone
    return datetime.fromtimestamp(t, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


# ---------------------------------------------------------------------------------------------------------------- fetch layer
def _candle_path(tickers: Sequence[str], start: int, end: int, interval: int = 1) -> str:
    q = urllib.parse.urlencode({"market_tickers": ",".join(tickers), "start_ts": start, "end_ts": end, "period_interval": interval})
    return "/markets/candlesticks?" + q


def batch_candles(fetch: Callable[[str], Optional[dict]], tickers: Sequence[str], start: int, end: int, size: int = BATCH,
                  settled_ts: Optional[dict] = None, cutoff_ts: Optional[int] = None, stats: Optional[dict] = None) -> Tuple[Dict[str, list], List[str]]:
    """({ticker: candles}, failed). A ``None`` batch answer is retried one ticker at a time; a ticker whose single call is also ``None`` is in
    ``failed`` (unknown, NOT "no quote"). A ticker the API answers for with no candles maps to [].

    W164.3: the live batch answers [] for a market settled before the historical cutoff, so every still-empty ticker (not ``failed``, not
    known to be settled on/after the cutoff via ``settled_ts``) is re-read per ticker from /historical (``props_candles.fill_historical``)."""
    out: Dict[str, list] = {}
    failed: List[str] = []
    for i in range(0, len(tickers), size):
        chunk = list(tickers[i:i + size])
        d = fetch(_candle_path(chunk, start, end))
        if d is None:
            for t in chunk:
                d1 = fetch(_candle_path([t], start, end))
                if d1 is None:
                    failed.append(t)
                    continue
                for mk in d1.get("markets", []):
                    out[mk["market_ticker"]] = mk.get("candlesticks") or []
                out.setdefault(t, [])
            continue
        for mk in d.get("markets", []):
            out[mk["market_ticker"]] = mk.get("candlesticks") or []
        for t in chunk:
            out.setdefault(t, [])
    PC.fill_historical(fetch, out, start, end, 1, settled_ts, cutoff_ts, stats, skip=failed)
    return out, failed


def list_event(fetch: Callable[[str], Optional[dict]], series: str, suffix: str) -> Dict[str, dict]:
    """Every market of one event, live listing first then /historical (live wins). {} when the event has none."""
    got: Dict[str, dict] = {}
    for path in ("/markets", "/historical/markets"):
        d = fetch(f"{path}?event_ticker={series}-{suffix}&limit=1000")
        for m in (d or {}).get("markets", []):
            got.setdefault(m["ticker"], m)
        if got:                                          # an event lives in one place; the historical call is only for events past the live cutoff
            break
    return got


def last_trade_at(candles: Sequence[dict], ts: int, max_age_s: int = 6 * 3600) -> Optional[dict]:
    """The last TRADE price (candle ``price.close``, either schema) on a candle that ends at or before ts, and its age. Not a quote: combos
    (RFQ markets) rarely carry a two-sided book, so this is the only market price they have. None when no trade in the last ``max_age_s``."""
    from prediction_market_bot.quant.props_candles import _dollars
    best = None
    for c in sorted(candles, key=lambda x: x["end_period_ts"]):
        if c["end_period_ts"] > ts:
            break
        v = _dollars(c.get("price") or {}, "close_dollars")
        if v is not None and 0.0 < v < 1.0:
            best = (v, ts - c["end_period_ts"])
    return None if best is None or best[1] > max_age_s else dict(price=best[0], age_s=best[1])


# ---------------------------------------------------------------------------------------------------------------- ladders
def ladders(quotes: Sequence[Q.Quote], results: Mapping[str, str]) -> Dict[tuple, List[dict]]:
    """{(side, player, stat): [rung, ...]} for two-sided player quotes with a yes / no settlement, sorted by line.
    rung = dict(ticker, line, bid, ask, mid, y). A ticker with no result is left out (it cannot be scored)."""
    out: Dict[tuple, List[dict]] = defaultdict(list)
    for q in quotes:
        if not Q.two_sided(q) or results.get(q.ticker) not in ("yes", "no"):
            continue
        l = L.parse_ticker(q.ticker)
        if l.kind != "player" or l.period is not None or not l.yes:
            continue
        out[(l.side, l.player, l.stat)].append(dict(ticker=q.ticker, line=l.line, bid=q.yes_bid, ask=q.yes_ask, mid=(q.yes_bid + q.yes_ask) / 2,
                                                      y=1.0 if results[q.ticker] == "yes" else 0.0))
    return {k: sorted(v, key=lambda r: r["line"]) for k, v in out.items()}


def pick_main(rungs: Sequence[dict]) -> dict:
    """The rung whose mid is nearest 0.5 (the most informative level); ties go to the lower line. Deterministic, uses no outcome."""
    return min(rungs, key=lambda r: (abs(r["mid"] - 0.5), r["line"]))


# ---------------------------------------------------------------------------------------------------------------- generic stand-in
def _sf(stat: str, mu: float, k: float, cv_scale: float) -> float:
    """P(X >= k) for the generic shape with mean mu."""
    if stat in YARDS:
        sd = max(CV[stat] * cv_scale * mu, 1e-6)
        z0 = stats.norm.cdf((-0.5 - mu) / sd)                     # mass below 0 is truncated away
        return float(max(stats.norm.sf((k - 0.5 - mu) / sd) / max(1 - z0, 1e-12), 0.0)) if k > 0 else 1.0
    cv = CV.get(stat)
    var = mu if cv is None else max(mu, (cv * cv_scale * mu) ** 2)
    if var <= mu * (1 + 1e-9):
        return float(stats.poisson.sf(k - 1, mu))
    p = mu / var
    n = mu * mu / (var - mu)
    return float(stats.nbinom.sf(k - 1, n, p))


def standin_p(stat: str, line_main: float, p_main: float, line: float, cv_scale: float = 1.0) -> Optional[float]:
    """The generic shape's P(stat >= line), its level solved so that P(stat >= line_main) = p_main (the market's mid at the main rung). None for a
    stat with no generic shape here (derived sums, anything not in CV)."""
    if stat not in CV:
        return None
    p_main = min(max(p_main, CLIP), 1 - CLIP)
    hi = 5000.0 if stat in YARDS else 400.0
    f = lambda mu: _sf(stat, mu, line_main, cv_scale) - p_main
    try:
        mu = brentq(f, 1e-3, hi, xtol=1e-6)
    except ValueError:
        return None
    return _sf(stat, mu, line, cv_scale)


# ---------------------------------------------------------------------------------------------------------------- engine columns
def engine_p(x: np.ndarray, line: float, w: Optional[np.ndarray] = None) -> float:
    ind = np.asarray(x) >= line
    return float(ind.mean()) if w is None else float((w * ind).sum())


def engine_rung_p(x: np.ndarray, line_main: float, p_main: float, line: float, w: Optional[np.ndarray] = None) -> Optional[float]:
    """Engine SHAPE at the market's LEVEL: the draws' mass above / below the main rung is rescaled to (p_main, 1 - p_main), the distribution
    inside each side kept. None when the engine has no mass on one side of the main rung (it cannot be tilted to a level it never reaches)."""
    n = len(x)
    w = np.full(n, 1.0 / n) if w is None else np.asarray(w, float)
    ind = np.asarray(x) >= line_main
    p0 = float((w * ind).sum())
    if p0 <= 1e-9 or p0 >= 1 - 1e-9:
        return None
    p_main = min(max(p_main, CLIP), 1 - CLIP)
    w1 = np.where(ind, w * p_main / p0, w * (1 - p_main) / (1 - p0))
    return float((w1 * (np.asarray(x) >= line)).sum())


# ---------------------------------------------------------------------------------------------------------------- scoring
def _c(p: float) -> float:
    return min(max(p, CLIP), 1 - CLIP)


def ll(p: float, y: float) -> float:
    p = _c(p)
    return -(y * math.log(p) + (1 - y) * math.log(1 - p))


def bs(p: float, y: float) -> float:
    return (_c(p) - y) ** 2


LOSS = {"logloss": ll, "brier": bs}


def table(rows: Sequence[Mapping], cols: Sequence[str], pairs: Sequence[Tuple[str, str]], b: int = 2000, alpha: float = 0.10) -> dict:
    """Paired scoring on the rows that carry EVERY column in ``cols`` (None = missing): mean loss per column, and per pair (a, c) the mean of
    loss(a) - loss(c) with a game-clustered percentile interval. Negative = a better. Rows without all columns are counted, not silently kept."""
    use = [r for r in rows if all(r.get(c) is not None for c in cols)]
    out = dict(rows=len(use), rows_dropped_missing_column=len(rows) - len(use), games=len({r["game"] for r in use}))
    if not use:
        return out
    for name, f in LOSS.items():
        for c in cols:
            out[f"{name}_{c}"] = float(np.mean([f(r[c], r["y"]) for r in use]))
        for a, c in pairs:
            by: Dict[str, list] = defaultdict(list)
            for r in use:
                by[r["game"]].append(f(r[a], r["y"]) - f(r[c], r["y"]))
            m, lo, hi = cluster_bootstrap(by, b=b, alpha=alpha)
            out[f"{name}_diff_{a}_minus_{c}"] = [m, lo, hi]
    return out


# ---------------------------------------------------------------------------------------------------------------- parlays
def lift_summary(rows: Sequence[Mapping], models: Sequence[str], b: int = 2000, alpha: float = 0.10, seed: int = 20261218) -> dict:
    """Rows: dict(game, y, <m>_joint, <m>_prod) per model m (``prod`` = product of that model's own marginals), None when missing.
    model lift = sum joint / sum prod; realised lift = sum y / sum prod (same set, same prod): "given this model's marginals, how much did the
    legs really co-occur". Percentile interval over game clusters (a combo is assigned to its first game)."""
    out: dict = {}
    for m in models:
        use = [r for r in rows if r.get(f"{m}_joint") is not None and r.get(f"{m}_prod") is not None and r.get(f"{m}_prod") > 0]
        if not use:
            continue
        def stat(sel):
            sp = sum(r[f"{m}_prod"] for r in sel)
            return (sum(r[f"{m}_joint"] for r in sel) / sp, sum(r["y"] for r in sel) / sp) if sp > 0 else (float("nan"), float("nan"))
        ml, rl = stat(use)
        by: Dict[str, list] = defaultdict(list)
        for r in use:
            by[r["game"]].append(r)
        keys, rng, d = sorted(by), random.Random(seed), []
        for _ in range(b):
            sel = [r for k in (rng.choice(keys) for _ in keys) for r in by[k]]
            a, c = stat(sel)
            d.append(math.log(a / c) if a > 0 and c > 0 else float("nan"))
        d = sorted(x for x in d if x == x)
        ci = [d[int(alpha / 2 * len(d))], d[min(int((1 - alpha / 2) * len(d)), len(d) - 1)]] if d else [float("nan")] * 2
        out[m] = dict(combos=len(use), games=len(by), model_lift=ml, realised_lift=rl, log_ratio_model_over_realised_ci90=ci)
    return out
