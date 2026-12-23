"""W172.1 post-look checks (not part of the bar): taker-side convention, and how fragile the passing cells are."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent


def side_convention():
    """A taker buying YES pays the ask, a taker buying NO hits the bid: within one market and window the YES price of
    taker-YES prints should sit above that of taker-NO prints."""
    gaps = []
    for line in (HERE / "cache" / "trades.jsonl").open():
        for _, trades in json.loads(line)["blocks"]:
            y = [float(t[2]) for t in trades if t[4] == "yes"]
            n = [float(t[2]) for t in trades if t[4] == "no"]
            if len(y) >= 5 and len(n) >= 5:
                gaps.append(np.median(y) - np.median(n))
    g = np.array(gaps)
    print(f"side convention: {len(g)} windows, median YES-price gap {100 * np.median(g):+.2f}c, "
          f"share above zero {np.mean(g > 0):.2f}, below {np.mean(g < 0):.2f}")


def fragility(g, days, name, mask):
    print(f"\n{name}")
    for split in ("fit", "judge"):
        x = g[mask & (g["split"] == split)]
        a = x.groupby("cluster")[["w_maker_net", "w_contracts"]].sum()
        n = days[split]["days"]
        total = a["w_maker_net"].sum()
        order = a["w_maker_net"].sort_values()
        rate = a["w_maker_net"] / a["w_contracts"]
        print(f"  {split}: games {len(a)}, game-dates in frame {n}, games where makers lost {int((a['w_maker_net'] < 0).sum())}, "
              f"$/night {total / n:,.0f}, without the best 3 games {order.iloc[:-3].sum() / n:,.0f}, "
              f"c/contract {100 * total / a['w_contracts'].sum():+.2f}, equal-game mean {100 * rate.mean():+.2f}c, "
              f"worst game {order.iloc[0] / n:,.0f} $/night-equivalent")
        for col, names in (("time", ["over 6h", "0-6h", "in game"]), ("side", ["taker NO", "taker YES"])):
            b = x.groupby(col)[["w_maker_net", "w_contracts"]].sum()
            print("    by", col, ", ".join(f"{names[i]} ${r.w_maker_net / n:,.0f} ({100 * r.w_maker_net / r.w_contracts:+.1f}c)"
                                           for i, r in b.iterrows()))


def main():
    side_convention()
    g = pd.read_parquet(HERE / "games.parquet")
    days = json.loads((HERE / "accounting.json").read_text())["frame"]["KXNHLTOTAL"]
    nhl = g["series"] == "KXNHLTOTAL"
    fragility(g, days, "NHL total, taker price 0-10c", nhl & (g["price"] == 0))
    fragility(g, days, "NHL total, print under $10", nhl & (g["size"] == 0))
    fragility(g, days, "NHL total, under $10 AND 0-10c (overlap)", nhl & (g["size"] == 0) & (g["price"] == 0))
    fragility(g, days, "NHL total, under $10 above 10c", nhl & (g["size"] == 0) & (g["price"] > 0))
    order_check()


def order_check():
    """A print is a fill. Prints with the same market, microsecond and taker side are taken as one order: how much of
    the NHL-total under-$10 print volume belongs to orders that were also under $10?"""
    import collections
    out = collections.Counter()
    sizes = []
    for line in (HERE / "cache" / "trades.jsonl").open():
        r = json.loads(line)
        if r["series"] != "KXNHLTOTAL" or r["split"] != "judge":
            continue
        orders, seen = collections.defaultdict(list), set()
        for _, trades in r["blocks"]:
            for tid, when, yes, count, side, is_block in trades:
                if tid not in seen and not is_block:
                    seen.add(tid)
                    p = float(yes) if side == "yes" else 1 - float(yes)
                    orders[(when, side)].append((p * float(count), float(count)))
        for fills in orders.values():
            total = sum(d for d, _ in fills)
            for d, c in fills:
                if d < 10:
                    out["all"] += c
                    out["order_under_10"] += c if total < 10 else 0
            if total < 10:
                sizes.append(total)
    print(f"\nNHL total judge: {out['order_under_10'] / out['all']:.0%} of under-$10 print contracts came from orders under $10; "
          f"median such order ${np.median(sizes):.2f}, {len(sizes)} orders sampled")


if __name__ == "__main__":
    main()
