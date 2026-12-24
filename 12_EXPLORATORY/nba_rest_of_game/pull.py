"""W176.2 Kalshi history pull: 2025-26 NBA only, no key, resumable, one call per 1.5 s, at most 1,500 calls.

Run: python3 pull.py <cache_dir>. Seal: markets whose event date is outside 2025-10-01..2026-06-30 are dropped before
anything is written, so no settled 2026-27 result is ever cached.
"""
import json
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime
from pathlib import Path
from statistics import NormalDist, median

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402  (cache_dir must sit inside 12_EXPLORATORY; this folder's cache/ is git-ignored)

BASE = "https://api.elections.kalshi.com/trade-api/v2"
CAP, GAP_S, N_GAMES, SEED = 1500, 1.5, 190, 1762
FIRST, LAST = date(2025, 10, 1), date(2026, 6, 30)
SD_MARGIN, SD_TOTAL = 13.5, 19.0  # only used to pick rungs and invert one mid; the score script uses fitted values


class Puller:
    def __init__(self, root: Path):
        self.root = root
        safe_out(root).mkdir(exist_ok=True)
        self.count_file = root / "calls.txt"
        self.calls = int(self.count_file.read_text()) if self.count_file.exists() else 0
        self.last = 0.0

    def get(self, name: str, path: str, keep=None, **params):
        f = self.root / f"{name}.json"
        if f.exists():
            return json.loads(f.read_text())
        url = f"{BASE}{path}?{urllib.parse.urlencode(params)}"
        back = 10
        while True:
            if self.calls >= CAP:
                raise SystemExit(f"call cap {CAP} reached")
            time.sleep(max(0.0, self.last + GAP_S - time.time()))
            self.last = time.time()
            self.calls += 1
            safe_out(self.count_file).write_text(str(self.calls))
            try:
                with urllib.request.urlopen(url, timeout=30) as r:
                    d = json.load(r)
                break
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    d = {"error": 404}
                    break
                if e.code != 429 or back > 120:
                    raise
            except (urllib.error.URLError, TimeoutError):
                if back > 120:
                    raise
            time.sleep(back)
            back *= 2
        if keep:
            d = keep(d)
        safe_out(f).write_text(json.dumps(d))
        return d


def event_date(ticker: str) -> date:
    key = ticker.split("-")[1]
    return datetime.strptime(key[:7], "%y%b%d").date()


def keep_season(d: dict) -> dict:
    ms = d.get("markets", [])
    dates = [event_date(m["ticker"]) for m in ms]
    kept = [{k: m.get(k) for k in ("ticker", "event_ticker", "floor_strike", "result")}
            for m, dt in zip(ms, dates) if FIRST <= dt <= LAST]
    return {"markets": kept, "cursor": d.get("cursor"), "done": bool(dates) and max(dates) < FIRST}


def listing(p: Puller, series: str) -> dict:
    """{game key: [markets]} for the season."""
    out, cursor, page = {}, "", 0
    while True:
        q = {"series_ticker": series, "limit": 1000}
        if cursor:
            q["cursor"] = cursor
        d = p.get(f"list_{series}_{page:02d}", "/historical/markets", keep=keep_season, **q)
        for m in d["markets"]:
            out.setdefault(m["ticker"].split("-")[1], []).append(m)
        cursor, page = d.get("cursor"), page + 1
        if not cursor or d.get("done"):
            return out


def mid_before(candles: dict, ts: float):
    best = None
    for c in candles.get("candlesticks", []):
        if c["end_period_ts"] > ts:
            break
        bid, ask = (c.get("yes_bid") or {}).get("close"), (c.get("yes_ask") or {}).get("close")
        if bid is None or ask is None:
            continue
        bid, ask = float(bid), float(ask)
        if 0 < bid <= ask < 1:
            best = (bid + ask) / 2
    return best


def candles(p: Puller, ticker: str, start: int, end: int) -> dict:
    return p.get(f"candles_{ticker}", f"/historical/markets/{ticker}/candlesticks",
                 start_ts=start, end_ts=end, period_interval=1)


def one_game(p: Puller, key: str, lists: dict) -> None:
    mil = p.get(f"milestone_{key}", "/milestones", limit=2, related_event_ticker=f"KXNBAGAME-{key}")
    ms = [m for m in mil.get("milestones", []) if m.get("type") == "basketball_game"]
    if not ms:
        return
    start = int(datetime.fromisoformat(ms[0]["start_date"].replace("Z", "+00:00")).timestamp())
    p.get(f"stats_{key}", f"/live_data/milestone/{ms[0]['id']}/game_stats")
    lo, hi = start - 3600, start + 4 * 3600
    home = key[-3:]
    win = candles(p, f"KXNBAGAME-{key}-{home}", lo, hi)
    totals = lists["KXNBATOTAL"].get(key, [])
    if not totals:
        return
    mid_k = median(m["floor_strike"] for m in totals)
    tot = min(totals, key=lambda m: (abs(m["floor_strike"] - mid_k), m["ticker"]))
    tc = candles(p, tot["ticker"], lo, hi)
    pw, pt = mid_before(win, start), mid_before(tc, start)
    if pw is None:
        return
    margin = NormalDist().inv_cdf(min(max(pw, 0.02), 0.98)) * SD_MARGIN
    total = tot["floor_strike"] + SD_TOTAL * NormalDist().inv_cdf(min(max(pt, 0.02), 0.98)) if pt else mid_k

    def home_line(m):
        team = re.sub(r"\d+$", "", m["ticker"].split("-")[2])
        return m["floor_strike"] if team == home else -m["floor_strike"]

    sp = lists["KXNBA1HSPREAD"].get(key, [])
    if sp:
        m = min(sp, key=lambda m: (abs(home_line(m) - margin / 2), m["ticker"]))
        candles(p, m["ticker"], lo, hi)
    ht = lists["KXNBA1HTOTAL"].get(key, [])
    if ht:
        m = min(ht, key=lambda m: (abs(m["floor_strike"] - total / 2), m["ticker"]))
        candles(p, m["ticker"], lo, hi)


def main() -> None:
    p = Puller(Path(sys.argv[1]))
    lists = {s: listing(p, s) for s in ("KXNBA1HSPREAD", "KXNBA1HTOTAL", "KXNBATOTAL")}
    frame = sorted(set(lists["KXNBA1HSPREAD"]) & set(lists["KXNBA1HTOTAL"]) & set(lists["KXNBATOTAL"]))
    sample = random.Random(SEED).sample(frame, min(N_GAMES, len(frame)))
    safe_out(p.root / "sample.json").write_text(json.dumps({"frame": len(frame), "seed": SEED, "keys": sample}))
    print(f"frame {len(frame)} games, sample {len(sample)}, calls so far {p.calls}", flush=True)
    for i, key in enumerate(sample):
        one_game(p, key, lists)
        if i % 20 == 0:
            print(f"{i + 1}/{len(sample)} calls {p.calls}", flush=True)
    print(f"done calls {p.calls}")


if __name__ == "__main__":
    main()
