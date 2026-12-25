"""EXPLORATORY (SW-12, 2026-12-25): can block 181.4 see a real correction? Chance of detecting one worth c cents, one held-out season, two judges:
(old) squared error of over/under at one line; (new) slope of the stat's own miss on the predicted correction. Simulated points-like stat; the
correction's shape is assumed known, so a learned one needs more. Prints only."""
import numpy as np

r = np.random.default_rng(1)


def power(n: int, cents: float, sims: int = 400) -> tuple:
    mu = r.gamma(4, 3.5, n)
    old = new = 0
    for _ in range(sims):
        sd = 2.2 * np.sqrt(mu * 0.55 + 1)
        slope = 0.4 / sd                                   # change in P(over) per point, at a line on the mean
        d = cents / 100 / slope * r.normal(size=n)         # the true correction, worth ``cents`` root mean square
        y = mu + d + sd * r.normal(size=n)
        over, q = (y > mu).astype(float), 0.5 + slope * d
        gain = (over - 0.5) ** 2 - (over - q) ** 2
        old += gain.mean() / (gain.std() / n ** 0.5) > 1.96
        e, x = (y - mu) / sd, d / sd
        b = (x * e).sum() / (x * x).sum()
        new += b * np.sqrt((x * x).sum()) / np.std(e - b * x) > 1.96
    return round(old / sims, 2), round(new / sims, 2)


if __name__ == "__main__":
    for name, n in (("NFL", 7860), ("NBA", 18409), ("NHL", 51697)):
        print(name, n, {c: power(n, c) for c in (0.6, 0.8, 1.0, 1.3, 2.0, 3.0)})
