"""W172.1 pull: market lists, then each sampled market's public prints. Resumable; raw responses stay in cache/ (not in git).

usage: pull.py            (stops at CALL_CAP calls in total, counted across restarts)
"""
import json
import math
import random
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "market_calibration"), str(HERE.parent)]
from _fence import safe_out  # noqa: E402
from seal import sealed  # noqa: E402

B = "https://api.elections.kalshi.com/trade-api/v2"
CACHE = HERE / "cache"
CALL_CAP = 2900
GAP = 1.2
FIT_FROM, JUDGE_FROM, JUDGE_TO = "2026-09-01", "2026-11-06", "2026-12-22"
SINCE_TS = int(datetime(2026, 9, 1, tzinfo=timezone.utc).timestamp())
CUT = int(datetime(2026, 11, 2, tzinfo=timezone.utc).timestamp())  # /historical/cutoff trades_created_ts
WINNERS = {f"KX{s}GAME" for s in ("NBA", "NFL", "NHL", "MLB")}
SERIES = ("KXNBAGAME KXNBATOTAL KXNBATEAMTOTAL KXNBAPTS KXNBAREB KXNBA3PT KXNFLGAME KXNFLTOTAL KXNFLTEAMTOTAL KXNFLTD "
          "KXNHLGAME KXNHLTOTAL KXNHLTEAMTOTAL KXNHLGOAL KXMLBGAME KXMLBTOTAL KXMLBTEAMTOTAL KXMLBHIT").split()
MONTHS = {m: i + 1 for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split())}


def quota(series, split):
    sport = series[2:5]
    if sport == "MLB":
        return 0 if split == "judge" else (8 if series in WINNERS else 15)
    if series in WINNERS:
        return 20 if split == "judge" else 10
    return (55 if sport == "NFL" else 65) if split == "judge" else 30


class Client:
    def __init__(self):
        self.f = CACHE / "calls.txt"
        self.n = int(self.f.read_text()) if self.f.exists() else 40  # 40 = probe calls made before this script
        self.gap, self.slow_until, self.last = GAP, 0.0, 0.0
        self.on_200 = lambda: None

    def get(self, path, params):
        url = B + path + "?" + urllib.parse.urlencode(params)
        for a in range(8):
            if self.n >= CALL_CAP:
                raise SystemExit("call cap reached")
            gap = self.gap * (2 if time.time() < self.slow_until else 1)
            time.sleep(max(0.0, self.last + gap - time.time()))
            self.last = time.time()
            self.n += 1
            safe_out(self.f).write_text(str(self.n))
            if self.n % 200 == 0:
                self.on_200()
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
                return json.load(urllib.request.urlopen(req, timeout=60))
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    time.sleep(5)
                    self.slow_until = time.time() + 60
                    continue
                if e.code < 500:
                    raise
            except (urllib.error.URLError, TimeoutError, OSError):
                pass
            time.sleep(2 + 2 * a)
        raise RuntimeError(f"gave up on {url}")


def ts(s):
    s = s.replace("Z", "+00:00")
    s = re.sub(r"\.(\d+)", lambda m: "." + m.group(1)[:6].ljust(6, "0"), s)
    return datetime.fromisoformat(s).timestamp()


def et_date(epoch):
    """Eastern calendar date (EDT until 2026-11-01 06:00Z, EST after)."""
    off = 4 if epoch < datetime(2026, 11, 1, 6, tzinfo=timezone.utc).timestamp() else 5
    return (datetime.fromtimestamp(epoch, timezone.utc) - timedelta(hours=off)).strftime("%Y-%m-%d")


def start_of(m, series):
    if series[2:5] != "MLB":
        return ts(m["expected_expiration_time"]) - 3 * 3600
    g = re.match(r"(\d\d)([A-Z]{3})(\d\d)(\d\d)(\d\d)", m["event_ticker"].split("-")[1])
    y, mon, d, hh, mm = g.groups()
    local = datetime(2000 + int(y), MONTHS[mon], int(d), int(hh), int(mm), tzinfo=timezone.utc)
    off = 4 if (local + timedelta(hours=4)) < datetime(2026, 11, 1, 6, tzinfo=timezone.utc) else 5
    return (local + timedelta(hours=off)).timestamp()


