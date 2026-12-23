"""W173.2 pull: NHL 2025-26 market lists, then hourly candles for 9 rungs a game. Resumable; raw responses stay in cache/ (not in git).

usage: pull.py <NHL_EVENTS dir>     (stops at CALL_CAP calls in total, counted across restarts)
"""
import gzip
import json
import random
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

B = "https://api.elections.kalshi.com/trade-api/v2"
CACHE = HERE / "cache"
CALL_CAP, GAP, SEED, PROBES = 3550, 1.0, 1732, 8
SERIES = ("KXNHLTOTAL", "KXNHLSPREAD", "KXNHLGAME", "KXNHLGOAL")
ALIAS = {"LAK": "LA", "NJD": "NJ", "SJS": "SJ", "TBL": "TB"}  # store code -> Kalshi code
KEEP = ("ticker", "event_ticker", "floor_strike", "yes_sub_title", "result", "settlement_value_dollars", "volume_fp", "close_time")


class Client:
    def __init__(self):
        self.f = CACHE / "calls.txt"
        self.n = int(self.f.read_text()) if self.f.exists() else PROBES
        self.last, self.slow_until = 0.0, 0.0

    def get(self, path, params):
        url = B + path + "?" + urllib.parse.urlencode(params)
        for a in range(8):
            if self.n >= CALL_CAP:
                raise SystemExit("call cap reached")
            gap = GAP * (2 if time.time() < self.slow_until else 1)
            time.sleep(max(0.0, self.last + gap - time.time()))
            self.last = time.time()
            self.n += 1
            safe_out(self.f).write_text(str(self.n))
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
                return json.load(urllib.request.urlopen(req, timeout=60))
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    time.sleep(5)
                    self.slow_until = time.time() + 60
                    continue
                if e.code == 404:
                    return None
                if e.code < 500:
                    raise
            except (urllib.error.URLError, TimeoutError, OSError):
                pass
            time.sleep(2 + 2 * a)
        raise RuntimeError(f"gave up on {url}")


def list_series(cli, series):
    out = CACHE / f"list_{series}.json.gz"
    if out.exists():
        return json.load(gzip.open(out, "rt"))
    rows, cursor = [], ""
    while True:
        j = cli.get("/historical/markets", {"series_ticker": series, "limit": 1000, **({"cursor": cursor} if cursor else {})})
        page = j["markets"]
        rows += [{k: m.get(k) for k in KEEP} for m in page]
        cursor = j.get("cursor")
        if not page or not cursor or min(m["close_time"] for m in page) < "2025-09-25":
            break
    json.dump(rows, gzip.open(safe_out(out), "wt"))
    return rows


def suffix(g):
    d = datetime.strptime(str(g.game_date_et)[:10], "%Y-%m-%d")
    return d.strftime("%y%b%d").upper() + ALIAS.get(g.away, g.away) + ALIAS.get(g.home, g.home)


def pick(game, mk, home):
    """The 9 rungs, chosen on strike and a seeded draw only (never volume or result)."""
    tot = [m for m in mk.get("KXNHLTOTAL", []) if m["floor_strike"] in (5.5, 6.5, 7.5, 8.5)]
    spr = [m for m in mk.get("KXNHLSPREAD", []) if m["floor_strike"] == 1.5]
    win = [m for m in mk.get("KXNHLGAME", []) if m["ticker"].rsplit("-", 1)[1] == ALIAS.get(home, home)]
    rng = random.Random(f"{SEED}:{game}")
    goal = []
    for k in (0.5, 1.5):
        c = sorted((m for m in mk.get("KXNHLGOAL", []) if m["floor_strike"] == k), key=lambda m: m["ticker"])
        if c:
            goal.append(rng.choice(c))
    return tot + spr + win + goal


def seeded_order(cli, store):
    """[(game row, markets by series)] in the seeded round-robin order, and the match counts."""
    games = pd.read_parquet(Path(store) / "games_2025.parquet")
    games = games[games.game_type.isin((2, 3))].sort_values(["start_time_utc", "game_id"])
    by_event = defaultdict(lambda: defaultdict(list))
    for s in SERIES:
        for m in list_series(cli, s):
            by_event[m["event_ticker"].split("-", 1)[1]][s].append(m)
        print(s, "listed; calls", cli.n, flush=True)
    months, counts = defaultdict(list), {"games": len(games), "no_start": 0, "no_total_market": 0}
    for g in games.itertuples():
        if pd.isna(g.start_time_utc) or not str(g.start_time_utc):
            counts["no_start"] += 1
            continue
        mk = by_event.get(suffix(g))
        if not mk or not mk.get("KXNHLTOTAL"):
            counts["no_total_market"] += 1
            continue
        months[str(g.game_date_et)[:7]].append((g, mk))
    rng = random.Random(SEED)
    for k in sorted(months):
        rng.shuffle(months[k])
    order = [months[k][i] for i in range(max(map(len, months.values()))) for k in sorted(months) if i < len(months[k])]
    counts["matched"] = {k: len(v) for k, v in sorted(months.items())}
    safe_out(CACHE / "match_counts.json").write_text(json.dumps(counts))
    print(counts, flush=True)
    return order, counts


def main():
    CACHE.mkdir(exist_ok=True)
    (CACHE / "candles").mkdir(exist_ok=True)
    cli = Client()
    order, _ = seeded_order(cli, sys.argv[1])
    done = 0
    for g, mk in order:
        start = int(pd.Timestamp(g.start_time_utc).timestamp())
        rungs = pick(suffix(g), mk, g.home)
        out = CACHE / "candles" / f"{g.game_id}.json.gz"
        if out.exists():
            done += 1
            continue
        if cli.n + len(rungs) > CALL_CAP:
            break
        rec = []
        for m in rungs:
            j = cli.get(f"/historical/markets/{m['ticker']}/candlesticks",
                        {"start_ts": start - 31 * 3600, "end_ts": start, "period_interval": 60})
            rec.append({"market": m, "candles": (j or {}).get("candlesticks", []), "missing": j is None})
        json.dump({"game_id": int(g.game_id), "start": start, "rungs": rec}, gzip.open(safe_out(out), "wt"))
        done += 1
        if done % 25 == 0:
            print(done, "games; calls", cli.n, flush=True)
    print("done:", done, "games; calls", cli.n)


if __name__ == "__main__":
    main()
