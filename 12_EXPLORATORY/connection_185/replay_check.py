"""The window's own replay of 184.3, written apart from ``resting_184/resting.py``. A NO bid one cent inside the spread at tip-240, pulled at tip-30,
filled only when a trade prints through it. Worth is per order sent. Prints the tables in PILOTS.md. Reads only.
Usage, from the repo root:  python 12_EXPLORATORY/connection_185/replay_check.py <NBA_PROPS_W182_1/raw>"""
import gzip
import json
import math
import sys
from collections import defaultdict
from pathlib import Path


def orders(raw: Path):
    pop = json.loads(gzip.decompress(Path("12_EXPLORATORY/nba_props_tree_182/quotes.json.gz").read_bytes()))
    ix = {k: i for i, k in enumerate(pop["columns"])}
    keep = {(str(r[ix["game"]]), r[ix["ticker"]]): (r[ix["season_type"]], r[ix["v2"]]) for r in pop["rows"] if r[ix["settle"]] is not None}
    for f in sorted(raw.glob("g[0-9]*.json.gz")):
        g = json.loads(gzip.decompress(f.read_bytes()))
        tip = g.get("tip")
        for m in g["markets"] if tip else ():
            k = keep.get((str(g["game"]), m["ticker"]))
            before = [c for c in m["candles"] if c[0] <= tip - 14400]
            if not k or not before:
                continue
            bid, ask = before[-1][1], before[-1][2]
            if bid is None or ask is None or not 0 < bid < ask < 1 or round(ask - bid, 4) < .02:
                continue
            price = round(1 - ask + .01, 4)
            filled = any(c[4] is not None and c[4] > 1 - price + 1e-9 for c in m["candles"] if tip - 14400 < c[0] <= tip - 1800)
            yield dict(game=g["game"], date=g["date"][:10], stat=m["stat"], kind=k[0], v2=k[1], mid=(bid + ask) / 2, spread=round(ask - bid, 3), filled=filled,
                       worth=(1 - float(m["settle"]) - price) if filled else 0.0)


def line(x, by="game"):
    if len(x) < 60:
        return f"n {len(x)}"
    g = defaultdict(lambda: [0.0, 0])
    for r in x:
        g[r[by]][0] += r["worth"]
        g[r[by]][1] += 1
    m = sum(r["worth"] for r in x) / len(x)
    se = math.sqrt(sum((a - m * n) ** 2 for a, n in g.values())) / len(x)
    return f"n {len(x):5d} {by}s {len(g):4d} fill {sum(r['filled'] for r in x) / len(x):.2f} worth {100 * m:+.2f}c se {100 * se:.2f}"


def main(raw):
    r = list(orders(Path(raw)))
    for s in ("points", "threes", "assists", "rebounds"):
        x = [o for o in r if o["stat"] == s]
        print(s, line(x), "| regular", line([o for o in x if o["kind"] == "regular-season"]))
        for name, t in (("ours under the middle", lambda o: o["v2"] < o["mid"]), ("ours over it", lambda o: o["v2"] >= o["mid"])):
            print("   ", name, line([o for o in x if o["v2"] is not None and t(o)]))
    x = [o for o in r if o["stat"] in ("points", "threes")]
    print("by night", line(x, "date"))
    night = defaultdict(float)
    for o in x:
        night[o["date"]] += o["worth"]
    v = sorted(night.values())
    print("nights", len(v), "average", round(sum(v) / len(v), 2), "worst", [round(a, 1) for a in v[:5]], "losing", round(sum(a < 0 for a in v) / len(v), 2))


if __name__ == "__main__":
    main(sys.argv[1])
