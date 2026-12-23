"""W174.4 pull: KXNHLTOTAL list, strike quotes (1-minute candles) and prints for 300 sampled games. Resumable.
usage: python3 pull.py <dir of NHL_EVENTS>     (SPEC.md fixes every rule; stops at CALL_CAP calls)"""
import json
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache"
B = "https://api.elections.kalshi.com/trade-api/v2"
CALL_CAP, GAP, SEED, N_GAMES = 3600, 1.0, 1744, 300
PERIOD_OFF = (8 * 60, 62 * 60, 116 * 60)   # assumed period starts after the scheduled start
TARGETS = (0.05, 0.12)
MON = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}
ALIAS = {"LAK": ("LA",), "NJD": ("NJ",), "SJS": ("SJ",), "TBL": ("TB",), "VGK": ("VEG",), "WSH": ("WAS",),
         "MTL": ("MON",), "UTA": ("UTAH",), "CBJ": ("CLB",), "NSH": ("NAS",)}


class Client:
    def __init__(self):
        self.f = CACHE / "calls.txt"
        self.n = int(self.f.read_text()) if self.f.exists() else 0
        self.last = 0.0

    def get(self, path, **params):
        url = B + path + "?" + urllib.parse.urlencode(params)
        for a in range(8):
            if self.n >= CALL_CAP:
                raise SystemExit("call cap reached")
            time.sleep(max(0.0, self.last + GAP - time.time()))
            self.last = time.time()
            self.n += 1
            safe_out(self.f).write_text(str(self.n))
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
                return json.load(urllib.request.urlopen(req, timeout=60))
            except urllib.error.HTTPError as e:
                if e.code != 429 and e.code < 500:
                    raise
            except (urllib.error.URLError, TimeoutError, OSError):
                pass
            time.sleep(3 + 3 * a)
        raise RuntimeError("gave up on " + url)


def ts(s):
    s = re.sub(r"\.(\d+)", lambda m: "." + m.group(1)[:6].ljust(6, "0"), s.replace("Z", "+00:00"))
    return datetime.fromisoformat(s).timestamp()


def listing(cl):
    f = CACHE / "markets.json"
    if f.exists():
        return json.loads(f.read_text())
    out, cur = [], ""
    while True:
        d = cl.get("/historical/markets", series_ticker="KXNHLTOTAL", limit=1000, **({"cursor": cur} if cur else {}))
        out += [{k: m.get(k) for k in ("ticker", "event_ticker", "result", "close_time", "volume_fp")} for m in d["markets"]]
        cur = d.get("cursor") or ""
        if not cur or not d["markets"]:
            break
    safe_out(f).write_text(json.dumps(out))
    return out


def sample(markets, store):
    """[(split, game row, event, {N: market})] in pull order."""
    games = pd.concat([pd.read_parquet(Path(store) / f"games_{s}.parquet") for s in (2025, 2026)])
    games = games[games.has_pbp & games.game_type.isin([2, 3])]
    index = {}
    for g in games.itertuples():
        for a in (g.away, *ALIAS.get(g.away, ())):
            for h in (g.home, *ALIAS.get(g.home, ())):
                index[(g.game_date_et, a + h)] = g
    excluded = set((HERE / "excluded_w172_games.txt").read_text().split())
    ev = defaultdict(dict)
    for m in markets:
        if m["result"] in ("yes", "no"):
            ev[m["event_ticker"]][int(m["ticker"].rsplit("-", 1)[1])] = m
    months, unmatched, out_excluded = defaultdict(list), [], 0
    for e, ladder in sorted(ev.items()):
        tail = e.split("-")[1]
        day = f"20{tail[:2]}-{MON[tail[2:5]]:02d}-{tail[5:7]}"
        month = day[:7]
        if not ("2025-10" <= month <= "2026-06" or month == "2026-10"):
            continue
        if "NHL:" + tail in excluded:
            out_excluded += 1
            continue
        g = index.get((day, tail[7:]))
        if g is None:
            unmatched.append(e)
            continue
        months[month].append((g, e, ladder))
    # even by month: fill one game per month in turn until N_GAMES
    for month, rows in months.items():
        random.Random(f"{SEED}|{month}").shuffle(rows)
    order, i = [], 0
    while len(order) < N_GAMES and any(i < len(r) for r in months.values()):
        for month in sorted(months):
            if i < len(months[month]) and len(order) < N_GAMES:
                order.append(("fit" if i % 2 == 0 else "judge", *months[month][i]))
        i += 1
    nights = defaultdict(int)
    for rows in months.values():
        for g, _, _ in rows:
            nights[g.game_date_et] += 1
    safe_out(CACHE / "frame.json").write_text(json.dumps(
        {"months": {m: len(r) for m, r in months.items()}, "nights": nights, "unmatched": unmatched,
         "excluded": out_excluded}))
    return order