def list_series(cl, series):
    f = CACHE / f"markets_{series}.json"
    if f.exists():
        return json.loads(f.read_text())
    keep = ("ticker", "event_ticker", "result", "settlement_value_dollars", "expected_expiration_time",
            "volume_fp", "open_time", "close_time")
    out = {}
    for path, params in (("/markets", {"series_ticker": series, "status": "settled", "limit": 1000, "min_close_ts": SINCE_TS}),
                         ("/historical/markets", {"series_ticker": series, "limit": 1000})):
        cur = ""
        while True:
            d = cl.get(path, {**params, **({"cursor": cur} if cur else {})})
            rows = d.get("markets") or []
            for m in rows:
                if m["ticker"] not in out:
                    out[m["ticker"]] = {k: m.get(k) for k in keep}
            cur = d.get("cursor") or ""
            if not cur or not rows or (path.startswith("/hist") and max(m["close_time"] for m in rows) < "2026-09-01"):
                break
    safe_out(f).write_text(json.dumps(list(out.values())))
    return list(out.values())


def frame(markets, series):
    """{split: {game: {"start", "mk": [market]}}} for games with any traded volume."""
    ev = defaultdict(list)
    for m in markets:
        if float(m.get("volume_fp") or 0) > 0 and m.get("expected_expiration_time") and m.get("result") in ("yes", "no", "scalar"):
            ev[m["event_ticker"]].append(m)
    out = {"fit": {}, "judge": {}}
    for e, ms in sorted(ev.items()):
        start = min(start_of(m, series) for m in ms)
        day = et_date(start)
        if not FIT_FROM <= day <= JUDGE_TO or sealed(series, datetime.fromtimestamp(start, timezone.utc)):
            continue
        out["fit" if day < JUDGE_FROM else "judge"][e] = {"start": start, "day": day, "mk": sorted(ms, key=lambda m: m["ticker"])}
    return out


def units(frames):
    """Sampled (series, split, event), ordered by the fraction of its quota already filled."""
    out = []
    for s in SERIES:
        for split in ("fit", "judge"):
            games = list(frames[s][split])
            random.Random(f"172|{s}|{split}").shuffle(games)
            q = quota(s, split)
            out += [((i + 0.5) / min(q, len(games)), s, split, e) for i, e in enumerate(games[:q])]
    return [u[1:] for u in sorted(out)]


def draw_market(series, game):
    ms = game["mk"]
    vols = [float(m["volume_fp"]) for m in ms]
    rng = random.Random(f"172|{series}|{ms[0]['event_ticker']}")
    m = rng.choices(ms, weights=vols)[0]
    return m, sum(vols) / float(m["volume_fp"]), rng


def window(cl, ticker, lo, hi, cap):
    """Prints with lo <= t < hi. Returns (prints, complete); at most `cap` pages per endpoint."""
    got, complete = [], True
    parts = [("/historical/trades", lo, min(hi, CUT)), ("/markets/trades", max(lo, CUT), hi)]
    for path, a, b in parts:
        if b <= a:
            continue
        cur, pages = "", 0
        while True:
            d = cl.get(path, {"ticker": ticker, "limit": 1000, "min_ts": a, "max_ts": b - 1, **({"cursor": cur} if cur else {})})
            rows = d.get("trades") or []
            got += rows
            pages += 1
            cur = d.get("cursor") or ""
            if not cur or not rows:
                break
            if pages >= cap:
                complete = False
                break
    return got, complete


def block(cl, ticker, lo, hi, cap, rng, depth=0):
    """[(weight, prints)] for one window; a window over its page cap is re-cut into ten and two are drawn."""
    rows, complete = window(cl, ticker, lo, hi, cap)
    if complete:
        return [(1.0, rows)]
    if depth >= 2 or hi - lo < 10:
        return [(1.0, rows)]  # truncated; needs thousands of prints inside a few seconds
    step = max(1, math.ceil((hi - lo) / 10))
    cuts = [(a, min(a + step, hi)) for a in range(lo, hi, step)]
    out = []
    for a, b in rng.sample(cuts, 2):
        out += [(w * len(cuts) / 2, r) for w, r in block(cl, ticker, a, b, cap, rng, depth + 1)]
    return out


