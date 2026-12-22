"""W170.4 DESK-MOVE: where does a line move continue (follow) and where does it reverse (fade)? Paired against RIDE.

Opportunity: an archived pre-game snapshot where the mid moved >= k ticks since the reference snapshot about w earlier.
One per (ticker, k, w, hours-to-start bucket): the FIRST that qualifies. Baseline RIDE = buy the favourite side of that
snapshot; candidates follow (buy the side the mid moved to), fade (the other side), no_bet. All taker at the far touch,
exact fee, held to settlement, through research_desk.replay (value / Acc / summarise). Sealed games never enter.
Theoretical replay on top-of-book quotes with no size: NOT execution evidence (GG-527). EXPLORATORY.

  python3 12_EXPLORATORY/line_moves/line_moves.py --archive <dir> --starts <dir ...> --outcomes <y.json> --out line_moves/out/<run>   (--out: inside 12_EXPLORATORY; do not commit it)
"""
from __future__ import annotations

import argparse
import bisect
import json
import random
import re
import sys
import glob
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "12_EXPLORATORY"))

from _fence import safe_out  # noqa: E402
from prediction_market_bot.io_jsonl import jsonl_files, open_jsonl  # noqa: E402
from prediction_market_bot.research_desk import replay as rp  # noqa: E402

K_TICKS = (2, 4, 8)
# name -> (min, max) age in seconds of the reference snapshot; the newest one inside the range is used.
# The archive cadence is ~20 min, so "15m" is really the previous snapshot (12 to 25 min old).
WINDOWS = {"15m": (12 * 60, 25 * 60), "1h": (50 * 60, 75 * 60), "6h": (330 * 60, 390 * 60)}
HOURS = (("h0_2", 0.0, 2.0), ("h2_6", 2.0, 6.0), ("h6_24", 6.0, 24.0), ("h24_plus", 24.0, 1e9))
FAMILY_TYPE = {"GAME": "MONEYLINE", "SPREAD": "SPREAD", "TOTAL": "GAME_TOTAL", "TEAMTOTAL": "TEAM_TOTAL"}
SPORTS = ("MLB", "NFL", "NBA", "NHL")
MLB_EVENT = re.compile(r"^(\d{2}[A-Z]{3}\d{2})(\d{4})")


def sport_of(series: str) -> str:
    return next(s for s in SPORTS if series.startswith("KX" + s))


def market_type_of(series: str) -> str:
    sp = sport_of(series)
    rest = series[2 + len(sp):]
    name = FAMILY_TYPE.get(rest, rest)
    if sp == "NHL" and rest == "SPREAD":
        name = "PUCK_LINE"
    return "%s_%s" % (sp, name)


def game_key(series: str, event: str) -> str:
    return sport_of(series) + ":" + (event.split("-", 1)[1] if "-" in event else event)


