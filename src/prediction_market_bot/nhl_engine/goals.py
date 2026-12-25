"""Team goals as a shared-factor count distribution, with Kalshi's overtime / shootout settlement (W97.4 Part B).

Regulation goals: H ~ Poisson(lam_h * G), A ~ Poisson(lam_a * G), G ~ Gamma(shape=k, scale=1/k) shared by both teams.
Marginals are negative binomial (variance lam + lam^2/k); the shared G gives a positive score correlation
corr = sqrt(lam_h*lam_a) * var(G) / sqrt((1+lam_h*var(G)) (1+lam_a*var(G)))-ish, measured, not assumed (``score_corr``).
k = inf is the independent Poisson. Which of the two fits is a measured choice (results_W97_4.md), not a default.

Settlement (Kalshi KXNHLGAME / SPREAD / TOTAL / TEAMTOTAL rules, read 2026-10-30): goals in regulation and overtime
count as normal; a shootout winner is credited ONE goal. So a regulation tie is always broken: the OT/SO winner ends
one goal ahead, the total is 2h+1, and the loser's team total is unchanged. The moneyline includes OT/SO.
Empty-net goals are inside the regulation counts (the dispersion k absorbs them); they are not modelled separately.

Applies to regular-season and playoff-regular-format games. Does not apply to playoff overtime (sudden-death 20-min
periods: a tie is broken by goals, not a single credited goal).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class GoalSample:
    home: np.ndarray   # final settled goals per simulation (OT/SO credit included)
    away: np.ndarray
    reg_home: np.ndarray
    reg_away: np.ndarray


def simulate(lam_h: float, lam_a: float, k: float = np.inf, p_home_ot: float = 0.5, n: int = 200000,
             seed: int = 0, tie_odds: float = 1.0, link: float = 0.0) -> GoalSample:
    """``tie_odds`` multiplies the odds of a regulation tie (importance-resampled from the one joint sample, so every
    ladder stays coherent); 1.0 is the unmodified distribution. Measured NHL ties run above independent Poisson.
    ``link`` (W181.3) re-pairs home and away scores (``reshape_away``); 0.0 is the unmodified draws."""
    rng = np.random.default_rng(seed)
    if np.isfinite(k):
        g = rng.gamma(k, 1.0 / k, size=n)
    else:
        g = np.ones(n)
    h = rng.poisson(lam_h * g)
    a = rng.poisson(lam_a * g)
    if tie_odds != 1.0:
        w = np.where(h == a, tie_odds, 1.0)
        idx = rng.choice(n, size=n, p=w / w.sum())
        h, a = h[idx], a[idx]
    if link:
        a = reshape_away(h, a, link, seed + 2_000_003)
    tie = h == a
    home_wins_ot = rng.random(n) < p_home_ot
    fh = h + (tie & home_wins_ot)
    fa = a + (tie & ~home_wins_ot)
    return GoalSample(fh, fa, h, a)


def reshape_away(h: np.ndarray, a: np.ndarray, link: float, seed: int, iters: int = 200) -> np.ndarray:
    """A re-ordering of ``a`` against ``h`` so the two scores move together by ``link`` (negative: against each other). Cells are tilted by
    exp(link * (h - mean)(a - mean)) and refitted to what must not move: each side's goal counts (every team-total price), the tied draws (left
    exactly where they are, so the overtime credit is unchanged) and the number of home regulation wins (the moneyline; off by a few draws of rounding).
    ``h`` is returned untouched and the new ``a`` holds the same values, so no team's average can change."""
    off = np.flatnonzero(h != a)
    if off.size == 0:
        return a
    hv, av = h[off], a[off]
    k = int(max(hv.max(), av.max())) + 1
    base = np.zeros((k, k))
    np.add.at(base, (hv, av), 1.0)
    r, c = base.sum(axis=1), base.sum(axis=0)
    i, j = np.indices((k, k))
    upper = i > j
    u_mass = base[upper].sum()
    t = np.outer(r, c) * np.exp(link * (i - hv.mean()) * (j - av.mean()))
    t[i == j] = 0.0
    for _ in range(iters):
        t *= np.divide(r, t.sum(axis=1), out=np.zeros(k), where=t.sum(axis=1) > 0)[:, None]
        t *= np.divide(c, t.sum(axis=0), out=np.zeros(k), where=t.sum(axis=0) > 0)[None, :]
        up = t[upper].sum()
        if 0 < up < t.sum():
            lo_scale = (off.size - u_mass) / (t.sum() - up)
            t[upper] *= u_mass / up
            t[~upper] *= lo_scale
    cnt = np.floor(t + 1e-9).astype(np.int64)
    rr, cc = r.astype(np.int64) - cnt.sum(axis=1), c.astype(np.int64) - cnt.sum(axis=0)
    frac = t - cnt
    for flat in np.argsort(-frac, axis=None, kind="stable"):
        x, y = divmod(int(flat), k)
        if x != y and rr[x] > 0 and cc[y] > 0:
            cnt[x, y] += 1
            rr[x] -= 1
            cc[y] -= 1
    while rr.sum() > 0:                                  # what rounding left over, never onto a tie
        x, y = int(np.argmax(rr)), int(np.argmax(cc))
        if x != y:
            cnt[x, y] += 1
        else:                                            # open a filled cell (p, q) and close x and y through it
            free = np.argwhere(cnt > 0)
            p, q = next((int(p), int(q)) for p, q in free if p != x and q != x)
            cnt[p, q] -= 1
            cnt[p, x] += 1
            cnt[x, q] += 1
        rr[x] -= 1
        cc[y] -= 1
    rng = np.random.default_rng(seed)
    out = a.copy()
    for x in range(k):
        idx = off[hv == x]
        if idx.size:
            out[rng.permutation(idx)] = np.repeat(np.arange(k), cnt[x])
    return out


