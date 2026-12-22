"""W169.1 add-on: every SAMPLED settled Kalshi combo (KXMVE*) with a public pre-game trade since 2026-11-06, price vs result, by leg count.

Public GETs only (no key, no order). A census is not possible (the combo tape runs at hundreds of trades a second), so the sample is fixed here:
for each UTC day START..END, the trades of the 5 minutes before each hour in HOURS (at most one page of 1,000, newest first). One row per combo
ticker = its earliest sampled trade. PRE-GAME = the trade is at least LEAD_H hours before EVERY leg's occurrence_datetime (Kalshi's expected game END,
about start + 3 h), so no leg's game has started. The price is a trade price, not a quote. Cluster = the US night of the combo's first leg.

  python3 12_EXPLORATORY/pot_of_gold/combo_public_settle.py pull  --work DIR      # resumable; writes SAMPLE
  python3 12_EXPLORATORY/pot_of_gold/combo_public_settle.py score                 # reads SAMPLE, writes RESULT_JSON, prints the tables
"""
from __future__ import annotations

import argparse
import gzip
import json
import re
import math
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
START, END = "2026-11-07", "2026-12-20"
HOURS = (15, 17, 19, 21, 22)
WINDOW_S, LEAD_H, BATCH, SLEEP_S = 300, 4.0, 100, 0.15
SAMPLE = HERE / "w169_1_public_combos.jsonl.gz"
RESULT_JSON = HERE / "result_w169_1_public.json"
SPORTS = {"KXNBA": "NBA", "KXNFL": "NFL", "KXNHL": "NHL"}


def get(path: str, base: str = "", **q) -> dict:
    url = f"{base or KALSHI}{path}?{urllib.parse.urlencode(q)}"
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60) as r:
                time.sleep(SLEEP_S)
                return json.load(r)
        except Exception:  # noqa: BLE001 -- rate limit or a dropped read: back off, then give up loudly
            if i == 5:
                raise
            time.sleep(2 ** i)


def ts(s: str) -> datetime:
    """Kalshi trims trailing zeros from the fraction; fromisoformat before 3.11 wants exactly 6 digits."""
    s = re.sub(r"\.(\d+)", lambda m: "." + m.group(1)[:6].ljust(6, "0"), s.replace("Z", "+00:00"))
    return datetime.fromisoformat(s)


def windows():
    d, end = datetime.fromisoformat(START).replace(tzinfo=timezone.utc), datetime.fromisoformat(END).replace(tzinfo=timezone.utc)
    while d <= end:
        for h in HOURS:
            yield d + timedelta(hours=h)
        d += timedelta(days=1)


def done_keys(path: Path, key: str) -> dict:
    if not path.exists():
        return {}
    return {(r := json.loads(line))[key]: r for line in path.open()}


