"""W164.4 generic count families for NHL player ladders (goals, points). Level solved so that P(X >= main rung) = the ladder's own main-rung mid (163.2's
convention); the zero mass and dispersion are CHOSEN on the selection set only, then frozen. alpha = 0, pi0 = 0 is the plain Poisson (untuned column).
  base   Bernoulli base rate of the 1+ rung (anytime goal / anytime point): the pooled selection-set frequency, one number per stat, no game information."""
import os, sys
import numpy as np
from scipy import stats
from scipy.optimize import brentq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ppl

CLIP = ppl.CLIP


def _q(p, pi0): return min(max(p / (1 - pi0), 1e-6), 1 - 1e-6)


def _nb_sf(k, mu, alpha):
    if alpha <= 1e-9:
        return float(stats.poisson.sf(k - 1, mu))
    r = 1 / alpha
    return float(stats.nbinom.sf(k - 1, r, r / (r + mu)))


def p_nb(line_main, p_main, line, pi0=0.0, alpha=0.0):
    """Zero-inflated NB: P(X >= k) = (1 - pi0) NB_sf(k), k >= 1; mean solved at the main rung."""
    q = _q(min(max(p_main, CLIP), 1 - CLIP), pi0)
    try:
        mu = brentq(lambda m: _nb_sf(line_main, m, alpha) - q, 1e-4, 50.0, xtol=1e-7)
    except ValueError:
        return None
    return (1 - pi0) * _nb_sf(line, mu, alpha) if line >= 1 else 1.0


GRID = [dict(pi0=z, alpha=a) for z in (0.0, 0.05, 0.1, 0.2) for a in (0.0, 0.1, 0.25, 0.5, 1.0, 2.0)]


def select(rows_sel):
    """Best grid point by mean log loss over the selection rows (dicts y, line, main_line, main_mid). (best, table)."""
    res = []
    for prm in GRID:
        ls = []
        for r in rows_sel:
            p = p_nb(r["main_line"], r["main_mid"], r["line"], **prm)
            if p is None:
                ls = None; break
            ls.append(ppl.ll(p, r["y"]))
        if ls:
            res.append(dict(params=prm, logloss=float(np.mean(ls)), n=len(ls)))
    res.sort(key=lambda d: d["logloss"])
    return (res[0] if res else None), res
