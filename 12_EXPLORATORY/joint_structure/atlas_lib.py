"""W161.4 atlas machinery, sport-free. A *unit* is one realised pair in one game (a player's points and threes; two teammates' points; margin and total).

Statistic: the normal-score (Gaussian-copula) correlation, so it does not depend on a stat's marginal shape or on the game's mean.
  realised  z = Phi^-1(randomised PIT of the realised value inside THE GAME'S OWN DRAWS); rho_real = corr(zx, zy) pooled over units.
  draws     rho_draw = corr of the draws' normal scores inside the game, averaged over the same units.
Both read the draws' marginals, so a level error moves neither; only the dependence is compared. ``w`` (n,) are anchor weights (None = raw draws).
Price impact: the change in a typical 2-leg same-game parlay price (legs at the rounded mean of each stat) if the draws' dependence were scaled to the realised one,
joint moved by (rho_real - rho_draw) * phi(z1) phi(z2), the Gaussian-copula derivative at the legs' own marginals (first order). Cents of a $1 contract and as a share of the independent price.
"""
from __future__ import annotations

from collections import defaultdict

import numpy as np
from scipy.special import ndtri


def nscore(x: np.ndarray, w: np.ndarray | None = None, rng: np.random.Generator | None = None) -> np.ndarray:
    """(Weighted) normal scores of each draw. Ties sit at the mid-rank of their group, or, given ``rng``, at a uniform point inside it: the SAME randomised PIT
    the realised side uses, so a discrete stat (0/1/2 goals, 0..5 threes) is attenuated identically on both sides and the gap is not a counting artefact."""
    x = np.asarray(x, float)
    n = len(x)
    w = np.full(n, 1.0 / n) if w is None else np.asarray(w, float)
    u_vals, inv = np.unique(x, return_inverse=True)
    gw = np.bincount(inv, weights=w, minlength=len(u_vals))
    before = np.cumsum(gw) - gw
    u = before + (0.5 if rng is None else rng.random(len(gw))) * gw
    if rng is not None:
        u = before[inv] + rng.random(n) * gw[inv]           # a fresh point inside the group for EACH draw
        return ndtri(np.clip(u, 0.5 / n, 1 - 0.5 / n))
    return ndtri(np.clip(u, 0.5 / n, 1 - 0.5 / n))[inv]


def pit_z(draws: np.ndarray, real: float, rng: np.random.Generator, w: np.ndarray | None = None) -> float:
    d = np.asarray(draws, float)
    n = len(d)
    w = np.full(n, 1.0 / n) if w is None else np.asarray(w, float)
    lo, hi = float(w[d < real].sum()), float(w[d <= real].sum())
    u = lo + rng.random() * (hi - lo)
    return float(ndtri(min(max(u, 0.5 / n), 1 - 0.5 / n)))


def wcorr(a: np.ndarray, b: np.ndarray, w: np.ndarray | None = None) -> float:
    n = len(a)
    w = np.full(n, 1.0 / n) if w is None else np.asarray(w, float)
    ma, mb = (w * a).sum(), (w * b).sum()
    va, vb = (w * (a - ma) ** 2).sum(), (w * (b - mb) ** 2).sum()
    return float((w * (a - ma) * (b - mb)).sum() / np.sqrt(va * vb)) if va > 0 and vb > 0 else float("nan")


def make_unit(pair: str, gid, xd, yd, xr, yr, leg_x, leg_y, rng, w=None, key: str = "", real_x=None, real_y=None) -> dict | None:
    """xd, yd: the two draw vectors (same index); xr, yr: the realised values; leg_x / leg_y: boolean legs over the draws (the typical parlay's legs)."""
    rho = wcorr(nscore(xd, w, rng), nscore(yd, w, rng), w)
    if not np.isfinite(rho):
        return None
    n = len(xd)
    ww = np.full(n, 1.0 / n) if w is None else np.asarray(w, float)
    p1, p2 = float(ww[leg_x].sum()), float(ww[leg_y].sum())
    pj = float(ww[leg_x & leg_y].sum())
    # centred product of the realised leg outcomes: its mean is the realised covariance of the two legs GIVEN the draws' marginals, so a marginal miss cancels
    hit = None if real_x is None else (float(bool(real_x)) - p1) * (float(bool(real_y)) - p2)
    return dict(pair=pair, gid=gid, key=key, zx=pit_z(xd, xr, rng, w), zy=pit_z(yd, yr, rng, w), rho=rho, p1=p1, p2=p2, pj=pj, hit=hit)


