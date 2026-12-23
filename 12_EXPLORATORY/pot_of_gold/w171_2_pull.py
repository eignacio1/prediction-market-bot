"""W171.2 (EXPLORATORY): lock the set, pull 1-minute leg quotes at each combo's trade time, pull every leg's result. Public GETs only.

  python3 12_EXPLORATORY/pot_of_gold/w171_2_pull.py lock                 # writes w171_2_lock.json
  python3 12_EXPLORATORY/pot_of_gold/w171_2_pull.py pull --work DIR      # resumable; writes w171_2_quotes.jsonl.gz, w171_2_legs.jsonl.gz

RULES FIXED AT THE LOCK, before any leg quote or leg result was read:
  set      8+ legs: all own-game combos + 600 of the '2+ games, some legs share a game' combos (seed 171). One-game combos are out.
  quote    mid of the last candle ending at or before the trade, window [trade-600 s, trade]; NO leg = 1 - mid; a combo with a leg
           missing or wider than 10c is dropped and counted. 'strict' (primary) needs a candle after the window's first minute;
           'carried' (sensitivity) also takes the standing quote from before the window (include_latest_before_start).
  seller   asks P + margin, filled iff ask <= traded price, sells at his ask; net = ask - y - fee_rate('KXMVE', ask, 'maker')
           (series multiplier 2 on 0.0175, kalshi_fees.json, pdf_2026-07-07).
  verdict  decided on margin 1c, 1 contract per combo, night-clustered 90% lower bound, per group; 0.25c and 0.5c are reported.
"""
import argparse
import gzip
import json
import random
import time
import urllib.parse
import urllib.request
from pathlib import Path

import combo_public_settle as cps

HERE = Path(__file__).resolve().parent
LOCK, QUOTES, LEGS = HERE / "w171_2_lock.json", HERE / "w171_2_quotes.jsonl.gz", HERE / "w171_2_legs.jsonl.gz"
SEED, N_SHARED, WIN = 171, 600, 600


def sample() -> list:
    with gzip.open(cps.SAMPLE, "rt") as fh:
        return [json.loads(line) for line in fh][1:]


def group(r: dict):
    if r["n_legs"] < 8:
        return None
    if len({t.split("-")[1] for t, _ in r["legs"]}) == r["n_legs"]:
        return "own"
    return "shared" if r["games"] > 1 else None


def lock() -> None:
    rows = sample()
    own = sorted(r["ticker"] for r in rows if group(r) == "own")
    shared = sorted(r["ticker"] for r in rows if group(r) == "shared")
    pick = sorted(random.Random(SEED).sample(shared, N_SHARED))
    cps.safe_out(LOCK).write_text(json.dumps({"seed": SEED, "own_n": len(own), "shared_pop": len(shared), "own": own, "shared": pick}, indent=0) + "\n")
    print(len(own), len(shared), len(pick))


def candles(tickers: list, t: int) -> list:
    q = urllib.parse.urlencode({"market_tickers": ",".join(tickers), "start_ts": t - WIN, "end_ts": t, "period_interval": 1,
                                "include_latest_before_start": "true"})
    for i in range(7):
        try:
            time.sleep(0.33)
            req = urllib.request.Request(f"{cps.KALSHI}/markets/candlesticks?{q}", headers={"User-Agent": "research-client"})
            with urllib.request.urlopen(req, timeout=60) as r:
                return json.load(r)["markets"]
        except Exception:  # noqa: BLE001 -- 429 or a dropped read: back off, then give up loudly
            if i == 6:
                raise
            time.sleep(2 ** i)


def last_quote(cs: list, t: int):
    """[bid, ask, seconds before trade of the newest candle] or None."""
    ok = [c for c in cs if c["end_period_ts"] <= t and c.get("yes_bid", {}).get("close_dollars") and c.get("yes_ask", {}).get("close_dollars")]
    if not ok:
        return None
    c = max(ok, key=lambda x: x["end_period_ts"])
    return [float(c["yes_bid"]["close_dollars"]), float(c["yes_ask"]["close_dollars"]), t - c["end_period_ts"]]


def pack(src: Path, dst: Path) -> None:
    with gzip.GzipFile(dst, "wb", mtime=0) as fh:
        fh.write(src.read_bytes())


def pull(work: Path) -> None:
    work.mkdir(parents=True, exist_ok=True)
    lk = json.loads(LOCK.read_text())
    want = set(lk["own"]) | set(lk["shared"])
    rows = sample()
    todo = [r for r in rows if r["ticker"] in want]
    store = work / "quotes.jsonl"
    have = cps.done_keys(store, "ticker")
    started, calls = time.time(), 0
    with store.open("a") as fh:
        for i, r in enumerate(todo):
            if r["ticker"] in have:
                continue
            if time.time() - started > 40 * 60:
                raise SystemExit("40 minute cap hit")
            t = int(cps.ts(r["ts"]).timestamp())
            legs = [a for a, _ in r["legs"]]
            got = {}
            for j in range(0, len(legs), 100):
                got.update({m["market_ticker"]: last_quote(m["candlesticks"], t) for m in candles(legs[j:j + 100], t)})
                calls += 1
            fh.write(json.dumps({"ticker": r["ticker"], "q": {a: got.get(a) for a in legs}}, separators=(",", ":")) + "\n")
            if i % 200 == 0:
                fh.flush()
                print(f"quotes {i}/{len(todo)} calls {calls} {time.time() - started:.0f}s", flush=True)
    pack(store, QUOTES)
    print(f"quotes done, calls {calls}, {time.time() - started:.0f}s", flush=True)
    cps.SLEEP_S = 0.3
    every = sorted({a for r in rows for a, _ in r["legs"]})
    cps.fetch_markets(every, work / "leg_results.jsonl", lambda m: {"ticker": m["ticker"], "result": m.get("result")})
    pack(work / "leg_results.jsonl", LEGS)
    print(f"legs done {len(every)}, total {time.time() - started:.0f}s", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("lock", "pull"))
    ap.add_argument("--work", type=Path)
    a = ap.parse_args()
    lock() if a.cmd == "lock" else pull(a.work)
