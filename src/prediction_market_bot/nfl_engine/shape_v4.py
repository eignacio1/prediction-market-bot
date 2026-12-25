"""W179.4 step 5 + W180.3: the shape of the final score around the line.

W180.3 adds the fitted winning-margin correction (``correct_margins``), used by draws_adapter behind ``PM_NFL_SIM_V4`` (default OFF).
The W179.4 total widening below is still called by nothing.


One situation failed the shape test (12_EXPLORATORY/nfl_price_179/SHAPE.md): games with a closing total under 40 land further from
the total than board_v3 says (D 1.35, 287 games 2016 to October 2026). The fix widens total points only and leaves the centre where the
market put it. Every other game, and the margin's width, are unchanged. Pure: no file, clock or network."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from prediction_market_bot.nfl_engine.board_v2 import _tilt

LOW_TOTAL = 40.0
LOW_TOTAL_MULT = 1.16          # sqrt(1.347); leave-one-season-out values are in S2_FIT.md


@dataclass(frozen=True)
class Shape:
    total_sd_mult: float
    reason: str


def shape_for(total: float) -> Shape:
    if total < LOW_TOTAL:
        return Shape(LOW_TOTAL_MULT, f"total {total:g} is under {LOW_TOTAL:g}: low-total games have missed the total by about "
                                     f"{LOW_TOTAL_MULT - 1:.0%} more than the board's spread")
    return Shape(1.0, f"total {total:g}: the board's shape held, left alone")


def moments(w: np.ndarray, m: np.ndarray, t: np.ndarray) -> dict:
    """Standard deviation of margin and total, and the correlation of the two teams' points."""
    h, a = (t + m) / 2, (t - m) / 2
    sd = lambda v: float(np.sqrt(w @ (v - w @ v) ** 2))
    cov = float(w @ ((h - w @ h) * (a - w @ a)))
    return {"sd_margin": sd(m), "sd_total": sd(t), "corr": cov / (sd(h) * sd(a))}


def margin_factor(m: np.ndarray, factors) -> np.ndarray:
    """The correction multiplier for each draw's final margin: ``factors[k]`` for |margin| k, the last entry for everything bigger."""
    f = np.asarray(factors, float)
    return f[np.minimum(np.abs(m), len(f) - 1).astype(int)]


def correct_margins(w: np.ndarray, m: np.ndarray, t: np.ndarray, line: float, total: float, factors) -> np.ndarray:
    """Weights with each winning margin re-weighted to how often it happens in life, then re-centred on (line, total)."""
    q = w * margin_factor(m, factors)
    return _tilt(q / q.sum(), m, t, line, total)[0]


def widen_total(w: np.ndarray, m: np.ndarray, t: np.ndarray, line: float, total: float, mult: float) -> np.ndarray:
    """Weights on the same (margin, total) support with the total's standard deviation times ``mult`` and both medians re-centred.
    ``w`` is already centred on (line, total) and sums to 1. Integer scores, so key numbers are untouched as support."""
    if mult < 1.0:
        raise ValueError("widen_total only widens")
    if mult == 1.0:
        return w
    mu = float(w @ t)
    z2 = (t - mu) ** 2 / float(w @ (t - mu) ** 2)
    want = mult * moments(w, m, t)["sd_total"]

    def at(lam: float) -> np.ndarray:
        x = np.log(np.maximum(w, 1e-300)) + lam * z2
        q = np.exp(x - x.max())
        return _tilt(q / q.sum(), m, t, line, total)[0]

    lo, hi = 0.0, 0.45
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        if moments(at(mid), m, t)["sd_total"] < want:
            lo = mid
        else:
            hi = mid
    return at(0.5 * (lo + hi))