def split_periods_linked(reg: np.ndarray, shares, tilt, seed: int, iters: int = 60) -> np.ndarray:
    """(n, 3) period goals summing to ``reg``, with the three periods linked by ``tilt`` = (t12, t13, t23). Held to the unlinked multinomial split:
    each period's goal distribution (every period price) and each draw's regulation total. Within each total the splits are dealt by largest remainder."""
    from math import lgamma
    n = len(reg)
    p_n = np.bincount(reg) / n
    k = len(p_n)
    v1, v2, v3 = np.indices((k, k, k))
    tot = v1 + v2 + v3
    ok = tot < k
    fact = np.array([lgamma(x + 1) for x in range(3 * k)])
    lp = np.log(np.asarray(shares, float))
    log_m = fact[tot] - fact[v1] - fact[v2] - fact[v3] + v1 * lp[0] + v2 * lp[1] + v3 * lp[2]
    base = np.where(ok, np.exp(np.where(ok, log_m, 0.0)) * p_n[np.minimum(tot, k - 1)], 0.0)
    means = [float(p_n @ np.arange(k)) * float(x) for x in shares]
    d1, d2, d3 = v1 - means[0], v2 - means[1], v3 - means[2]
    q = base * np.exp(np.clip(tilt[0] * d1 * d2 + tilt[1] * d1 * d3 + tilt[2] * d2 * d3, -30, 30))
    margins = [base.sum(axis=(1, 2)), base.sum(axis=(0, 2)), base.sum(axis=(0, 1))]
    flat_tot = np.where(ok, tot, k).ravel()
    for _ in range(iters):
        for ax, m in enumerate(margins):
            now = q.sum(axis=tuple(x for x in range(3) if x != ax))
            shape = [1, 1, 1]
            shape[ax] = k
            q *= np.divide(m, now, out=np.zeros(k), where=now > 0).reshape(shape)
        now = np.bincount(flat_tot, weights=q.ravel(), minlength=k + 1)[:k]
        scale = np.append(np.divide(p_n, now, out=np.zeros(k), where=now > 0), 0.0)
        q *= scale[flat_tot].reshape(q.shape)
    rng = np.random.default_rng(seed)
    out = np.zeros((n, 3), dtype=np.int64)
    for total in np.flatnonzero(p_n):
        idx = np.flatnonzero(reg == total)
        cells = np.argwhere(tot == total)
        w = q[tot == total]
        w = w / w.sum() * idx.size
        take = np.floor(w).astype(np.int64)
        take[np.argsort(-(w - take), kind="stable")[: idx.size - take.sum()]] += 1
        out[rng.permutation(idx)] = np.repeat(cells, take, axis=0)
    return out


