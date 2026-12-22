"""SW-12, 2026-12-22, EXPLORATORY: is the 8+ leg markup of W169.1 collectible, and where does it live? Reads only the committed sample.
  python3 12_EXPLORATORY/pot_of_gold/volume_read_sw12.py
price - y > 0 = the seller of YES kept money, before fee. Night-clustered 90% bootstrap (seed 12). Cuts were chosen after the fact."""
import collections
import gzip
import json
from pathlib import Path

import numpy as np

SAMPLE = Path(__file__).resolve().parent / "w169_1_public_combos.jsonl.gz"


def ratio(rows, num, den, rng):
    by = collections.defaultdict(lambda: [0.0, 0.0])
    for r in rows:
        by[r["night"]][0] += num(r)
        by[r["night"]][1] += den(r)
    a = np.array(list(by.values()))
    s = a[rng.integers(0, len(a), (4000, len(a)))].sum(1)
    return a[:, 0].sum() / a[:, 1].sum(), *np.percentile(s[:, 0] / s[:, 1], [5, 95]), len(a)


def own_games(r):
    return len({leg[0].split("-")[1] for leg in r["legs"]}) == r["n_legs"]


def main():
    with gzip.open(SAMPLE, "rt") as fh:
        rows = [json.loads(line) for line in fh][1:]
    rng = np.random.default_rng(12)
    long_ = [r for r in rows if r["n_legs"] >= 8]
    cuts = {"2-4 legs": [r for r in rows if r["n_legs"] <= 4], "5-7 legs": [r for r in rows if 5 <= r["n_legs"] <= 7], "8+ legs": long_,
            "8+, every leg its own game": [r for r in long_ if own_games(r)],
            "8+, 2+ games, some legs share a game": [r for r in long_ if r["games"] > 1 and not own_games(r)],
            "8+, one game": [r for r in long_ if r["games"] == 1]}
    for name, rs in cuts.items():
        u = ratio(rs, lambda r: r["price"] - r["y"], lambda r: 1, rng)
        c = ratio(rs, lambda r: r["contracts"] * (r["price"] - r["y"]), lambda r: r["contracts"], rng)
        print(f"{name:38} n={len(rs):5} yes={sum(r['y'] for r in rs):4} nights={u[3]} premium=${sum(r['contracts'] * r['price'] for r in rs):8.0f} "
              f"per combo {u[0]:+.4f} [{u[1]:+.4f}, {u[2]:+.4f}]  per contract {c[0]:+.4f} [{c[1]:+.4f}, {c[2]:+.4f}]")


if __name__ == "__main__":
    main()
