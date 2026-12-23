"""W172.3 pull: list settled game-winner events, then one 1-minute candle call per game. Public GETs, resumable.

  python3 12_EXPLORATORY/inplay_overshoot/pull.py        # writes raw/markets.jsonl and raw/candles.jsonl (git-ignored)
"""
from __future__ import annotations

import json
import os
import random
import re
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from _fence import safe_out  # noqa: E402

BASE = "https://api.elections.kalshi.com/trade-api/v2"
RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw")
SERIES = {"KXNBAGAME": "NBA", "KXNHLGAME": "NHL", "KXNFLGAME": "NFL", "KXMLBGAME": "MLB"}
SEED, CAP, GAP, ET = 1723, 2800, 1.2, ZoneInfo("America/New_York")


def ep(s: str) -> float:
    s = re.sub(r"\.(\d+)", lambda m: "." + m.group(1)[:6].ljust(6, "0"), s.replace("Z", "+00:00"))
    return datetime.fromisoformat(s).timestamp()


def day(s: str) -> float:
    return datetime.fromisoformat(s).replace(tzinfo=timezone.utc).timestamp()


CURRENT = {"NFL": day("2026-09-09"), "NHL": day("2026-09-29"), "NBA": day("2026-10-20")}
OLD = {"NBA": (day("2025-10-01"), day("2026-07-01")), "NHL": (day("2025-10-01"), day("2026-07-01")),
       "MLB": (day("2026-03-20"), day("2026-11-01"))}


class Client:
    def __init__(self):
        self.calls, self.gap, self.slow_until, self.last = 0, GAP, 0.0, 0.0

    def get(self, path: str) -> dict:
        for attempt in range(6):
            if time.time() > self.slow_until:
                self.gap = GAP
            time.sleep(max(0.0, self.last + self.gap - time.time()))
            self.last = time.time()
            self.calls += 1
            try:
                with urllib.request.urlopen(BASE + path, timeout=30) as r:
                    return json.load(r)
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    raise
                if e.code == 429:
                    time.sleep(5)
                    self.gap, self.slow_until = GAP * 2, time.time() + 60
                else:
                    time.sleep(3 * (attempt + 1))
            except Exception:
                time.sleep(3 * (attempt + 1))
        raise RuntimeError("fetch failed: " + path)


def start_of(sport: str, m: dict) -> float | None:
    exp = ep(m["expected_expiration_time"])
    if sport != "MLB":
        return exp - 3 * 3600
    g = re.search(r"-(\d\d[A-Z]{3}\d\d\d{4})", m["ticker"])
    if not g:
        return None
    start = datetime.strptime(g.group(1), "%y%b%d%H%M").replace(tzinfo=ET).timestamp()
    return start if 2 * 3600 <= exp - start <= 5 * 3600 else None


def list_markets(cli: Client) -> list:
    path = os.path.join(RAW, "markets.jsonl")
    if os.path.exists(path):
        return [json.loads(x) for x in open(path)]
    events, dropped = {}, Counter()
    for series, sport in SERIES.items():
        for hist, base in ((False, "/markets?status=settled&"), (True, "/historical/markets?")):
            cursor = ""
            while True:
                d = cli.get(f"{base}series_ticker={series}&limit=1000" + (f"&cursor={cursor}" if cursor else ""))
                for m in d.get("markets", []):
                    if not m.get("expected_expiration_time") or not m.get("close_time"):
                        dropped[sport + " no_time"] += 1
                        continue
                    row = events.get(m["event_ticker"])
                    if row is None or m["ticker"] < row["ticker"]:
                        start = start_of(sport, m)
                        events[m["event_ticker"]] = {
                            "ticker": m["ticker"], "event": m["event_ticker"], "series": series, "sport": sport,
                            "hist": hist, "start": start, "close": ep(m["close_time"]),
                            "y": m.get("settlement_value_dollars"), "result": m.get("result")}
                cursor = d.get("cursor") or ""
                if not cursor or not d.get("markets"):
                    break
    rows = list(events.values())
    with open(safe_out(path), "w") as fh:
        fh.writelines(json.dumps(r) + "\n" for r in rows)
    print("listed events", len(rows), "dropped", dict(dropped), flush=True)
    return rows


def plan(rows: list) -> tuple[list, list]:
    ok = [r for r in rows if r["start"] is not None]
    current = [r for r in ok if r["sport"] in CURRENT and r["start"] >= CURRENT[r["sport"]]]
    old = [r for r in ok if r["sport"] in OLD and OLD[r["sport"]][0] <= r["start"] < OLD[r["sport"]][1]]
    current.sort(key=lambda r: r["event"])
    old.sort(key=lambda r: r["event"])
    random.Random(SEED).shuffle(old)
    print("pool current", dict(Counter(r["sport"] for r in current)), "older", dict(Counter(r["sport"] for r in old)),
          "no start", len(rows) - len(ok), flush=True)
    return current, old


def candle(c: dict) -> list:
    b, a = c.get("yes_bid") or {}, c.get("yes_ask") or {}
    bid = b.get("close_dollars", b.get("close"))
    ask = a.get("close_dollars", a.get("close"))
    vol = c.get("volume_fp", c.get("volume"))
    return [c["end_period_ts"], None if bid is None else float(bid), None if ask is None else float(ask),
            None if vol is None else float(vol)]


def main() -> None:
    os.makedirs(RAW, exist_ok=True)
    cli = Client()
    fresh = not os.path.exists(os.path.join(RAW, "markets.jsonl"))
    rows = list_markets(cli)
    current, old = plan(rows)
    out = os.path.join(RAW, "candles.jsonl")
    done = [json.loads(x) for x in open(out)] if os.path.exists(out) else []
    have = {d["event"] for d in done}
    used = (cli.calls if fresh else 40) + len(done)
    by_sport = Counter(d["sport"] for d in done)
    print("listing calls", cli.calls, "resume", len(done), flush=True)
    with open(safe_out(out), "a") as fh:
        for r in current + old:
            if used >= CAP:
                break
            if r["event"] in have:
                continue
            s, e = int(r["start"]) - 1800, int(min(r["close"] + 60, r["start"] + 8 * 3600))
            if e <= s:
                continue
            q = f"candlesticks?start_ts={s}&end_ts={e}&period_interval=1"
            p = (f"/historical/markets/{r['ticker']}/{q}" if r["hist"]
                 else f"/series/{r['series']}/markets/{r['ticker']}/{q}")
            try:
                c = [candle(x) for x in cli.get(p).get("candlesticks", [])]
                err = None
            except Exception as exc:  # recorded and counted, never silently skipped
                c, err = [], str(exc)[:120]
            used += 1
            fh.write(json.dumps({"event": r["event"], "sport": r["sport"], "c": c, "err": err}) + "\n")
            fh.flush()
            by_sport[r["sport"]] += 1
            if used % 200 == 0:
                print("calls", used, "games", dict(by_sport), flush=True)
    print("DONE calls", used, "games", dict(by_sport), flush=True)


if __name__ == "__main__":
    main()
