"""W182.3: a second price for every NFL market, from the same simulated games, centred on OUR margin and the MARKET'S total.

Switch: env ``PM_NFL_OWN_CENTRE`` = ``1`` / ``on`` (anything else, or unset, is OFF). OFF reads nothing and writes nothing.

The rows go to their own file (``LEDGER``), never into the challenger ledger: two order jobs and the settle job read that one by ticker.
Logging only: no order, no size, Kelly 0. Our margin is the number ``nfl_engine/game_rating.py`` stamps on the draws
(``PM_NFL_GAME_RATING``); a game without it gets no row and is counted in the run's status row. Our total adds nothing to the close
(t -0.5 on 678 games, 12_EXPLORATORY/nfl_rating_180), so the total stays the one the draws were built on.

Method: exponential tilt ``w proportional to exp(a*margin + b*total)`` on the games already simulated (``board_v2._tilt``), so the median
margin is ours and the median total is unchanged. No second simulation. ``ess`` is how many different games still count: draws that are
copies of one game (the resampled draws repeat) are merged before it is computed.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Callable, Optional, Sequence

import numpy as np

from prediction_market_bot.board_draws import legs as L
from prediction_market_bot.board_draws import price as P

SWITCH = "PM_NFL_OWN_CENTRE"
LEDGER = "exp_output/BOARD_OWN_CENTRE/BOARD_OWN_CENTRE.jsonl"
SCHEMA = "board_own_centre_v1"
STAMP_MARGIN = "game_rating_margin"          # written by game_rating.stamp
MIN_ESS = 200.0                              # below this the reweighted price is logged as status "thin", never as ok
ROOT = Path(__file__).resolve().parents[3]


def enabled() -> bool:
    return str(os.environ.get(SWITCH, "")).strip().lower() in ("1", "on", "true", "yes")


def our_margin(draws) -> Optional[float]:
    try:
        return float(draws.inputs_stamp[STAMP_MARGIN])
    except (KeyError, TypeError, ValueError):
        return None


def market_total(draws) -> Optional[float]:
    """The total the draws were anchored on (``market_anchor`` stamp, "line=..;total=..;..")."""
    try:
        parts = dict(p.split("=", 1) for p in str(draws.inputs_stamp["market_anchor"]).split(";"))
        return float(parts["total"])
    except (KeyError, ValueError):
        return None


def _distinct_ess(draws, w: np.ndarray) -> float:
    """ESS over distinct games. A game is every score and player number of one draw, folded into one 64-bit mark column by column: the
    box has no room to stack the columns (20,000 draws by some 500 columns)."""
    mark = np.zeros(len(w), dtype=np.uint64)
    r = np.random.default_rng(0)
    for col in (draws.home, draws.away, *draws.players.values()):
        mark ^= np.asarray(col).astype(np.int64).astype(np.uint64)
        mark *= np.uint64(int(r.integers(1, 2**62)) * 2 + 1)        # odd, so no step loses a difference
        mark ^= mark >> np.uint64(29)
    _, inv = np.unique(mark, return_inverse=True)
    by_game = np.bincount(inv.reshape(-1), weights=w)
    return float(1.0 / (by_game ** 2).sum())


def _median_gap(m: np.ndarray, p: np.ndarray, line: float) -> float:
    lo = np.floor(line - 0.5) + 0.5
    w = line - lo
    return float((1 - w) * p[m > lo].sum() + w * p[m > lo + 1.0].sum()) - 0.5


def _tilt(w: np.ndarray, m: np.ndarray, t: np.ndarray, line: float, total: float) -> tuple:
    """``nfl_engine.board_v2._tilt``, copied: importing that module loads pandas and some 50 MB this process does not otherwise need.
    tests/test_w182_3_nfl.py holds the two equal."""
    def pmf(a_, b_):
        x = np.log(np.maximum(w, 1e-300)) + a_ * m + b_ * t
        q = np.exp(x - x.max())
        return q / q.sum()

    def bisect(value, target, make):
        lo, hi = -1.0, 1.0
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if _median_gap(value, make(mid), target) < 0:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)

    a = b = 0.0
    for _ in range(12):
        a = bisect(m, line, lambda x: pmf(x, b))
        b = bisect(t, total, lambda x: pmf(a, x))
    return pmf(a, b), a, b


def reweight(draws, margin: float, total: float) -> dict:
    """{"w": weights over the draws (sum 1), "ess": distinct games still counting, "a", "b"} with median margin ``margin``."""
    m = np.asarray(draws.home, int) - np.asarray(draws.away, int)
    t = np.asarray(draws.home, int) + np.asarray(draws.away, int)
    uniq, cnt = np.unique(np.stack([m, t], axis=1), axis=0, return_counts=True)
    _, a, b = _tilt(cnt / cnt.sum(), uniq[:, 0].astype(float), uniq[:, 1].astype(float), float(margin), float(total))
    x = a * m + b * t
    w = np.exp(x - x.max())
    w /= w.sum()
    return {"w": w, "ess": _distinct_ess(draws, w), "a": float(a), "b": float(b)}


def price_rows(rows: Sequence[dict], draws_for: Callable, now_iso: str, sink: Optional[Callable] = None) -> tuple:
    """(rows, counts) for the NFL tickers among ``rows`` (the challenger's output, read only). One game in hand at a time.
    With ``sink`` each row goes to it and the list stays empty."""
    by_game: dict = {}
    for r in rows:
        if r.get("ticker") and not r.get("error") and r.get("game_key"):
            by_game.setdefault(r["game_key"], []).append(r)
    out: list = []
    emit = sink or out.append
    counts = {"games": 0, "rows": 0, "no_rating": 0, "no_draws": 0, "failed": 0}
    for gk, game_rows in by_game.items():
        try:
            if str(game_rows[0].get("sport", "")).lower() not in ("", "nfl") or "NFL" not in str(game_rows[0]["ticker"]):
                continue
            d = draws_for(gk)
            if d is None or d.sport != "nfl":
                counts["no_draws"] += 1
                continue
            margin, total = our_margin(d), market_total(d)
            if margin is None or total is None:
                counts["no_rating"] += 1
                continue
            rw = reweight(d, margin, total)
            status = "ok" if rw["ess"] >= MIN_ESS else "thin"
            counts["games"] += 1
            for r in game_rows:
                leg = L.parse_ticker(r["ticker"])
                if leg.kind is None:
                    continue
                own = P.price_leg(d, leg, rw["w"])
                if own["p"] is None:
                    continue
                games = P.price_leg(d, leg)["p"]                     # the same games at the centre they were built on
                flip = not leg.yes
                emit({"schema": SCHEMA, "ts": now_iso, "ticker": r["ticker"], "event": r.get("event"), "game_key": gk,
                            "own_p": 1.0 - own["p"] if flip else own["p"], "games_p": 1.0 - games if flip else games,
                            "market_anchored_p": r.get("anchored_p"), "yes_bid": r.get("yes_bid"), "yes_ask": r.get("yes_ask"),
                            "our_margin": margin, "market_total": total, "ess": round(rw["ess"], 1), "n": d.n, "status": status,
                            "model_id": d.model_id, "orders": False, "kelly_fraction": 0})
                counts["rows"] += 1
        except Exception as e:  # noqa: BLE001  (a second price never costs the run its first one)
            counts["failed"] += 1
            emit({"schema": SCHEMA, "ts": now_iso, "game_key": gk, "status": f"error:{type(e).__name__}: {e}"[:200],
                        "orders": False, "kelly_fraction": 0})
    return out, counts


def side_log(rows: Sequence[dict], draws_for: Callable, now_iso: str, *, path: Optional[str] = None) -> Optional[dict]:
    """The one call from ``challenger.run``. OFF returns None before touching anything. Never raises, never changes ``rows``."""
    if not enabled():
        return None
    try:
        dest = Path(path) if path else ROOT / LEDGER
        fh = None

        def write(row):
            nonlocal fh
            if fh is None:                       # the file is made by the first row, so a run with nothing to say leaves none
                dest.parent.mkdir(parents=True, exist_ok=True)
                fh = open(dest, "a")
            fh.write(json.dumps(row, sort_keys=True, default=str) + "\n")

        try:
            _, counts = price_rows(rows, draws_for, now_iso, sink=write)
            if fh is not None or counts["no_rating"]:
                write({"schema": SCHEMA, "ts": now_iso, "status": "run", **counts, "orders": False, "kelly_fraction": 0})
        finally:
            if fh is not None:
                fh.close()
        return counts
    except Exception as e:  # noqa: BLE001
        print(f"own_centre failed: {type(e).__name__}: {e}")
        return None
