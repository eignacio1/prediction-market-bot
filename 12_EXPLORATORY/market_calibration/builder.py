"""W170.1 step 1: one row per (settled market, horizon) with the archived book before start and the settled outcome.

usage: builder.py <PRICE_ARCHIVE dir>   (public Kalshi responses are cached in cache/ here, gitignored)
Writes rows.parquet and build_counts.json next to this file. EXPLORATORY.
Start time = Kalshi public milestone `start_date` (the H-MEAS-1 / H-EDGE-5 rule; `occurrence_datetime` is about game END).
"""
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent), str(HERE.parent.parent / "src")]
from _fence import safe_out  # noqa: E402
from prediction_market_bot.io_jsonl import iter_jsonl, jsonl_files  # noqa: E402
from prediction_market_bot.pregame_shadow.kalshi_results import classify  # noqa: E402
from seal import FIRST_DAY, classify_series, sealed  # noqa: E402

B = "https://api.elections.kalshi.com/trade-api/v2"
HORIZONS = {"24h": 24 * 3600, "6h": 6 * 3600, "2h": 2 * 3600, "30m": 1800}
MAX_STALE_S = 3600  # the quote used is the last one at or before start - h, and no older than this
MILESTONE_TYPES = {"basketball_game", "football_game", "hockey_game", "hockey_match", "baseball_game"}
SERIES = (
    [f"KXNBA{s}" for s in "2D 3D 3PT AST GAME PRA PTS REB SPREAD STL TEAMTOTAL TOTAL".split()]
    + [f"KXNFL{s}" for s in "GAME PASSATT PASSCOMP PASSTDS PASSYDS REC RECYDS RRYDS RSHATT RSHYDS SPREAD TD TEAMTOTAL TOTAL".split()]
    + [f"KXNHL{s}" for s in "AST GAME GOAL SPREAD TEAMTOTAL TOTAL".split()]
    + [f"KXMLB{s}" for s in "F3 F5 F5SPREAD F5TOTAL F7 GAME HIT SPREAD TEAMTOTAL TOTAL".split()]
)


def ts(s: str) -> float:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def get(path: str) -> dict:
    for a in range(8):
        try:
            req = urllib.request.Request(B + path, headers={"User-Agent": "research-client"})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429 and e.code < 500:
                raise
        except (urllib.error.URLError, TimeoutError, OSError):
            pass
        time.sleep(1 + 2 * a)
    raise RuntimeError(f"gave up on {path}")  # never a silent partial set


def pages(path: str, params: dict, key: str):
    cur = ""
    while True:
        d = get(path + "?" + urllib.parse.urlencode({**params, **({"cursor": cur} if cur else {})}))
        time.sleep(0.12)
        rows = d.get(key) or []
        yield rows
        cur = d.get("cursor") or ""
        if not cur or not rows:
            return


def suffix(event_ticker: str) -> str:
    return event_ticker.split("-")[1] if "-" in event_ticker else ""


def fetch_starts(cache: Path) -> dict:
    """{(sport, game suffix): start epoch} from milestones; a suffix with two different starts is dropped."""
    f = safe_out(cache / "milestones.json")
    if f.exists():
        raw = json.loads(f.read_text())
    else:
        raw = {}
        for page in pages("/milestones", {"minimum_start_date": "2026-09-28T00:00:00Z",
                                          "maximum_start_date": "2026-12-24T00:00:00Z", "limit": 500}, "milestones"):
            for m in page:
                if m.get("type") in MILESTONE_TYPES:
                    for e in (m.get("related_event_tickers") or []) + (m.get("primary_event_tickers") or []):
                        raw[e] = m["start_date"]
        f.write_text(json.dumps(raw))
    out, bad = {}, set()
    for ev, s in raw.items():
        sp = re.match(r"KX(NFL|NBA|NHL|MLB)", ev)
        if not sp or not suffix(ev):
            continue
        k = (sp.group(1), suffix(ev))
        if k in out and abs(out[k] - ts(s)) > 3600:
            bad.add(k)
        out[k] = ts(s)
    return {k: v for k, v in out.items() if k not in bad}


