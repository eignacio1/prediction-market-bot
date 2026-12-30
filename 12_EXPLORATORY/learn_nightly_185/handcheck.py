"""Three orders of one night, from the raw minute candles to the lesson to the answer.
    python3.11 12_EXPLORATORY/learn_nightly_185/handcheck.py <raw dir>"""
from __future__ import annotations

import gzip
import json
import sys
from pathlib import Path

import replay as P
import resting as R

NIGHT, KEY = "2026-01-10", P.key_of("points", "over")


def main(raw: Path) -> None:
    out, d, priors, nights = P.replay(raw)
    t = d[(d.date == NIGHT) & (d.stat == "points") & (d.side == "over")].sort_values("ticker")
    per_game = t.groupby("game").w_worst.mean()
    print(f"night {NIGHT}: {len(t)} orders, {len(per_game)} games, mean of game means {per_game.mean():.4f}; lesson value {nights[NIGHT][KEY][0]:.4f}")
    print(f"filled {int(t.worst.sum())}, of them won {int((t.worst & (t.net > 0)).sum())}; unfilled {int((~t.worst).sum())}, of them would have won {int((~t.worst & (t.net > 0)).sum())}")
    picks = [t[t.worst].iloc[0], t[t.worst].iloc[-1], t[~t.worst].iloc[0]]
    for r in picks:
        g = json.loads(gzip.decompress((raw / f"g{r.game}.json.gz").read_bytes()))
        m = next(x for x in g["markets"] if x["ticker"] == r.ticker)
        place = g["tip"] - r.start * 60
        print(f"\n{r.ticker}: settle {m['settle']}, tip {g['tip']}, placed {r.start} min before at {r.price}, waits {r.wait} min")
        print("  filled" if r.worst else "  not filled", "net", round(float(r.net), 4), "counted", round(float(r.w_worst), 4))
        ts = [c[0] for c in m["candles"]]
        print("  quote at placement (bid, ask):", R.quote(m["candles"], ts, place))
        worst, _ = R.first_fill(m["candles"], ts, place, place + r.wait * 60, r.side, r.price)
        if worst:
            c = m["candles"][ts.index(worst)]
            print(f"  first trade through: ts {worst}, candle low {c[3]} high {c[4]}")
    print("\nworth of points over after each night (the answer changes the next morning):")
    for day, worth, on in P.F.walk(priors, nights)[KEY]["history"]:
        if "2026-01-06" <= day <= "2026-01-13":
            print(" ", day, round(worth, 5), "on" if on else "OFF")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