def quote_at(candles, t):
    """(bid, ask) of the last minute that had ended by t, or None."""
    q = None
    for end, bid, ask in candles:
        if end > t:
            break
        q = (bid, ask)
    return q


def candles_of(cl, ticker, lo, hi):
    d = cl.get(f"/historical/markets/{ticker}/candlesticks", start_ts=lo, end_ts=hi, period_interval=1)
    out = []
    for c in d.get("candlesticks") or []:
        bid, ask = c["yes_bid"].get("close"), c["yes_ask"].get("close")
        if bid is not None and ask is not None:
            out.append((c["end_period_ts"], float(bid), float(ask)))
    return out


def choose(cl, ladder, sched, lo, hi):
    """Fetch strikes until each period's 5c and 12c are bracketed. Returns (candles by N, [chosen Ns] per period)."""
    got = {}

    def fetch(n):
        got[n] = candles_of(cl, ladder[n]["ticker"], lo, hi)

    def mid(n, t):
        q = quote_at(got[n], t)
        return None if q is None else (q[0] + q[1]) / 2

    ns = sorted(ladder)
    fetch(min(ns, key=lambda n: abs(n - 8)))
    picks = []
    for off in PERIOD_OFF:
        t = sched + off
        chosen = []
        for target in TARGETS:
            while True:
                known = {n: mid(n, t) for n in got}
                known = {n: v for n, v in known.items() if v is not None}
                above = [n for n, v in known.items() if v >= target]   # too dear: go to a higher strike
                below = [n for n, v in known.items() if v < target]
                if above and below:
                    a, b = max(above), min(below)
                    want = [n for n in ns if a < n < b and n not in got]
                elif above:
                    want = [n for n in ns if n > max(got) ][:1]
                else:
                    want = [n for n in ns if n < min(got)][-1:]
                if not want:
                    break
                fetch(want[len(want) // 2])
            if known:
                chosen.append(min(known, key=lambda n: (abs(known[n] - target), n)))
        picks.append(sorted(set(chosen)))
    return got, picks


def prints_of(cl, ticker, lo, hi):
    out, cur = [], ""
    for _ in range(6):
        d = cl.get("/historical/trades", ticker=ticker, limit=1000, min_ts=lo, max_ts=hi,
                   **({"cursor": cur} if cur else {}))
        rows = d.get("trades") or []
        out += [(ts(t["created_time"]), float(t["yes_price_dollars"]), float(t["count_fp"]), t["taker_side"])
                for t in rows if not t.get("is_block_trade")]
        cur = d.get("cursor") or ""
        if not cur or not rows:
            return sorted(out), True
    return sorted(out), False


def main(store):
    CACHE.mkdir(exist_ok=True)
    cl = Client()
    order = sample(listing(cl), store)
    out = CACHE / "pull.jsonl"
    done = {json.loads(x)["event"] for x in out.open()} if out.exists() else set()
    print("games sampled", len(order), "done", len(done), "calls", cl.n, flush=True)
    with out.open("a") as fh:
        for i, (split, g, event, ladder) in enumerate(order):
            if event in done:
                continue
            sched = int(ts(g.start_time_utc))
            close = int(max(ts(m["close_time"]) for m in ladder.values()))
            lo, hi = sched - 600, min(close + 120, sched + 6 * 3600)
            candles, picks = choose(cl, ladder, sched, lo, hi)
            prints, complete = {}, {}
            for n in sorted({n for p in picks for n in p}):
                end = int(min(ts(ladder[n]["close_time"]), hi)) + 1
                prints[n], complete[n] = prints_of(cl, ladder[n]["ticker"], sched + PERIOD_OFF[0], end)
            fh.write(json.dumps({"event": event, "split": split, "game_id": int(g.game_id), "season": int(g.season),
                                 "day": g.game_date_et, "sched": sched, "close": close, "picks": picks,
                                 "result": {n: ladder[n]["result"] for n in candles},
                                 "candles": candles, "prints": prints, "complete": complete}) + "\n")
            fh.flush()
            if i % 25 == 0:
                print(i, event, "calls", cl.n, flush=True)
    print("all done, calls", cl.n)


if __name__ == "__main__":
    main(sys.argv[1])