def fetch_markets(series: str, starts: dict, cache: Path, counts: Counter) -> list:
    """Settled, unsealed, started-in-window markets of one series. A sealed market's result is never kept."""
    f = safe_out(cache / f"markets_{series}.json")
    if f.exists():
        kept, c = json.loads(f.read_text())
        counts.update(c)
        return kept
    sport, kind = classify_series(series)
    first = FIRST_DAY[sport]
    params = {"series_ticker": series, "status": "settled", "limit": 1000, "min_close_ts": int(first.timestamp())}
    if sealed(series, datetime(2027, 1, 1, tzinfo=timezone.utc)):  # ask the venue for pre-seal closes only
        params["max_close_ts"] = int(datetime(2026, 12, 14, 12, tzinfo=timezone.utc).timestamp())
    kept, c, seen = [], Counter(), set()

    def take(m):
        if m["ticker"] in seen:
            return
        seen.add(m["ticker"])
        start = starts.get((sport, suffix(m.get("event_ticker", ""))))
        if start is None:
            c[f"{series}|no_start"] += 1
            return
        when = datetime.fromtimestamp(start, timezone.utc)
        if when < first:
            return
        if sealed(series, when):
            c[f"{series}|sealed"] += 1
            return
        y = classify(m)
        if y is None:
            c[f"{series}|not_yes_no"] += 1
            return
        kept.append({"ticker": m["ticker"], "series": series, "sport": sport, "kind": kind,
                     "game": sport + "-" + suffix(m["event_ticker"]), "start": start, "y": y})

    for page in pages("/markets", params, "markets"):
        for m in page:
            take(m)
    if sport == "MLB":  # settled before the live/historical cutoff (2026-11-02)
        for page in pages("/historical/markets", {"series_ticker": series, "limit": 1000}, "markets"):
            for m in page:
                take(m)
            if page and all(m.get("close_time", "") < "2026-09-29" for m in page):
                break
    c[f"{series}|kept"] = len(kept)
    f.write_text(json.dumps([kept, c]))
    counts.update(c)
    return kept


def main(archive: str) -> None:
    import pyarrow as pa
    import pyarrow.parquet as pq

    cache = safe_out(HERE / "cache" / "milestones.json").parent
    counts: Counter = Counter()
    starts = fetch_starts(cache)
    print("milestone games", len(starts), flush=True)
    markets = {}
    for s in SERIES:
        for m in fetch_markets(s, starts, cache, counts):
            markets[m["ticker"]] = m
        print(s, counts.get(f"{s}|kept", 0), flush=True)

    best: dict = {}  # (ticker, horizon) -> (run epoch, bid, ask)
    files = [p for p in jsonl_files(archive, "prices_*.jsonl*") if re.search(r"prices_2026-(1[012])-", str(p))]
    run_cache: dict = {}
    for path in files:  # one day at a time, one line at a time
        for r in iter_jsonl(path):
            m = markets.get(r.get("ticker"))
            if m is None or r.get("status") != "active":
                continue
            run = r["run_ts"]
            t = run_cache.get(run) or run_cache.setdefault(run, ts(run))
            lead = m["start"] - t
            if lead < HORIZONS["30m"] or lead > HORIZONS["24h"] + MAX_STALE_S:
                continue
            try:
                bid, ask = float(r["yes_bid"]), float(r["yes_ask"])
            except (KeyError, TypeError, ValueError):
                continue
            if not 0 < bid < ask < 1:
                continue
            for h, secs in HORIZONS.items():
                if secs <= lead <= secs + MAX_STALE_S:
                    k = (m["ticker"], h)
                    if k not in best or t > best[k][0]:
                        best[k] = (t, bid, ask)
        print(os.path.basename(str(path)), len(best), flush=True)

    rows = []
    for (tk, h), (t, bid, ask) in sorted(best.items()):
        m = markets[tk]
        rows.append({"ticker": tk, "series": m["series"], "sport": m["sport"], "family": m["kind"], "game": m["game"],
                     "start_ts": datetime.fromtimestamp(m["start"], timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                     "horizon": h, "mid": round((bid + ask) / 2, 4), "spread": round(ask - bid, 4),
                     "stale_s": int(m["start"] - HORIZONS[h] - t), "y": int(m["y"])})
    pq.write_table(pa.Table.from_pylist(rows), safe_out(HERE / "rows.parquet"), compression="zstd")
    quoted = {tk for tk, _ in best}
    counts["all|markets_settled_kept"] = len(markets)
    counts["all|markets_with_a_quote"] = len(quoted)
    counts["all|rows"] = len(rows)
    counts["all|archive_days"] = len(files)
    safe_out(HERE / "build_counts.json").write_text(json.dumps(dict(sorted(counts.items())), indent=1))
    print("rows", len(rows), "markets", len(markets), "quoted", len(quoted))


if __name__ == "__main__":
    main(sys.argv[1])
