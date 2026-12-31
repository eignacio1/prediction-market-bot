"""W188.2 (SPEC "The sample"): the pull. 186.4's draw, rules and helpers are imported from ``resting_baseball_186/pull.py``; this adds
the live Kalshi route, counts a 404 as a miss, and fixes the new sample. Everything lands under this folder's ``_raw/`` (not in git).
    python3 collect.py nflverse --shared <w179_6_nflverse>   football listings + candles: list-nfl, nfl
Baseball was not run (SPEC Amendment 1, data terms): no step here calls the MLB stats service."""
from __future__ import annotations

import argparse
import json
import shutil
import sys
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "resting_baseball_186"))
import pull as P  # noqa: E402
from _fence import safe_out  # noqa: E402

RAW = HERE / "_raw"
P.RAW = RAW
BUDGET = 20000
CUTOFF = "2026-11-25T00:00:00Z"                  # historical/cutoff, market_settled_ts, read 2026-12-30
FOOTBALL = {"KXNFLREC": ("receptions", "2026-11-01"), "KXNFLRECYDS": ("receiving_yards", "2026-09-01"),
            "KXNFLRSHYDS": ("rushing_yards", "2026-09-01")}
NFL_END = "2026-12-29"
KEEP = ("ticker", "event_ticker", "yes_sub_title", "floor_strike", "settlement_value_dollars", "volume_fp", "settlement_ts",
        "close_time")


def download(url: str, name: str) -> None:
    f = safe_out(RAW / "nflverse" / name)
    if not f.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "pm-research"})
        with urllib.request.urlopen(req, timeout=120) as r, open(f, "wb") as out:
            shutil.copyfileobj(r, out)
    print(name, f.stat().st_size, flush=True)


def nflverse(shared: Path) -> None:
    download("https://github.com/nflverse/nfldata/raw/master/data/games.csv", "games.csv")
    download("https://github.com/nflverse/nflverse-data/releases/download/stats_player/stats_player_week_2026.csv",
             "stats_player_week_2026.csv")
    safe_out(RAW / "nflverse" / "stats_player_week_2025.csv").write_bytes((shared / "stats_player_week_2025.csv").read_bytes())


def pages(path: str):
    cursor = ""
    while True:
        res = P.kalshi(path + (f"&cursor={cursor}" if cursor else ""))
        if "error" in res:
            raise SystemExit(f"listing {path}: {res['error']}")
        yield res["markets"]
        cursor = res.get("cursor")
        if not cursor or not res["markets"]:
            return


def list_nfl() -> None:
    """Both routes: settled before the cutoff is in ``historical/``, after it only in the live list."""
    for series, (_, first) in FOOTBALL.items():
        f = RAW / f"listing_{series}.json.gz"
        if f.exists():
            continue
        out = {}
        for path in (f"historical/markets?series_ticker={series}&limit=1000",
                     f"markets?series_ticker={series}&status=settled&limit=1000"):
            for page in pages(path):
                days = []
                for m in page:
                    days.append(P.day_of(m["event_ticker"]))
                    if first <= days[-1] < NFL_END:
                        out[m["ticker"]] = {k: m.get(k) for k in KEEP}
                if path.startswith("historical") and days and max(days) < first:
                    break
        P.save(f, list(out.values()))
        print(series, "markets kept", len(out), "calls so far", P.spent(), flush=True)


def nfl_plan(miss: dict) -> list:
    P.NFL = {s: col for s, (col, _) in FOOTBALL.items()}
    P.END = NFL_END
    return P.nfl_plan(RAW / "nflverse", miss)


def historical(ticker: str, settled: dict) -> bool:
    st = settled.get(ticker)
    return st is None or pd.Timestamp(st) < pd.Timestamp(CUTOFF)


def num(d, key: str = "close"):
    d = d or {}
    v = d.get(key, d.get(key + "_dollars"))
    return None if v is None else float(v)


def candles(series: str, ticker: str, start: int, old: bool):
    """Rows [end_ts, bid, ask, low, high, volume], or None for a 404 (a counted miss, not "no trades")."""
    base = f"historical/markets/{ticker}" if old else f"series/{series}/markets/{ticker}"
    res = P.kalshi(f"{base}/candlesticks?start_ts={start - 18000}&end_ts={start - 1800}&period_interval=1")
    if res.get("error") == 404:
        return None
    if "error" in res:
        raise SystemExit(f"candles {ticker}: {res['error']}")
    return [[c["end_period_ts"], num(c.get("yes_bid")), num(c.get("yes_ask")), num(c.get("price"), "low"),
             num(c.get("price"), "high"), float(c.get("volume", c.get("volume_fp")) or 0)] for c in res.get("candlesticks", [])]


def pull(plans: list, settled: dict) -> None:
    for i, p in enumerate(plans):
        g = p["game"]
        f = RAW / g["sport"] / f"{g['gid']}.json.gz"
        if f.exists() or not p["rows"]:
            continue
        if P.spent() + len(p["rows"]) > BUDGET:
            print("budget reached at", g["sport"], "game", i, "of", len(plans), "calls", P.spent(), flush=True)
            return
        for r in p["rows"]:
            old = historical(r["ticker"], settled)
            r["route"] = "historical" if old else "live"
            r["candles"] = candles(r["series"], r["ticker"], g["start"], old)
        P.save(f, p)
        if i % 50 == 0:
            print(g["sport"], i, "of", len(plans), g["date"], "calls", P.spent(), flush=True)
    print("done", "calls", P.spent(), flush=True)


def nfl() -> None:
    miss: dict = {}
    plans = nfl_plan(miss)
    safe_out(HERE / "PLAN_MISSES_NFL.json").write_text(json.dumps(miss, indent=1) + "\n")
    print("NFL games", len(plans), "markets", sum(len(p["rows"]) for p in plans), miss, flush=True)
    settled = {m["ticker"]: m.get("settlement_ts") or m.get("close_time")
               for s in FOOTBALL for m in P.load(RAW / f"listing_{s}.json.gz")}
    pull(plans, settled)


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("step", choices=("nflverse", "list-nfl", "nfl"))
    a.add_argument("--shared", type=Path)
    o = a.parse_args()
    if o.step == "nflverse":
        return nflverse(o.shared)
    {"list-nfl": list_nfl, "nfl": nfl}[o.step]()


if __name__ == "__main__":
    main()