def p_moneyline_home(s: GoalSample) -> float:
    return float(np.mean(s.home > s.away))


def p_home_wins_by_over(s: GoalSample, strike: float) -> float:
    """P(home wins by over ``strike`` goals), strike = N-0.5 (Kalshi 'wins by over N-0.5 goals')."""
    return float(np.mean((s.home - s.away) > strike))


def p_away_wins_by_over(s: GoalSample, strike: float) -> float:
    return float(np.mean((s.away - s.home) > strike))


def p_total_over(s: GoalSample, strike: float) -> float:
    return float(np.mean((s.home + s.away) > strike))


def p_team_total_over(s: GoalSample, side: str, strike: float) -> float:
    x = s.home if side == "home" else s.away
    return float(np.mean(x > strike))


def score_corr(s: GoalSample) -> float:
    return float(np.corrcoef(s.reg_home, s.reg_away)[0, 1])


def price_board(s: GoalSample, spreads=(0.5, 1.5, 2.5, 3.5), totals=(3.5, 4.5, 5.5, 6.5, 7.5, 8.5),
                team_totals=(0.5, 1.5, 2.5, 3.5, 4.5, 5.5)) -> dict:
    """Every number is a sample frequency of the one joint distribution, so every ladder is coherent by construction."""
    return {
        "moneyline_home": p_moneyline_home(s),
        "home_wins_by_over": {x: p_home_wins_by_over(s, x) for x in spreads},
        "away_wins_by_over": {x: p_away_wins_by_over(s, x) for x in spreads},
        "total_over": {x: p_total_over(s, x) for x in totals},
        "home_goals_over": {x: p_team_total_over(s, "home", x) for x in team_totals},
        "away_goals_over": {x: p_team_total_over(s, "away", x) for x in team_totals},
        "score_corr": score_corr(s),
    }


def poisson_tie_prob(lam_h: np.ndarray, lam_a: np.ndarray, kmax: int = 25) -> np.ndarray:
    """Exact P(H == A) for independent Poisson(lam_h), Poisson(lam_a), per game."""
    from math import lgamma
    k = np.arange(kmax + 1)
    lg = np.array([lgamma(i + 1) for i in k])
    lh = np.asarray(lam_h, float)[:, None]; la = np.asarray(lam_a, float)[:, None]
    ph = np.exp(-lh + k * np.log(lh) - lg); pa = np.exp(-la + k * np.log(la) - lg)
    return (ph * pa).sum(axis=1)


def fit_dispersion(h: np.ndarray, a: np.ndarray, lam_h: np.ndarray, lam_a: np.ndarray) -> float:
    """Method-of-moments shared-factor shape k from regulation goals given per-game rates: Cov(H,A) = lam_h*lam_a*var(G),
    var(G) = 1/k. Returns np.inf when the covariance is not positive (the independent Poisson)."""
    resid = (h - lam_h) * (a - lam_a)
    denom = float(np.mean(lam_h * lam_a))
    v = float(np.mean(resid)) / denom if denom > 0 else 0.0
    return float(1.0 / v) if v > 1e-9 else float("inf")
