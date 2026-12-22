"""W170.1: forward scorer for PREREG_H-FLB-TT-1.md (DRAFT, not frozen). Pure functions, writes nothing.

net = y - (yes_ask + taker fee). z is a score test against "each rung wins with probability equal to its cost": the sample sd
is not used, because at a 0.96 cost a run with no losing game has a near-zero sd and a huge false z (33 of 33 games has
probability 0.19 under fair pricing). Rungs of one game are treated as fully correlated (conservative).
"""
from __future__ import annotations

import math
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "exec_backfill"))

from backfill import fee_of  # noqa: E402

FORWARD_START = datetime(2026, 12, 23, 0, 0, 0, tzinfo=timezone.utc)
SERIES = "KXNFLTEAMTOTAL"
MIN_MID, MAX_SPREAD, CONTRACTS = 0.90, 0.10, 100
WINDOW_S = (7200, 10800)  # the last logged quote 2 h to 3 h before start (the exploratory "2h" horizon)
LOOKS, Z, EFFECT = (350, 700, 1050), (2.96, 2.09, 1.71), 0.0154


def cost(ask: float) -> float:
    return ask + fee_of(SERIES, ask, CONTRACTS, "taker") / CONTRACTS


def record(game: str, start: float, bid: float, ask: float, y: int):
    """One market's record from its quote in the window, or None if outside the cell or before FORWARD_START."""
    mid = round((bid + ask) / 2, 4)
    if start < FORWARD_START.timestamp() or not 0 < bid < ask < 1 or ask - bid > MAX_SPREAD + 1e-9 or mid < MIN_MID:
        return None
    c = cost(ask)
    return {"game": game, "start": start, "net": y - c, "cost": c}


def games_of(recs: Iterable[dict]) -> list:
    """[(start, game, mean net, null variance)] oldest first, the order the looks take games in."""
    g: Dict[str, List[dict]] = defaultdict(list)
    for r in recs:
        g[r["game"]].append(r)
    return sorted((min(x["start"] for x in v), k, sum(x["net"] for x in v) / len(v),
                   (sum(math.sqrt(max(x["cost"] * (1 - x["cost"]), 0.0)) for x in v) / len(v)) ** 2) for k, v in g.items())


def report(recs: Iterable[dict]) -> dict:
    """Games accrued; a statistic only for a reached look, on exactly its first n games. Stops at the first crossing."""
    games = games_of(recs)
    out = {"games": len(games), "looks_planned": list(LOOKS), "looks": []}
    for n, bound in zip(LOOKS, Z):
        if len(games) < n:
            break
        part = games[:n]
        total, var = sum(x[2] for x in part), sum(x[3] for x in part)
        z = total / math.sqrt(var) if var > 0 else 0.0
        out["looks"].append({"n": n, "mean": round(total / n, 5), "z": round(z, 3), "bound": bound, "crossed": z >= bound,
                             "losing_games": sum(x[2] < 0 for x in part)})
        if z >= bound:
            break
    return out
