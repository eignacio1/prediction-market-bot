"""W184.5, before any score: how small a difference between two prices 2 and 3 legs can see, from prices alone.
Whole seasons are simulated with our market links as the truth (every leg of a game drawn together, so tickets sharing legs move together);
the spread of the season's mean loss difference across those seasons is its standard error. No result is read."""
from __future__ import annotations

import json
import sys

import numpy as np
from scipy.stats import norm

import price as PR
from _fence import safe_out

DRAWS = 300


def main() -> int:
    legs, counts, _table, groups = PR.build()
    rng = np.random.default_rng(1845)
    column, hits = {}, {}
    for game, pool in sorted(legs.items()):
        n = len(pool)
        r = np.eye(n)
        for i in range(n):
            for j in range(i):
                r[i, j] = r[j, i] = PR.market_rho(pool[i]["signed"][1], pool[j]["signed"][1])
        val, vec = np.linalg.eigh(r)
        root = vec * np.sqrt(np.clip(val, 1e-6, None))
        root /= np.linalg.norm(root, axis=1, keepdims=True)
        z = rng.standard_normal((DRAWS, n)) @ root.T
        won = z < norm.ppf([l["mid"] for l in pool])
        for i, l in enumerate(pool):
            column[l["ticker"]] = len(column)
            hits[l["ticker"]] = won[:, i]
    out = {"draws": DRAWS, "legs": counts, "rows": []}
    for (name, size), g in groups.items():
        won = np.ones((DRAWS, len(g["tickets"])), bool)
        for c in range(size):
            side = np.array([t["legs"][c]["yes"] for t in g["tickets"]])
            won &= np.stack([hits[t["legs"][c]["ticker"]] for t in g["tickets"]], axis=1) == side
        for other in ("A", "C", "D"):
            up = np.log(g["B"] / g[other])
            down = np.log1p(-g["B"]) - np.log1p(-g[other])
            base = -down.mean()                                                 # loss(B) - loss(other) = -down - y (up - down)
            season = base - (won @ (up - down)) / len(up)
            out["rows"].append({"set": name, "legs": size, "against": other, "tickets": int(len(up)), "nights": int(len(set(g["night"]))),
                                "expected_if_B_true": float(season.mean()), "se": float(season.std(ddof=1)), "smallest_seen": float(2.8 * season.std(ddof=1)),
                                "mean_price_gap_cents": float(np.abs(g["B"] - g[other]).mean() * 100)})
    json.dump(out, open(safe_out(PR.T.HERE / "power.json"), "w"), indent=1)
    print(f"{'set':10} legs vs {'tickets':>8} {'nights':>6} {'|gap|c':>7} {'if B true':>10} {'smallest seen':>13}")
    for x in out["rows"]:
        print(f"{x['set']:10} {x['legs']:>4} {x['against']:>2} {x['tickets']:>8} {x['nights']:>6} {x['mean_price_gap_cents']:>7.2f} "
              f"{x['expected_if_B_true']:>10.5f} {x['smallest_seen']:>13.5f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
