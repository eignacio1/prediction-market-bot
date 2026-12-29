"""W184.5 step 2: the same tickets priced four ways, scored by night. Writes score.json."""
from __future__ import annotations

import collections
import json
import sys

import numpy as np

import price as PR
import tickets as T
from _fence import safe_out
from prediction_market_bot.board_draws import pairs as P
from prediction_market_bot.quant.inference import cluster_bootstrap


def by_night(values: np.ndarray, night: np.ndarray) -> list:
    """[mean, lo, hi] with whole nights resampled."""
    g = collections.defaultdict(list)
    for v, n in zip(values.tolist(), night):
        g[n].append(v)
    return [round(float(x), 5) for x in cluster_bootstrap(g)]


def table(groups: dict) -> list:
    rows = []
    for (name, size), g in groups.items():
        y, night = g["y"], g["night"]
        r = {"set": name, "legs": size, "tickets": len(y), "nights": len(set(night)), "hit": round(float(y.mean()), 4)}
        for k in PR.PRICES:
            r[k] = {"price": round(float(g[k].mean()), 4), "log_loss": round(float(PR.loss(g[k], y).mean()), 5),
                    "brier": round(float(((g[k] - y) ** 2).mean()), 5), "hit_minus_price": by_night(y - g[k], night)}
        for a, b in (("B", "A"), ("B", "C"), ("B", "D"), ("D", "A")):
            r[f"{a}-{b}"] = by_night(PR.loss(g[a], y) - PR.loss(g[b], y), night)
        rows.append(r)
    return rows


def pair_rows(legs: dict) -> dict:
    """{pair type: rows} over EVERY pair of one game's legs, both on the YES side (random sides would cancel a link)."""
    by = collections.defaultdict(list)
    for game, pool in sorted(legs.items()):
        for i, x in enumerate(pool):
            for z in pool[:i]:
                if T.clash(x, z):
                    continue
                key = P.pair_key(x["leg"], z["leg"])
                if key:
                    by["|".join(key)].append((x["date"], x["y"] * z["y"], x["mid"], z["mid"], x["p"], z["p"]))
    return by


def pairs_table(legs: dict, engine: dict) -> dict:
    out = {}
    probe = {}
    for pool in legs.values():
        for x in pool:
            probe.setdefault(x["leg"].kind, x)
    for key, v in sorted(pair_rows(legs).items()):
        if len(v) < 200:
            continue
        night = np.array([r[0] for r in v])
        y, a, b, ea, eb = (np.array([r[i] for r in v], float) for i in range(1, 6))
        r, status, _ = P.LINKS.get(tuple(key.split("|")), (0.0, "untested", 0.0))
        used = r if status == "accepted" else 0.0
        price = {"A": a * b, "B": T.both(a, b, used)}
        out[key] = {"n": len(v), "nights": len(set(night)), "status": status, "table_link": used,
                    "both_minus": {k: by_night(y - q, night) for k, q in price.items()}}
    return out


def main() -> int:
    _legs, counts, engine, groups = PR.build()
    out = {"legs": counts, "engine_links": engine, "tickets": table(groups), "pairs": {}}
    out["pairs"] = pairs_table(_legs, engine)
    json.dump(out, open(safe_out(PR.T.HERE / "score.json"), "w"), indent=1)
    print(f"{'set':10}{'legs':>5}{'n':>8}{'hit':>7}  " + "".join(f"{k + ' price/loss':>18}" for k in PR.PRICES))
    for r in out["tickets"]:
        print(f"{r['set']:10}{r['legs']:>5}{r['tickets']:>8}{r['hit']:>7.3f}  " + "".join(f"{r[k]['price']:>9.3f}{r[k]['log_loss']:>9.5f}" for k in PR.PRICES))
        print("      " + "  ".join(f"{d} {r[d]}" for d in ("B-A", "B-C", "B-D")), "hit-B", r["B"]["hit_minus_price"])
    for key, v in out["pairs"].items():
        print(f"{key:40}{v['n']:>7} {v['status']:9}" + " ".join(f"{k} {v['both_minus'][k][0] * 100:+.2f}" for k in "AB"), [round(x * 100, 2) for x in v["both_minus"]["B"][1:]])
    return 0


if __name__ == "__main__":
    sys.exit(main())
