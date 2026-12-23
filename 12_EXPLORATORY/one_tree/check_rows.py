"""W174.1: ten pooled rows per sport against their source file, read again with the csv module (not pandas, not run.load)."""
import csv
import gzip
import random
from pathlib import Path

EXP = Path(__file__).resolve().parents[1]
T = {"24h": "T1", "6h": "T2", "last": "T3"}
H = {"24h": "24", "6h": "6", "last": "0"}
SRC = {"NBA": ("tree_refit_nba/rows_w173_1.csv.gz", "ticker", "band", T, "bid", "ask"),
       "MLB": ("tree_refit_mlb/quotes.csv.gz", "ticker", "hrs", H, "bid", "ask"),
       "NFL": ("tree_refit_nfl/nfl_rows.csv.gz", "market_ticker", "band", T, "yes_bid", "yes_ask")}


def read(p):
    with gzip.open(p, "rt") as fh:
        return list(csv.DictReader(fh))


def main():
    pooled, rng = read(Path(__file__).parent / "pooled.csv.gz"), random.Random(1741)
    for sport, (path, tk, col, key, bid, ask) in SRC.items():
        src = {(r[tk], r[col]): r for r in read(EXP / path)}
        good = 0
        for r in rng.sample([r for r in pooled if r["sport"] == sport], 10):
            s = src[(r["ticker"], key[r["time"]])]
            same = all(abs(float(r[a]) - float(s[b])) < 1e-9 for a, b in (("bid", bid), ("ask", ask), ("y", "y")))
            good += same
            print(sport, r["ticker"], r["time"], r["bid"], r["ask"], r["y"], "match" if same else f"DIFFERS {s[bid]} {s[ask]} {s['y']}")
        print(f"{sport}: {good}/10")


if __name__ == "__main__":
    main()
