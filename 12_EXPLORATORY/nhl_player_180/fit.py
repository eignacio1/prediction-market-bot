"""W180.5: choose h, g and the shrink sizes on 2022-23 to 2024-25 (every ``STEP``-th game). python3 fit.py CACHE"""
import sys

import numpy as np

from evaluate import frame, load

STEP, DRAWS = 4, 1000
STATS = {"goal1": ("p_g1", lambda d: d.goals >= 1), "assist1": ("p_a1", lambda d: d.assists >= 1),
         "point1": ("p_p1", lambda d: d.goals + d.assists >= 1), "point2": ("p_p2", lambda d: d.goals + d.assists >= 2)}


def loss(d):
    out = {}
    for k, (p, y) in STATS.items():
        q, t = np.clip(d[p].to_numpy(), 2e-4, 1 - 2e-4), y(d).to_numpy()
        out[k] = float(-np.where(t, np.log(q), np.log1p(-q)).mean())
    return out


def main(cache):
    games, box = load(cache)

    def run(name, v):
        x = loss(frame(cache, v, DRAWS, STEP, (2022, 2023, 2024), games, box))
        print(f"{name:28s} " + " ".join(f"{k}={1000 * x[k]:.2f}" for k in STATS) + f" sum={1000 * sum(x.values()):.2f}", flush=True)
        return sum(x.values())

    run("base", {})
    run("split alone", {"split": 1})
    run("position alone", {"pos": 1})
    full = {"split": 1, "pos": 1, "role": 1, "who": 1}
    h = min((2, 4, 8, 16), key=lambda h: run(f"role+pos+split h={h}", {"split": 1, "pos": 1, "role": 1, "h": h}))
    g = min((0.5, 1.0, 2.0), key=lambda g: run(f"full h={h} g={g}", {**full, "h": h, "g": g}))
    best = {**full, "h": h, "g": g}
    for k in ("m_shooting", "m_volume", "m_assist"):
        at_one = run(f"{k} x1", best)
        tried = {m: run(f"{k} x{m}", {**best, k + "_x": m}) for m in (0.5, 2.0, 4.0)}
        m = min(tried, key=tried.get)
        best[k + "_x"] = m if tried[m] < at_one else 1.0
    run("who alone (no role)", {"who": 1, "h": h, "g": g})
    print("CHOSEN", best)


if __name__ == "__main__":
    main(sys.argv[1])
