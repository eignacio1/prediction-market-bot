"""W185.1: the judged number of nights, from 2025-26 (seen data), one order a player-stat at the server's real minute (the last :39 run at >= 4h
before tip), error clustered by NIGHT. Usage, from the repo root:  python3.11 12_EXPLORATORY/resting_forward_185/power.py <NBA_PROPS_W182_1/raw>"""
import gzip
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[2]
JUDGED = ("points", "threes")


def place_time(tip: int) -> int:
    """The last :39 at or before tip - 4h (epoch seconds)."""
    t = tip - 4 * 3600
    return t - (t - 39 * 60) % 3600


def orders(raw: Path):
    pop = json.loads(gzip.decompress((ROOT / "12_EXPLORATORY/nba_props_tree_182/quotes.json.gz").read_bytes()))
    ix = {k: i for i, k in enumerate(pop["columns"])}
    keep = {(str(r[ix["game"]]), r[ix["ticker"]]) for r in pop["rows"] if r[ix["settle"]] is not None}
    for f in sorted(raw.glob("g[0-9]*.json.gz")):
        g = json.loads(gzip.decompress(f.read_bytes()))
        tip = g.get("tip")
        for m in g["markets"] if tip else ():
            t = place_time(tip)
            before = [c for c in m["candles"] if c[0] <= t]
            if (str(g["game"]), m["ticker"]) not in keep or not before:
                continue
            bid, ask = before[-1][1], before[-1][2]
            if bid is None or ask is None or not 0 < bid < ask < 1 or round(ask - bid, 4) < .02:
                continue
            price = round(1 - ask + .01, 4)
            filled = any(c[4] is not None and c[4] > 1 - price + 1e-9 for c in m["candles"] if t < c[0] <= tip - 1800)
            yield {"date": g["date"][:10], "stat": m["stat"], "ticker": m["ticker"], "price": price, "filled": filled, "worth": (1 - float(m["settle"]) - price) if filled else 0.0}


def summary(x: list) -> tuple:
    """(orders, nights, mean per order, standard error clustered by night)."""
    g = defaultdict(lambda: [0.0, 0])
    for r in x:
        g[r["date"]][0] += r["worth"]
        g[r["date"]][1] += 1
    n, k = len(x), len(g)
    mean = sum(r["worth"] for r in x) / n
    se = math.sqrt(k / (k - 1) * sum((a - mean * c) ** 2 for a, c in g.values())) / n
    return n, k, mean, se


def nights_needed(se: float, nights: int, effect: float, alpha: float = .10, power: float = .80) -> int:
    z = NormalDist().inv_cdf
    return math.ceil(((z(1 - alpha) + z(power)) * se * math.sqrt(nights) / effect) ** 2)


def main(raw: Path) -> None:
    all_orders = list(orders(raw))
    for name, x in (("points", [o for o in all_orders if o["stat"] == "points"]), ("threes", [o for o in all_orders if o["stat"] == "threes"]),
                    ("judged", [o for o in all_orders if o["stat"] in JUDGED])):
        n, k, mean, se = summary(x)
        print(f"{name}: orders {n} nights {k} per night {n / k:.1f} fill {sum(o['filled'] for o in x) / n:.2f} mean {100 * mean:+.2f}c se {100 * se:.2f}c")
        print("   nights needed at the same size", nights_needed(se, k, mean), "| at half", nights_needed(se, k, mean / 2),
              "| detectable at 90 nights", round(100 * (NormalDist().inv_cdf(.9) + NormalDist().inv_cdf(.8)) * se * math.sqrt(k / 90), 2), "c")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
