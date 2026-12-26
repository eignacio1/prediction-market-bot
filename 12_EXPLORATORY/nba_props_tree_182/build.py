"""W182.1: join the pull (quotes, settlement) with price.py's v2 prices into one compressed table, and read it back.
Usage: build.py --raw <pull dir> --prices <prices.json>   -> quotes.json.gz beside this file"""
from __future__ import annotations

import argparse
import collections
import gzip
import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

OUT = HERE / "quotes.json.gz"
TIMES = (240, 60, 30)
COLS = (["game", "date", "season_type", "player", "name", "team", "stat", "strike", "mean_before", "games_before", "ticker",
         "settle"] + [f"{k}{t}" for t in TIMES for k in ("bid", "ask", "vol")]
        + ["low_next_hour", "high_next_hour", "v2", "role_min", "stars_out"])


def quote_at(candles, t):
    """(bid, ask, volume so far) from the last candle ending at or before t; no two-sided book -> (None, None, volume)."""
    upto = [c for c in candles if c[0] <= t]
    vol = round(sum(c[5] for c in upto), 2)
    if not upto:
        return None, None, vol
    bid, ask = upto[-1][1], upto[-1][2]
    return (bid, ask, vol) if bid is not None and ask is not None and 0 < bid < ask < 1 else (None, None, vol)


def read() -> pd.DataFrame:
    d = json.loads(gzip.open(OUT, "rt").read())
    return pd.DataFrame(d["rows"], columns=d["columns"])


def main(raw: Path, prices: Path) -> None:
    px = {r["ticker"]: r for r in json.loads(prices.read_text())["prices"]}
    rows, counts, skipped = [], collections.Counter(), collections.Counter()
    for f in sorted(raw.glob("g*.json.gz")):
        g = json.load(gzip.open(f, "rt"))
        counts["games_pulled"] += 1
        skipped.update(g["skipped"])
        if not g["listed"]:
            continue
        counts["games_with_markets"] += 1
        counts["player_stats_listed"] += g["listed"]
        for m in g["markets"]:
            p = px.get(m["ticker"])
            if p is None:
                counts["no_v2_price"] += 1
                continue
            t240 = g["tip"] - 14400
            hour = [c for c in m["candles"] if t240 < c[0] <= t240 + 3600]
            q = [v for t in TIMES for v in quote_at(m["candles"], g["tip"] - 60 * t)]
            rows.append([g["game"], g["date"], g["season_type"], m["player"], m["name"], m["team"], m["stat"], m["strike"],
                         m["mean_before"], m["games_before"], m["ticker"],
                         None if m["settle"] is None else float(m["settle"]), *q,
                         min((c[3] for c in hour if c[3] is not None), default=None),
                         max((c[4] for c in hour if c[4] is not None), default=None),
                         p["v2"], p["role_min"], p["stars_out"]])
    meta = {**counts, "skipped_in_pull": skipped, "rows": len(rows)}
    safe_out(OUT).write_bytes(gzip.compress(json.dumps({"meta": meta, "columns": COLS, "rows": rows}).encode(), 9, mtime=0))
    print(json.dumps(meta, indent=1), f"\n{OUT.stat().st_size / 1e6:.2f} MB")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", type=Path, required=True)
    ap.add_argument("--prices", type=Path, required=True)
    a = ap.parse_args()
    main(a.raw, a.prices)
