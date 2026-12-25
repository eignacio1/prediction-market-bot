"""W181.6 step 5: each leg's own one-minute quote at the minute its parlay traded (W171.2's ``candles`` and ``last_quote``). Public GETs, resumable.

The set: same-game parlays of two to four legs, hockey out, every leg parsed, no period leg. PROT parlays are included and marked at analysis.
    PYTHONPATH=src python3 12_EXPLORATORY/parlay_181/pull.py --work <dir>
"""
import argparse
import gzip
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "pot_of_gold")]
import bought as B  # noqa: E402
import w171_2_pull as W  # noqa: E402

QUOTES = HERE / "leg_quotes.jsonl.gz"


def the_set():
    for r in B.read():
        if B.same_game(r) and r["sport"].lower() != "nhl":
            legs = [B.P.parse(t, s)[0] for t, s in r["legs"]]
            if all(l.kind and not l.period for l in legs):
                yield r


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", type=Path, required=True)
    a = ap.parse_args()
    a.work.mkdir(parents=True, exist_ok=True)
    store = a.work / "quotes.jsonl"
    have = {json.loads(x)["ticker"] for x in store.read_text().splitlines()} if store.exists() else set()
    rows, started = list(the_set()), time.time()
    print("set", len(rows), flush=True)
    with store.open("a") as fh:
        for i, r in enumerate(rows):
            if r["ticker"] in have:
                continue
            if time.time() - started > 55 * 60:
                raise SystemExit("55 minute cap hit")
            t = int(W.cps.ts(r["ts"]).timestamp())
            got = {m["market_ticker"]: W.last_quote(m["candlesticks"], t) for m in W.candles([x for x, _ in r["legs"]], t)}
            fh.write(json.dumps({"ticker": r["ticker"], "q": {x: got.get(x) for x, _ in r["legs"]}}, separators=(",", ":")) + "\n")
            fh.flush()
            if i % 200 == 0:
                print(f"{i}/{len(rows)} {time.time() - started:.0f}s", flush=True)
    W.pack(store, QUOTES)
    print(f"done {time.time() - started:.0f}s", flush=True)


if __name__ == "__main__":
    main()
