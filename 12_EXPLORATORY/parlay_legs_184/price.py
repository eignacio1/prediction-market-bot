"""W184.5: the four prices of every ticket, as arrays. No result is used here (``y`` is carried for score.py only)."""
from __future__ import annotations

import itertools

import numpy as np
from scipy.stats import norm

import tickets as T
from prediction_market_bot.board_draws import pairs as P

PRICES = {"A": "market legs multiplied", "B": "market legs with our links", "C": "our simulated game", "D": "market legs with the simulated game's links"}
GX, GW = np.polynomial.legendre.leggauss(24)


def market_rho(a: dict, b: dict) -> float:
    """The link between two signed legs as ``pairs.price`` sets it, an unaccepted pair counting as none."""
    sign = (1 if a["yes"] else -1) * (1 if b["yes"] else -1)
    x, y = a["leg"], b["leg"]
    if a["game"] != b["game"]:
        same_night = x.kind == y.kind == "total" and a["game"][:7] == b["game"][:7]
        return sign * P.NBA_TOTALS_SAME_NIGHT if same_night else 0.0
    r, status, _ = P.LINKS.get(P.pair_key(x, y), (0.0, "untested", 0.0))
    return sign * r if status == "accepted" else 0.0


def engine_rho(a: dict, b: dict, table: dict) -> float:
    if a["game"] != b["game"]:
        return 0.0
    yes = lambda t: {"leg": P.parse(t["ticker"], "yes")[0]}
    return (1 if a["yes"] else -1) * (1 if b["yes"] else -1) * T.engine_rho(yes(a), yes(b), table)


def joint(p: np.ndarray, r: np.ndarray) -> np.ndarray:
    """P(every leg) for n tickets of 2 or 3 legs. p: (n, k) leg chances; r: (n, 1) or (n, 3) links in the order (1,0), (2,0), (2,1)."""
    if p.shape[1] == 2:
        return T.both(p[:, 0], p[:, 1], r[:, 0])
    r = r.copy()
    matrices = np.tile(np.eye(3), (len(p), 1, 1))
    for n, (i, j) in enumerate(((1, 0), (2, 0), (2, 1))):
        matrices[:, i, j] = matrices[:, j, i] = r[:, n]
    for at in np.flatnonzero(np.linalg.eigvalsh(matrices)[:, 0] < 1e-6):      # links that clash: the nearest valid set, as pairs.matrix does
        m = P.matrix(3, r[at])
        r[at] = m[1, 0], m[2, 0], m[2, 1]
    r12, r13, r23 = r[:, 0], r[:, 1], r[:, 2]
    s2, s3 = np.sqrt(1 - r12 ** 2), np.sqrt(1 - r13 ** 2)
    partial = np.clip((r23 - r12 * r13) / (s2 * s3), -0.999, 0.999)
    a2, a3 = norm.ppf(p[:, 1]), norm.ppf(p[:, 2])
    out = np.zeros(len(p))
    for x, w in zip(GX, GW):                                                   # integrate over the first leg's own draw
        z = norm.ppf(p[:, 0] * (x + 1) / 2)
        out += w * T.both(norm.cdf((a2 - r12 * z) / s2), norm.cdf((a3 - r13 * z) / s3), partial)
    return out * p[:, 0] / 2


def arrays(all_tickets: list, table: dict) -> dict:
    """{(set, size): {night, unit, mid, p, early, y, rho_market, rho_engine, A, B, C, D, tickets}}."""
    groups, cache = {}, {}
    for t in all_tickets:
        groups.setdefault((t["set"], t["size"]), []).append(t)
    out = {}
    for key, ts in sorted(groups.items()):
        k = key[1]
        order = [(i, j) for i in range(1, k) for j in range(i)]
        rm, re_ = np.zeros((len(ts), len(order))), np.zeros((len(ts), len(order)))
        for n, t in enumerate(ts):
            for c, (i, j) in enumerate(order):
                a, b = t["legs"][i], t["legs"][j]
                at = (a["ticker"], a["yes"], b["ticker"], b["yes"])
                if at not in cache:
                    cache[at] = (market_rho(a, b), engine_rho(a, b, table))
                rm[n, c], re_[n, c] = cache[at]
        col = lambda name: np.array([[l[name] for l in t["legs"]] for t in ts], float)
        g = {"night": np.array([t["night"] for t in ts]), "unit": np.array([t["unit"] for t in ts]), "mid": col("mid"), "p": col("p"),
             "y": col("y").prod(axis=1), "rho_market": rm, "rho_engine": re_, "tickets": ts}
        g["A"] = g["mid"].prod(axis=1)
        g["B"] = joint(g["mid"], rm)
        g["C"] = joint(g["p"], re_)
        g["D"] = joint(g["mid"], re_)
        for name in PRICES:
            g[name] = np.clip(g[name], 1e-4, 1 - 1e-4)
        out[key] = g
    return out


def loss(q: np.ndarray, y: np.ndarray) -> np.ndarray:
    return -(y * np.log(q) + (1 - y) * np.log1p(-q))


def build():
    legs, counts = T.legs()
    table = T.engine_links()
    return legs, counts, table, arrays(T.tickets(legs), table)


if __name__ == "__main__":                                                     # check the quadrature against pairs.joint_all
    rng = np.random.default_rng(1)
    p = rng.uniform(0.2, 0.8, (50, 3))
    r = np.tile([0.22, -0.11, 0.26], (50, 1))
    exact = joint(p, r)
    sim = np.array([P.joint_all(list(x), P.matrix(3, r[0])) for x in p])
    print("largest gap to pairs.joint_all (cents):", round(float(np.abs(exact - sim).max() * 100), 3))