def slices(cl, ticker, lo, hi, size, k, cap, rng):
    if hi <= lo:
        return []
    cuts = [(a, min(a + size, hi)) for a in range(lo, hi, size)]
    pick = rng.sample(cuts, min(k, len(cuts)))
    out = []
    for a, b in pick:
        out += [(w * len(cuts) / len(pick), r) for w, r in block(cl, ticker, a, b, cap, rng)]
    return out


def trades_of(cl, series, game, m, rng):
    o, c = int(ts(m["open_time"])), int(ts(m["close_time"])) + 2
    s = int(game["start"])
    if series not in WINNERS and float(m["volume_fp"]) <= 1_000_000:
        rows, complete = window(cl, m["ticker"], o, c, 5)
        if complete:
            return [(1.0, rows)], "whole"
    out = slices(cl, m["ticker"], max(o, s), c, 300, 5, 3, rng)
    a, b = max(o, s - 3 * 3600), min(s, c)
    if b > a:
        out += block(cl, m["ticker"], a, b, 4, rng)
    out += slices(cl, m["ticker"], max(o, s - 6 * 3600), min(s - 3 * 3600, c), 1800, 1, 2, rng)
    out += slices(cl, m["ticker"], max(o, s - 24 * 3600), min(s - 6 * 3600, c), 3600, 1, 2, rng)
    out += slices(cl, m["ticker"], o, min(s - 24 * 3600, c), 6 * 3600, 1, 2, rng)
    return out, "sliced"


def main():
    CACHE.mkdir(exist_ok=True)
    cl = Client()
    frames = {}
    for s in SERIES:
        frames[s] = frame(list_series(cl, s), s)
        print(s, "frame games fit/judge", len(frames[s]["fit"]), len(frames[s]["judge"]), "calls", cl.n, flush=True)
    todo = units(frames)
    meta = {s: {sp: {"games": len(frames[s][sp]), "days": len({g["day"] for g in frames[s][sp].values()})}
                for sp in ("fit", "judge")} for s in SERIES}
    safe_out(CACHE / "frame.json").write_text(json.dumps(meta))
    out = CACHE / "trades.jsonl"
    done, games, prints = set(), Counter(), Counter()
    if out.exists():
        for line in out.open():
            r = json.loads(line)
            done.add((r["series"], r["event"]))
            games[(r["series"], r["split"])] += 1
            prints[r["series"]] += sum(len(p) for _, p in r["blocks"])

    def report():
        print(f"--- calls {cl.n}: family fit_games judge_games prints", flush=True)
        for s in SERIES:
            print(f"    {s:16s} {games[(s, 'fit')]:3d} {games[(s, 'judge')]:3d} {prints[s]}", flush=True)

    cl.on_200 = report
    print("units", len(todo), "done", len(done), flush=True)
    with out.open("a") as fh:
        for series, split, event in todo:
            if (series, event) in done:
                continue
            game = frames[series][split][event]
            m, vw, rng = draw_market(series, game)
            got, how = trades_of(cl, series, game, m, rng)
            rec = {"series": series, "split": split, "event": event, "ticker": m["ticker"], "day": game["day"],
                   "start": game["start"], "vw": vw, "how": how, "result": m["result"],
                   "sv": m.get("settlement_value_dollars"), "volume": float(m["volume_fp"]),
                   "blocks": [[w, [[t["trade_id"], t["created_time"], t["yes_price_dollars"], t["count_fp"],
                                    t["taker_side"], bool(t.get("is_block_trade"))] for t in rows]] for w, rows in got]}
            fh.write(json.dumps(rec) + "\n")
            fh.flush()
            games[(series, split)] += 1
            prints[series] += sum(len(r) for _, r in got)
    report()
    print("all units done, calls", cl.n)


if __name__ == "__main__":
    main()
