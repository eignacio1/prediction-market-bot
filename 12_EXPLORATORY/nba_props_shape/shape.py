"""W165.4 (copied from 163.2, NBA stats): generic families for NBA player stat ladders. points = skewed continuous family on the integer lattice; rebounds / assists / threes = zero-inflated negative binomial (Poisson at alpha 0).

ORIGINAL 163.2 text: generic families for NFL player stat ladders. Every family is anchored the way 162.2's stand-in was: its level is solved so that
P(stat >= main rung) equals the ladder's own main-rung mid, then it prices every other rung. Shape parameters (sigma / shape / zero mass /
dispersion) are CHOSEN on the selection set only (``select``), then frozen for scoring.

  normal      162.2's stand-in (truncated normal on yards with a fixed CV; Poisson on counts) -- the baseline whose gap is the measured room
  hurdle_ln   P(0)=pi0, body lognormal(m, sigma)         (yards: right skew, point mass at 0)
  hurdle_gm   P(0)=pi0, body gamma(shape k, scale)       (yards)
  hurdle_nb   counts: P(0)=pi0 extra, body negative binomial with dispersion alpha (var = mu + alpha mu^2); alpha=0 -> Poisson
Strike convention: ticker number N means stat >= N; the continuous body is evaluated at N - 0.5 (continuity correction, as in 162.2).
"""
import itertools, math, sys, os
import numpy as np
from scipy import stats
from scipy.optimize import brentq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ppl

YARDS = {"points"}                         # skewed continuous family (name kept from 163.2)
COUNTS = {"rebounds", "assists", "threes"}
CLIP = ppl.CLIP


def _q(p, pi0):                       # body survival target after removing the zero mass
    return min(max(p / (1 - pi0), 1e-6), 1 - 1e-6)


def sf_ln(x, m, s): return float(stats.norm.sf((math.log(max(x, 1e-9)) - m) / s))
def p_ln(line_main, p_main, line, pi0, sigma):
    q = _q(min(max(p_main, CLIP), 1 - CLIP), pi0)
    xm = max(line_main - 0.5, 0.5)
    m = math.log(xm) - sigma * stats.norm.isf(q)
    return (1 - pi0) * sf_ln(max(line - 0.5, 1e-9), m, sigma)


def p_gm(line_main, p_main, line, pi0, k):
    q = _q(min(max(p_main, CLIP), 1 - CLIP), pi0)
    xm = max(line_main - 0.5, 0.5)
    scale = xm / stats.gamma.isf(q, k)
    return (1 - pi0) * float(stats.gamma.sf(max(line - 0.5, 1e-9), k, scale=scale))


def _nb_sf(k, mu, alpha):
    if alpha <= 1e-9:
        return float(stats.poisson.sf(k - 1, mu))
    r = 1 / alpha
    return float(stats.nbinom.sf(k - 1, r, r / (r + mu)))


def p_nb(line_main, p_main, line, pi0, alpha):
    """Zero-inflated NB: P(X>=k) = (1-pi0) * NB_sf(k) for k >= 1."""
    q = _q(min(max(p_main, CLIP), 1 - CLIP), pi0)
    try:
        mu = brentq(lambda m: _nb_sf(line_main, m, alpha) - q, 1e-3, 200.0, xtol=1e-6)
    except ValueError:
        return None
    return (1 - pi0) * _nb_sf(line, mu, alpha) if line >= 1 else 1.0


def normal_p(stat, line_main, p_main, line):
    if stat in COUNTS:                                  # the plain generic count is Poisson
        return p_nb(line_main, p_main, line, 0.0, 0.0)
    return ppl.standin_p(stat, line_main, p_main, line)


# parameter grids (the selection set picks one point per stat)
GRID = {
    "hurdle_ln": [dict(pi0=z, sigma=s) for z in (0.0, 0.03, 0.08) for s in (0.25, 0.35, 0.45, 0.6, 0.8)],
    "hurdle_gm": [dict(pi0=z, k=k) for z in (0.0, 0.03, 0.08) for k in (3.0, 5.0, 8.0, 14.0, 25.0)],
    "hurdle_nb": [dict(pi0=z, alpha=a) for z in (0.0, 0.05, 0.1) for a in (0.0, 0.05, 0.1, 0.25, 0.5, 1.0)],
}
FAMS_FOR = {"yards": ("hurdle_ln", "hurdle_gm"), "counts": ("hurdle_nb",)}
FN = {"hurdle_ln": p_ln, "hurdle_gm": p_gm, "hurdle_nb": p_nb}


def price(fam, params, line_main, p_main, line):
    return FN[fam](line_main, p_main, line, **params)


def select(rows_sel, stat):
    """Best (family, params) for ``stat`` by mean log loss over the selection rows (dicts with y, line, main_line, main_mid). Returns
    (best, table) where table lists every grid point's selection log loss (so the choice is auditable). Selection set only."""
    kind = "counts" if stat in COUNTS else "yards"
    res = []
    for fam in FAMS_FOR[kind]:
        for prm in GRID[fam]:
            ls = []
            for r in rows_sel:
                p = price(fam, prm, r["main_line"], r["main_mid"], r["line"])
                if p is None:
                    ls = None; break
                ls.append(ppl.ll(p, r["y"]))
            if ls:
                res.append(dict(family=fam, params=prm, logloss=float(np.mean(ls)), n=len(ls)))
    res.sort(key=lambda d: d["logloss"])
    return (res[0] if res else None), res
