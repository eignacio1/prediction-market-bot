"""W173.2 SPEC amendment 1: candles for the judge games not drawn (totals 7.5 and 8.5, one 1+ and one 2+ goal). Resumable.

usage: pull_extra.py <NHL_EVENTS dir>     (run after pull.py; its own cap and call counter)
"""
import gzip
import json
import sys

import pandas as pd

import pull as P
from rows import SPLIT

P.CALL_CAP = 1800


def main():
    cli = P.Client()
    cli.f = P.CACHE / "calls_extra.txt"
    cli.n = int(cli.f.read_text()) if cli.f.exists() else 0
    order, _ = P.seeded_order(cli, sys.argv[1])  # lists are cached: no calls
    out_dir = P.CACHE / "candles_extra"
    out_dir.mkdir(exist_ok=True)
    todo = [(g, mk) for g, mk in order
            if str(g.game_date_et)[:10] >= SPLIT and not (P.CACHE / "candles" / f"{g.game_id}.json.gz").exists()]
    print("judge games not drawn:", len(todo), flush=True)
    done, missing = 0, 0
    for i, (g, mk) in enumerate(todo):
        out = out_dir / f"{g.game_id}.json.gz"
        if out.exists():
            done += 1
            continue
        rungs = [m for m in P.pick(P.suffix(g), mk, g.home)
                 if m["ticker"].startswith("KXNHLGOAL") or (m["ticker"].startswith("KXNHLTOTAL") and m["floor_strike"] >= 7.5)]
        if cli.n + len(rungs) > P.CALL_CAP:
            missing = len(todo) - i
            break
        start = int(pd.Timestamp(g.start_time_utc).timestamp())
        rec = []
        for m in rungs:
            j = cli.get(f"/historical/markets/{m['ticker']}/candlesticks",
                        {"start_ts": start - 31 * 3600, "end_ts": start, "period_interval": 60})
            rec.append({"market": m, "candles": (j or {}).get("candlesticks", []), "missing": j is None})
        json.dump({"game_id": int(g.game_id), "start": start, "rungs": rec}, gzip.open(P.safe_out(out), "wt"))
        done += 1
        if done % 25 == 0:
            print(done, "games; calls", cli.n, flush=True)
    print("done:", done, "games; calls", cli.n, "; missing games", missing)


if __name__ == "__main__":
    main()
