"""W171.2 (EXPLORATORY, added after the first scoring): the W169.1 sample dropped combos that settled 'scalar' (a fraction, not yes/no),
which a seller pays. Re-reads the same 220 public trade windows and writes those combos with their settlement value as y; the 8+
shared-game ones also get leg quotes at trade time (q) and leg results (r), same rules as the pull. Public GETs only.

  python3 -u 12_EXPLORATORY/pot_of_gold/w171_2_scalar.py --work DIR      # writes w171_2_scalar.jsonl.gz
"""
import argparse
import gzip
import json
from collections import Counter
from datetime import timedelta
from pathlib import Path

import combo_public_settle as cps
from w171_2_pull import candles, group, last_quote, sample

OUT = Path(__file__).resolve().parent / "w171_2_scalar.jsonl.gz"


def main(work: Path) -> None:
    work.mkdir(parents=True, exist_ok=True)
    cps.SLEEP_S = 0.3
    first: dict = {}
    for w in cps.windows():
        t = int(w.timestamp())
        for x in cps.get("/markets/trades", min_ts=t - cps.WINDOW_S, max_ts=t, limit=1000).get("trades", []):
            k = x["ticker"]
            if k.startswith("KXMVE") and (k not in first or cps.ts(x["created_time"]) < cps.ts(first[k][0])):
                first[k] = (x["created_time"], float(x["yes_price_dollars"]), x.get("taker_outcome_side") or x.get("taker_side"), float(x.get("count_fp") or 0))
    have = {r["ticker"] for r in sample()}
    print(f"tickers {len(first)}, already in the sample {len(have & set(first))} of {len(have)}", flush=True)
    combos = cps.fetch_markets(sorted(set(first) - have), work / "combos_rest.jsonl", lambda m: {
        "ticker": m["ticker"], "result": m.get("result"), "value": m.get("settlement_value_dollars"),
        "legs": [[g.get("market_ticker"), g.get("side")] for g in m.get("mve_selected_legs") or []]})
    scal = {k: c for k, c in combos.items() if c.get("result") == "scalar" and cps.sport_of(c.get("legs")) != "other"}
    occ = cps.fetch_markets(sorted({a for c in scal.values() for a, _ in c["legs"]}), work / "scalar_legs.jsonl",
                            lambda m: {"ticker": m["ticker"], "occ": m.get("occurrence_datetime") or m.get("expected_expiration_time")})
    drop, out = Counter(), []
    for k, c in sorted(scal.items()):
        at, px, side, n = first[k]
        starts = [occ.get(a, {}).get("occ") for a, _ in c["legs"]]
        if any(s is None for s in starts) or c.get("value") is None:
            drop["no_leg_time_or_value"] += 1
            continue
        end = min(cps.ts(s) for s in starts)
        if (end - cps.ts(at)).total_seconds() / 3600.0 < cps.LEAD_H:
            drop["in_game_or_too_close"] += 1
            continue
        out.append({"ticker": k, "ts": at, "price": px, "taker": side, "contracts": n, "legs": c["legs"], "n_legs": len(c["legs"]),
                    "sport": cps.sport_of(c["legs"]), "games": len({a.split("-")[1] for a, _ in c["legs"]}),
                    "night": (end - timedelta(hours=9)).strftime("%Y-%m-%d"), "y": float(c["value"])})
    want = [r for r in out if group(r) == "shared"]
    legs = cps.fetch_markets(sorted({a for r in want for a, _ in r["legs"]}), work / "scalar_leg_results.jsonl",
                             lambda m: {"ticker": m["ticker"], "result": m.get("result")})
    for r in want:
        t = int(cps.ts(r["ts"]).timestamp())
        got = {m["market_ticker"]: last_quote(m["candlesticks"], t) for m in candles([a for a, _ in r["legs"]], t)}
        r["q"] = {a: got.get(a) for a, _ in r["legs"]}
        r["r"] = {a: legs.get(a, {}).get("result") for a, _ in r["legs"]}
    print(f"8+ shared quoted {len(want)}", flush=True)
    with gzip.GzipFile(OUT, "wb", mtime=0) as fh:
        fh.write("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in out).encode())
    print(f"scalar combos kept {len(out)}, dropped {dict(drop)}", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", type=Path, required=True)
    main(ap.parse_args().work)