def fetch_markets(tickers: list, store: Path, keep) -> dict:
    have = done_keys(store, "ticker")
    todo = [t for t in tickers if t not in have]
    with store.open("a") as fh:
        for i in range(0, len(todo), BATCH):
            chunk = todo[i:i + BATCH]
            got = {m["ticker"]: keep(m) for m in get("/markets", tickers=",".join(chunk), limit=1000).get("markets", [])}
            for t in chunk:
                row = got.get(t) or {"ticker": t, "missing": True}
                have[t] = row
                fh.write(json.dumps(row) + "\n")
            if (i // BATCH) % 50 == 0:
                print(f"  {store.name}: {i + len(chunk)}/{len(todo)}", flush=True)
    return have


def pull(work: Path) -> None:
    work.mkdir(parents=True, exist_ok=True)
    tape = work / "trades.jsonl"
    seen = done_keys(tape, "window")
    with tape.open("a") as fh:
        for w in windows():
            k = w.strftime("%Y-%m-%dT%H")
            if k in seen:
                continue
            t = int(w.timestamp())
            tr = get("/markets/trades", min_ts=t - WINDOW_S, max_ts=t, limit=1000).get("trades", [])
            rows = [[x["ticker"], x["created_time"], float(x["yes_price_dollars"]), x.get("taker_outcome_side") or x.get("taker_side"), float(x.get("count_fp") or 0)]
                    for x in tr if x["ticker"].startswith("KXMVE")]
            seen[k] = {"window": k, "n_all": len(tr), "rows": rows}
            fh.write(json.dumps(seen[k]) + "\n")
    first: dict = {}
    for rec in seen.values():
        for tk, at, px, side, n in rec["rows"]:
            if tk not in first or ts(at) < ts(first[tk][0]):
                first[tk] = (at, px, side, n)
    print(f"windows {len(seen)} combo tickers {len(first)}", flush=True)
    combos = fetch_markets(sorted(first), work / "combos.jsonl", lambda m: {
        "ticker": m["ticker"], "result": m.get("result"), "status": m.get("status"),
        "legs": [[l.get("market_ticker"), l.get("side")] for l in m.get("mve_selected_legs") or []]})
    # only all-NBA/NFL/NHL combos need their leg start times; the rest are counted, not scored
    legs = sorted({t for c in combos.values() if sport_of(c.get("legs")) != "other" for t, _ in c["legs"]})
    print(f"legs {len(legs)}", flush=True)
    occ = fetch_markets(legs, work / "legs.jsonl", lambda m: {"ticker": m["ticker"], "occ": m.get("occurrence_datetime") or m.get("expected_expiration_time")})
    drop: Counter = Counter()
    out = []
    for tk, (at, px, side, n) in sorted(first.items()):
        c = combos[tk]
        sp = sport_of(c.get("legs"))
        if sp == "other":
            drop["a_leg_outside_nba_nfl_nhl"] += 1
            continue
        if c.get("result") not in ("yes", "no"):
            drop[f"not_settled_yes_no:{c.get('result') or c.get('status')}"] += 1
            continue
        starts = [occ.get(t, {}).get("occ") for t, _ in c["legs"]]
        if any(s is None for s in starts):
            drop["no_leg_time"] += 1
            continue
        first_end = min(ts(s) for s in starts)
        lead = (first_end - ts(at)).total_seconds() / 3600.0
        if lead < LEAD_H:
            drop["in_game_or_too_close"] += 1
            continue
        events = sorted({t.split("-")[1] for t, _ in c["legs"]})
        out.append({"ticker": tk, "ts": at, "price": px, "taker": side, "contracts": n, "legs": c["legs"], "n_legs": len(c["legs"]), "sport": sp,
                    "games": len(events), "night": (first_end - timedelta(hours=9)).strftime("%Y-%m-%d"), "y": int(c["result"] == "yes")})
    meta = {"meta": True, "start": START, "end": END, "hours_utc": HOURS, "window_s": WINDOW_S, "lead_h": LEAD_H, "windows": len(seen),
            "combo_tickers_sampled": len(first), "dropped": dict(drop), "rows": len(out)}
    with gzip.GzipFile(SAMPLE, "wb", mtime=0) as fh:
        for r in [meta, *out]:
            fh.write((json.dumps(r, separators=(",", ":")) + "\n").encode())
    print(json.dumps(meta), flush=True)


def sport_of(legs) -> str:
    """NBA / NFL / NHL / a '+' join of those when a combo crosses them; 'other' if any leg is another sport or market."""
    if not legs:
        return "other"
    out = set()
    for t, _ in legs:
        s = next((v for k, v in SPORTS.items() if str(t).startswith(k)), None)
        if s is None or len(str(t).split("-")) < 2:
            return "other"
        out.add(s)
    return "+".join(sorted(out))


def leg_bucket(n: int) -> str:
    return str(n) if n <= 4 else ("5-7" if n <= 7 else "8+")


def logloss(p: float, y: int) -> float:
    p = min(max(p, 1e-4), 1 - 1e-4)
    return -math.log(p if y else 1 - p)


def stats(rows: list, series: str = "KXMVECROSSCATEGORY") -> dict:
    """price vs result for one slice. gap = hit - price (negative = YES was rich). other_side_net = (price - y) - taker fee on the NO side."""
    def ci(f):
        by = defaultdict(list)
        for r in rows:
            by[r["night"]].append(f(r))
        m, lo, hi = cluster_bootstrap(by, alpha=0.10)
        return [round(m, 4), round(lo, 4), round(hi, 4)]
    return {"n": len(rows), "nights": len({r["night"] for r in rows}), "mean_price": round(sum(r["price"] for r in rows) / len(rows), 4),
            "hit": round(sum(r["y"] for r in rows) / len(rows), 4), "gap_hit_minus_price": ci(lambda r: r["y"] - r["price"]),
            "brier": round(sum((r["price"] - r["y"]) ** 2 for r in rows) / len(rows), 4),
            "log_loss": round(sum(logloss(r["price"], r["y"]) for r in rows) / len(rows), 4),
            "other_side_net": ci(lambda r: r["price"] - r["y"] - fee_rate(series, 1 - r["price"]))}


def score() -> None:
    with gzip.open(SAMPLE, "rt") as fh:
        meta, *rows = [json.loads(line) for line in fh]
    cuts = {
        "all": lambda r: "all",
        "taker_side": lambda r: f"taker_{r['taker']}",
        "legs": lambda r: leg_bucket(r["n_legs"]),
        "legs_taker_yes": lambda r: leg_bucket(r["n_legs"]) if r["taker"] == "yes" else None,
        "price_taker_yes": lambda r: None if r["taker"] != "yes" else next(f"<={c}" for c in (0.05, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0) if r["price"] <= c),
        "sport_taker_yes": lambda r: r["sport"] if r["taker"] == "yes" else None,
        "games_taker_yes": lambda r: ("same_game" if r["games"] == 1 else "multi_game") if r["taker"] == "yes" else None,
    }
    out = {"meta": meta, "tables": {}}
    for name, key in cuts.items():
        groups = defaultdict(list)
        for r in rows:
            if (k := key(r)) is not None:
                groups[k].append(r)
        out["tables"][name] = {k: stats(v) for k, v in sorted(groups.items())}
        print(f"\n== {name}")
        for k, s in out["tables"][name].items():
            print(f"{k:>12} n={s['n']:>6} nights={s['nights']:>3} price={s['mean_price']:.4f} hit={s['hit']:.4f} gap={s['gap_hit_minus_price']} "
                  f"brier={s['brier']} ll={s['log_loss']} other_side_net={s['other_side_net']}")
    safe_out(RESULT_JSON).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(meta))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("pull", "score"))
    ap.add_argument("--work", type=Path)
    a = ap.parse_args()
    pull(a.work) if a.cmd == "pull" else score()