def summarize(units: list, n_boot: int = 1000, seed: int = 7) -> dict:
    """{pair: {n_units, n_games, rho_real [lo90, hi90], rho_draws, gap (draws - real) [lo90, hi90], price_impact_c, rel_impact}} game-clustered."""
    by = defaultdict(list)
    for u in units:
        by[u["pair"]].append(u)
    rng = np.random.default_rng(seed)
    out = {}
    for pair, us in by.items():
        gids = sorted({u["gid"] for u in us}, key=str)
        gi = {g: i for i, g in enumerate(gids)}
        G = len(gids)
        S = np.zeros((G, 10))        # n, sum zx, zy, zx2, zy2, zxzy, rho, impact(c), rel
        for u in us:
            if not (np.isfinite(u["zx"]) and np.isfinite(u["zy"])):
                continue
            i = gi[u["gid"]]
            S[i, :7] += [1, u["zx"], u["zy"], u["zx"] ** 2, u["zy"] ** 2, u["zx"] * u["zy"], u["rho"]]
            if u.get("hit") is not None:
                S[i, 7:10] += [1, u["pj"] - u["p1"] * u["p2"], u["hit"]]
        cnt = rng.multinomial(G, np.full(G, 1.0 / G), size=n_boot).astype(float)
        T = np.vstack([S.sum(0), cnt @ S])

        def real_rho(t):
            n_, sx, sy, sxx, syy, sxy = t[:, 0], t[:, 1], t[:, 2], t[:, 3], t[:, 4], t[:, 5]
            cov = sxy / n_ - sx * sy / n_ ** 2
            return cov / np.sqrt((sxx / n_ - (sx / n_) ** 2) * (syy / n_ - (sy / n_) ** 2))
        rr = real_rho(T)
        rd = T[:, 6] / T[:, 0]
        gap = rd - rr
        rho_real, rho_draw = float(rr[0]), float(rd[0])
        ratio = rho_real / rho_draw if abs(rho_draw) > 1e-6 else 1.0
        cov_ex = np.array([(u["pj"] - u["p1"] * u["p2"]) for u in us])
        ind = np.array([u["p1"] * u["p2"] for u in us])
        from scipy.stats import norm
        pz = lambda p: norm.pdf(norm.ppf(np.clip(p, 1e-6, 1 - 1e-6)))
        dens = np.array([pz(u["p1"]) * pz(u["p2"]) for u in us])          # d joint / d rho for a Gaussian copula at these legs
        impact = float(np.mean(dens) * abs(rho_real - rho_draw)) * 100
        lift = {}
        if T[0, 7] > 0:
            de, re = T[:, 8] / T[:, 7], T[:, 9] / T[:, 7]          # mean 2-leg covariance (price above independent): draws vs realised
            err = de - re
            lift = dict(parlay_cov_draws_c=float(de[0] * 100), parlay_cov_realised_c=float(re[0] * 100), parlay_lift_err_c=float(err[0] * 100),
                        parlay_lift_err_lo90_c=float(np.percentile(err[1:], 5) * 100), parlay_lift_err_hi90_c=float(np.percentile(err[1:], 95) * 100))
        out[pair] = dict(**lift, n_units=int(T[0, 0]), n_games=G, rho_real=rho_real, rho_real_lo90=float(np.percentile(rr[1:], 5)), rho_real_hi90=float(np.percentile(rr[1:], 95)),
                         rho_draws=rho_draw, gap=float(gap[0]), gap_lo90=float(np.percentile(gap[1:], 5)), gap_hi90=float(np.percentile(gap[1:], 95)),
                         mean_cov_excess_c=float(np.mean(cov_ex) * 100), mean_indep_price_c=float(np.mean(ind) * 100), ratio_real_over_draws=float(ratio),
                         price_impact_c=impact, rel_impact=float(impact / 100 / np.mean(ind)) if np.mean(ind) > 0 else None)
    return out