def _iso(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def load_starts(dirs) -> dict:
    """game key -> start (UTC), from the start_time_utc of settled shadow rows. Only the start time is taken from them."""
    out = {}
    for d in dirs:
        for p in glob.glob(str(Path(d) / "**" / "*.jsonl"), recursive=True):
            with open(p) as fh:
                for line in fh:
                    if '"start_time_utc"' not in line:
                        continue
                    r = json.loads(line)
                    t, st = r.get("market_ticker"), r.get("start_time_utc")
                    if not t or not st or not t.startswith(tuple("KX" + s for s in SPORTS)):
                        continue
                    ev = r.get("event_ticker") or t.rsplit("-", 1)[0]
                    out[game_key(t.split("-")[0], ev)] = _iso(st)
    return out


def start_of(series: str, event: str, starts: dict):
    """MLB event tickers carry first pitch in Eastern time (26AUG012310 = 23:10 EDT; EDT for the whole archived span).
    Other sports: the logged start of the same game; None when no row of that game was logged."""
    key = game_key(series, event)
    if sport_of(series) == "MLB":
        m = MLB_EVENT.match(key.split(":", 1)[1])
        if m:
            local = datetime.strptime(m.group(1) + m.group(2), "%y%b%d%H%M")
            t = local.replace(tzinfo=timezone(timedelta(hours=-4))).astimezone(timezone.utc)
            return min(t, starts.get(key, t))   # the earlier of the two: never read a snapshot taken after first pitch
    return starts.get(key)


def eligible_start(row: dict, starts: dict):
    """The game's start if it is known and outside every seal, else None."""
    series = row["series_ticker"]
    start = start_of(series, row["event_ticker"], starts)
    if start is None or not rp.unsealed(None, market_type_of(series), start):
        return None
    return start


def archive_rows(archive_dir: str):
    for p in jsonl_files(archive_dir, "prices_????-??-??.jsonl"):
        with open_jsonl(p) as fh:
            for line in fh:
                try:
                    yield json.loads(line)
                except ValueError:
                    continue


def load_quotes(archive_dir: str, series: str, starts: dict, y: dict) -> dict:
    """ticker -> (start, event, [(ts, yb, ya), ...]) for one series: pre-game, two-sided, uncrossed, settled, unsealed."""
    out: dict = {}
    seen_start: dict = {}
    for p in jsonl_files(archive_dir, "prices_????-??-??.jsonl"):
        with open_jsonl(p) as fh:
            needle = '"%s"' % series
            for line in fh:
                if needle not in line:
                    continue
                r = json.loads(line)
                t = r.get("ticker")
                if r.get("series_ticker") != series or t not in y:
                    continue
                ev = r["event_ticker"]
                if ev not in seen_start:
                    seen_start[ev] = eligible_start(r, starts)
                start = seen_start[ev]
                if start is None:
                    continue
                try:
                    yb, ya = float(r["yes_bid"]), float(r["yes_ask"])
                except (KeyError, TypeError, ValueError):
                    continue
                if not 0.0 < yb < ya < 1.0:
                    continue
                ts = _iso(r["run_ts"]).timestamp()
                if ts >= start.timestamp():
                    continue
                out.setdefault(t, (start, ev, []))[2].append((ts, yb, ya))
    for _, _, q in out.values():
        q.sort()
    if series.endswith("GAME"):      # the two moneyline tickers of a game mirror each other: keep one
        keep: dict = {}
        for t in sorted(out):
            keep.setdefault(out[t][1], t)
        out = {t: out[t] for t in keep.values()}
    return out


def bucket_of(hours: float) -> str:
    return next(n for n, lo, hi in HOURS if lo <= hours < hi)


def moves_of(quotes: list, start_ts: float):
    """Yield (k, window, bucket, ts, yb, ya, move): the first qualifying snapshot per (k, window, bucket).
    Uses only snapshots at or before ts."""
    stamps = [q[0] for q in quotes]
    done = set()
    for i, (ts, yb, ya) in enumerate(quotes):
        bucket = bucket_of((start_ts - ts) / 3600.0)
        for w, (lo, hi) in WINDOWS.items():
            j = bisect.bisect_right(stamps, ts - lo, 0, i) - 1
            if j < 0 or ts - stamps[j] > hi:
                continue
            move = (yb + ya) / 2.0 - (quotes[j][1] + quotes[j][2]) / 2.0
            for k in K_TICKS:
                if abs(move) >= k * 0.01 - 1e-9 and (k, w, bucket) not in done:
                    done.add((k, w, bucket))
                    yield k, w, bucket, ts, yb, ya, move


def sides(yb: float, ya: float, move: float) -> dict:
    ride = "yes" if (yb + ya) / 2.0 >= 0.5 else "no"
    follow = "yes" if move > 0 else "no"
    return {"ride": ride, "follow": follow, "fade": "no" if follow == "yes" else "yes", "no_bet": None}


def add_series(acc: rp.Acc, meta: dict, series: str, quotes: dict, y: dict, max_spread: float = 1.0) -> None:
    sport, mtype = sport_of(series), market_type_of(series)
    for ticker, (start, event, q) in quotes.items():
        for k, w, bucket, ts, yb, ya, move in moves_of(q, start.timestamp()):
            if ya - yb > max_spread + 1e-9:
                continue
            o = {"ticker": ticker, "series": series, "ts": ts, "yb": yb, "ya": ya, "p_yes": None, "y": y[ticker],
                 "game": game_key(series, event), "family": series, "arm": "MOVE", "market_type": mtype, "start": start}
            s = sides(yb, ya, move)

            def net(side):
                return (0.0, 0.0) if side is None else rp.value(rp.taker, {**o, "side": side}, None, lambda _s: False)

            base = net(s["ride"])
            cell = "%s|k%d|%s|%s" % (series, k, w, bucket)
            m = meta.setdefault(cell, {"spread": [], "with_fav": 0, "n": 0, "base": defaultdict(lambda: [0, 0.0])})
            m["spread"].append(ya - yb)
            m["n"] += 1
            m["with_fav"] += s["follow"] == s["ride"]
            g = m["base"][o["game"]]
            g[0] += 1
            g[1] += base[0]
            for name in ("follow", "fade", "no_bet"):
                v = net(s[name])
                for c in (cell, "ALL|k%d|%s|%s" % (k, w, bucket), "ALL|k%d|%s|all_hours" % (k, w)):
                    acc.add((name, c), o["game"], v, base)
                    if s[name] is not None:
                        acc.took((name, c))


def own_net_interval(acc: rp.Acc, meta: dict, row: dict):
    """The candidate's OWN net per contract (not the difference) with a game-clustered 95% interval: beating RIDE is not profit."""
    c = acc.cells[(row["candidate"], row["cell"])]
    base = meta[row["cell"]]["base"]
    by = {g: [(v[1] + base[g][1]) / v[0]] * v[0] for g, v in c["g"].items()}
    if len(by) < rp.MIN_GAMES:
        return None
    mean, lo, hi = rp.cluster_bootstrap(by)
    return [round(mean, 4), round(lo, 4), round(hi, 4)]


_BOOT: dict = {}


def fast_bootstrap(by: dict, b: int = 2000, seed: int = 20261002, alpha: float = 0.05):
    """quant.inference.cluster_bootstrap with each game's (sum, n) computed once: same draws, same numbers, far less time."""
    pre = tuple((sum(v), len(v)) for v in by.values())
    key = (pre, b, seed, alpha)
    if key not in _BOOT:
        draw, size = random.Random(seed).randrange, len(pre)
        means = []
        for _ in range(b):
            s = n = 0.0
            for _ in range(size):
                c = pre[draw(size)]
                s += c[0]; n += c[1]
            means.append(s / n)
        means.sort()
        _BOOT[key] = (sum(c[0] for c in pre) / sum(c[1] for c in pre), means[int(alpha / 2 * b)], means[int((1 - alpha / 2) * b) - 1])
    return _BOOT[key]


def run(archive: str, start_dirs, y: dict, max_spread: float = 1.0):
    starts = load_starts(start_dirs)
    acc, meta, cover = rp.Acc(), {}, {}
    for series in sorted({t.split("-")[0] for t in y}):
        quotes = load_quotes(archive, series, starts, y)
        cover[series] = {"tickers": len(quotes), "games": len({game_key(series, v[1]) for v in quotes.values()})}
        add_series(acc, meta, series, quotes, y, max_spread)
        print("series %s tickers %d" % (series, len(quotes)), file=sys.stderr, flush=True)
    rp.cluster_bootstrap = fast_bootstrap
    rows = rp.summarise(acc)
    for r in rows:
        if r["cell"] in meta:
            m = meta[r["cell"]]
            r["median_spread"] = round(median(m["spread"]), 4)
            r["follow_is_favourite"] = round(m["with_fav"] / m["n"], 3)
            r["own_net"] = own_net_interval(acc, meta, r)
    return rows, cover


def main(argv=None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--archive", required=True)
    ap.add_argument("--starts", nargs="+", required=True)
    ap.add_argument("--outcomes", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-spread", type=float, default=1.0, help="sensitivity: drop opportunities with a wider book")
    a = ap.parse_args(argv)
    rows, cover = run(a.archive, a.starts, json.loads(Path(a.outcomes).read_text()), a.max_spread)
    out = safe_out(Path(a.out) / "rows.json")  # --out must be inside 12_EXPLORATORY (fence)
    out.write_text(json.dumps({"label": rp.LABEL, "coverage": cover, "rows": rows}))
    tested = [r for r in rows if "bh_reject" in r.get("sure", {})]
    surv = [r for r in tested if r["survivor"]]
    print("rows %d tested %d survivors %d" % (len(rows), len(tested), len(surv)))
    for r in sorted(surv, key=lambda r: -r["sure"]["diff"]):
        print(r["candidate"], r["cell"], "n", r["n"], "g", r["games"], "diff", r["sure"]["diff"], r["sure"]["lo"], r["sure"]["hi"],
              "own", r.get("own_net"), "spread", r.get("median_spread"))


if __name__ == "__main__":
    main()
