#!/usr/bin/env python3
"""W124.4 dense capture: props from first listing, 5-min game snapshots near start, Kalshi trade prints forward.

Three modes, each a NEW cron line (no existing archive line is edited):

  props   NBA/NFL/NHL prop series, every open market dated today (ET), at the existing 20-min cadence. Run in hours the
          existing lines do not cover, so a prop is seen from its first listing (W123 H1 had no fit window).
  games   ML / spread / total / team total, only markets whose estimated start is within the next 3 h (5-min cadence;
          W123 H4 saw 19-30 min spacing).
  prints  Kalshi public trade prints (global /markets/trades feed), written forward (W123 H3 had prints only from 11-10).
          W127.4 cut: only the families H3 named (PRINT_SERIES) and only prints inside a market's 3 h pre-start window.

  history (W169.5) prints pulled AFTER the fact, per ticker, only for markets in our order streams and settled shadow /
          challenger rows: the venue keeps them (/markets/trades, and /historical/trades before its cutoff), so no cron has
          to watch the tape. A per-ticker coverage manifest makes "no print" a real "no". Not a cron mode.

Output: exp_output/PRICE_ARCHIVE_DENSE/<mode>/<UTC date>.jsonl.gz and exp_output/TRADE_PRINTS/<UTC date>.jsonl.gz.
Rows are appended as gzip members (readable by gzip.open / io_jsonl.open_jsonl). Every row carries event timestamps
(run_ts, plus occurrence_datetime / close_time / open_time for snapshots, created_time for prints).

KNOWN LIMIT: Kalshi's occurrence_datetime is the expected-expiration (about game END), not the start. Start is
estimated as occurrence_datetime minus a nominal per-sport duration (NBA 2.5 h, NHL 2.5 h, NFL 3.25 h). The raw
occurrence_datetime is stored on every row so a reader can re-derive any window. The estimate is +/- ~30 min.

Public, unauthenticated endpoints only. $0. No orders. --dry-run writes nothing and reports bytes/day and requests/min.
"""
from __future__ import annotations

import argparse
import glob
import gzip
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable, Iterable
from zoneinfo import ZoneInfo

BASE = "https://api.elections.kalshi.com/trade-api/v2"
ET = ZoneInfo("America/New_York")
PAUSE_S = 0.15                  # ~6.7 req/s ceiling inside one process; the gate budgets the real figure
MAX_PAGES = 40
MAX_PRINT_PAGES = 400           # global feed is ~280 trades/s; 5 min is ~85 pages of 1000
PRINT_OVERLAP_S = 60            # re-read this much so a late print is not missed; trade_id dedupe removes repeats
DEDUPE_KEEP = 200_000

PROP_SERIES = {
    "NBA": ["KXNBAPTS", "KXNBAREB", "KXNBAAST", "KXNBA3PT", "KXNBASTL", "KXNBAPRA", "KXNBA2D", "KXNBA3D"],
    "NHL": ["KXNHLGOAL", "KXNHLAST"],
    "NFL": ["KXNFLPASSYDS", "KXNFLRSHYDS", "KXNFLRECYDS", "KXNFLREC", "KXNFLTD", "KXNFLPASSTDS", "KXNFLPASSATT",
            "KXNFLPASSCOMP", "KXNFLRSHATT", "KXNFLRRYDS"],
}
GAME_SERIES = {
    "NBA": ["KXNBAGAME", "KXNBASPREAD", "KXNBATOTAL", "KXNBATEAMTOTAL"],
    "NHL": ["KXNHLGAME", "KXNHLSPREAD", "KXNHLTOTAL", "KXNHLTEAMTOTAL"],
    "NFL": ["KXNFLGAME", "KXNFLSPREAD", "KXNFLTOTAL", "KXNFLTEAMTOTAL"],
}
NOMINAL_DURATION_H = {"NBA": 2.5, "NHL": 2.5, "NFL": 3.25}
GAME_WINDOW_BEFORE_H = 3.0
GAME_WINDOW_AFTER_H = 0.25
# W127.4: prints were 91% of the W126.1 gate's 159.2 MB/day. Kept: the families the H3 RESULT names -- NBA player props and
# team totals (its "next test the data can support now"), NBA and NFL game moneylines (the news-latency base and NFL inactives).
# Dropped: NFL props, NHL everything, spreads, totals. H3 NHL goalie closed in W118.3.
PRINT_SERIES = frozenset(PROP_SERIES["NBA"] + ["KXNBAGAME", "KXNBATEAMTOTAL", "KXNFLGAME"])
PRINT_WINDOW_BEFORE_H = GAME_WINDOW_BEFORE_H            # same 3 h pre-start window as the 5-min game snapshots
PRINT_WINDOW_AFTER_H = GAME_WINDOW_AFTER_H
START_MAP_HORIZON_H = 4.5       # the start map holds markets starting within this many hours (window opens 3 h before start)
START_MAP_STALE_S = 1200        # relist at most every 20 min; a market listed after that and starting inside 4.5 h waits for the next relist

FIELDS = ("ticker", "event_ticker", "status", "yes_bid_dollars", "yes_ask_dollars", "no_bid_dollars", "no_ask_dollars",
          "last_price_dollars", "previous_price_dollars", "volume_fp", "volume_24h_fp", "open_interest_fp",
          "liquidity_dollars", "open_time", "close_time", "expiration_time", "occurrence_datetime")
_MON = {m: i for i, m in enumerate("JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(), 1)}
_DATE_TOKEN = re.compile(r"-(\d{2})([A-Z]{3})(\d{2})")

Fetch = Callable[[str, dict], dict]


# ---------------------------------------------------------------- helpers
def ticker_date(ticker: str):
    """Date encoded in a Kalshi sports ticker (e.g. KXNBAPTS-26NOV28...), or None."""
    m = _DATE_TOKEN.search(ticker or "")
    if not m or m.group(2) not in _MON:
        return None
    try:
        return datetime(2000 + int(m.group(1)), _MON[m.group(2)], int(m.group(3))).date()
    except ValueError:
        return None


def sport_of(series_or_ticker: str) -> str | None:
    for sp in ("NBA", "NFL", "NHL"):
        if series_or_ticker.startswith("KX" + sp):
            return sp
    return None


def parse_ts(s: Any):
    if not s:
        return None
    try:
        return datetime.fromisoformat(str(s).replace("Z", "+00:00"))
    except ValueError:
        return None


def est_start(market: dict, sport: str):
    occ = parse_ts(market.get("occurrence_datetime") or market.get("expected_expiration_time"))
    return occ - timedelta(hours=NOMINAL_DURATION_H[sport]) if occ else None


def in_game_window(market: dict, sport: str, now: datetime) -> bool:
    st = est_start(market, sport)
    return bool(st) and st - timedelta(hours=GAME_WINDOW_BEFORE_H) <= now <= st + timedelta(hours=GAME_WINDOW_AFTER_H)


def snapshot(market: dict, series: str, run_ts: str) -> dict:
    row = {"run_ts": run_ts, "series_ticker": series}
    row.update({k: market[k] for k in FIELDS if k in market})
    return row


class Http:
    """Counted, paced, retrying GET against the public API."""

    def __init__(self, pause: float = PAUSE_S, rps: float | None = None):
        self.pause, self.requests, self.started = pause, 0, time.time()
        self.gap, self._next, self._lock = (1.0 / rps if rps else 0.0), 0.0, threading.Lock()

    def _wait(self) -> None:
        """Shared request-rate ceiling across threads; counts the request."""
        with self._lock:
            self.requests += 1
            at = max(self._next, time.time())
            self._next = at + self.gap
        time.sleep(max(0.0, at - time.time()))

    def __call__(self, path: str, params: dict) -> dict:
        url = f"{BASE}{path}?{urllib.parse.urlencode(params)}"
        for attempt in range(4):
            self._wait()
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "pm-dense-capture"}),
                                            timeout=30) as r:
                    data = json.load(r)
                time.sleep(self.pause)
                return data
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
                if isinstance(e, urllib.error.HTTPError) and e.code not in (429, 500, 502, 503, 504):
                    raise
                time.sleep(max(self.pause, 0.5) * (2 ** attempt) + (2 if getattr(e, "code", 0) == 429 else 0))
        raise RuntimeError(f"GET {path} failed after retries")


def fetch_series(fetch: Fetch, series: str) -> list[dict]:
    out, cursor = [], None
    for _ in range(MAX_PAGES):
        params = {"series_ticker": series, "status": "open", "limit": 200}
        if cursor:
            params["cursor"] = cursor
        d = fetch("/markets", params)
        page = [m for m in d.get("markets") or [] if isinstance(m, dict)]
        out += page
        cursor = d.get("cursor") or None
        if not cursor or not page:
            break
    return out


class Sink:
    """Appends gzip members to <dir>/<UTC date>.jsonl.gz; in dry-run counts the compressed bytes instead."""

    def __init__(self, directory: Path, now: datetime, dry_run: bool):
        self.path = directory / f"{now:%Y-%m-%d}.jsonl.gz"
        self.dry_run, self.rows, self.bytes = dry_run, 0, 0

    def write(self, rows: Iterable[dict]) -> None:
        rows = list(rows)
        if not rows:
            return
        blob = gzip.compress(("\n".join(json.dumps(r, separators=(",", ":"), sort_keys=True) for r in rows) + "\n").encode())
        self.rows += len(rows)
        self.bytes += len(blob)
        if not self.dry_run:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.path, "ab") as f:
                f.write(blob)


# ---------------------------------------------------------------- modes
def run_props(fetch: Fetch, now: datetime, out: Path, dry_run: bool) -> dict:
    run_ts, today = now.strftime("%Y-%m-%dT%H:%M:%SZ"), now.astimezone(ET).date()
    sink, seen = Sink(out / "PRICE_ARCHIVE_DENSE" / "props", now, dry_run), 0
    for sport, series_list in PROP_SERIES.items():
        for series in series_list:
            ms = fetch_series(fetch, series)
            seen += len(ms)
            sink.write(snapshot(m, series, run_ts) for m in ms if ticker_date(m.get("ticker", "")) == today)
    return {"mode": "props", "markets_seen": seen, "rows": sink.rows, "gz_bytes": sink.bytes}


def run_games(fetch: Fetch, now: datetime, out: Path, dry_run: bool) -> dict:
    run_ts = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    sink, seen = Sink(out / "PRICE_ARCHIVE_DENSE" / "games", now, dry_run), 0
    for sport, series_list in GAME_SERIES.items():
        for series in series_list:
            ms = fetch_series(fetch, series)
            seen += len(ms)
            sink.write(snapshot(m, series, run_ts) for m in ms if in_game_window(m, sport, now))
    return {"mode": "games", "markets_seen": seen, "rows": sink.rows, "gz_bytes": sink.bytes}


def _load_state(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def series_of(ticker: str) -> str:
    return (ticker or "").split("-", 1)[0]


def build_start_map(fetch: Fetch, now: datetime) -> dict:
    """ticker -> estimated start (epoch s) for open markets in PRINT_SERIES that start within START_MAP_HORIZON_H."""
    lo = now - timedelta(hours=PRINT_WINDOW_AFTER_H + 0.25)
    hi = now + timedelta(hours=START_MAP_HORIZON_H)
    out: dict = {}
    for series in sorted(PRINT_SERIES):
        sport = sport_of(series)
        for m in fetch_series(fetch, series):
            st = est_start(m, sport)
            if st and lo <= st <= hi and m.get("ticker"):
                out[m["ticker"]] = int(st.timestamp())
    return out


def print_in_window(start_epoch: int | None, created_epoch: int) -> bool:
    return start_epoch is not None and (start_epoch - PRINT_WINDOW_BEFORE_H * 3600 <= created_epoch
                                        <= start_epoch + PRINT_WINDOW_AFTER_H * 3600)


def run_prints(fetch: Fetch, now: datetime, out: Path, dry_run: bool) -> dict:
    state_path = out / "TRADE_PRINTS" / "_state.json"
    state = _load_state(state_path)
    last_ts = int(state.get("last_ts") or (now.timestamp() - 300))
    min_ts = last_ts - PRINT_OVERLAP_S
    seen_ids = set(state.get("ids") or [])
    starts, starts_ts = state.get("starts"), float(state.get("starts_ts") or 0)
    if not isinstance(starts, dict) or now.timestamp() - starts_ts > START_MAP_STALE_S:
        starts, starts_ts = build_start_map(fetch, now), now.timestamp()
    sink, cursor, pages, scanned, kept, max_ts = Sink(out / "TRADE_PRINTS", now, dry_run), None, 0, 0, [], last_ts
    while pages < MAX_PRINT_PAGES:
        params = {"min_ts": min_ts, "max_ts": int(now.timestamp()), "limit": 1000}
        if cursor:
            params["cursor"] = cursor
        d = fetch("/markets/trades", params)
        pages += 1
        trades = [t for t in d.get("trades") or [] if isinstance(t, dict)]
        scanned += len(trades)
        for t in trades:
            ct = parse_ts(t.get("created_time"))
            if ct:
                max_ts = max(max_ts, int(ct.timestamp()))
            tk = t.get("ticker", "")
            if (ct and series_of(tk) in PRINT_SERIES and print_in_window(starts.get(tk), int(ct.timestamp()))
                    and t.get("trade_id") not in seen_ids):
                seen_ids.add(t.get("trade_id"))
                kept.append({"captured_ts": now.strftime("%Y-%m-%dT%H:%M:%SZ"), **t})
        cursor = d.get("cursor") or None
        if not cursor or not trades:
            break
    sink.write(kept)
    if not dry_run:
        state_path.parent.mkdir(parents=True, exist_ok=True)
        state_path.write_text(json.dumps({"last_ts": max_ts, "ids": sorted(i for i in seen_ids if i)[-DEDUPE_KEEP:],
                                          "starts": starts, "starts_ts": starts_ts}))
    return {"mode": "prints", "pages": pages, "trades_scanned": scanned, "rows": sink.rows, "gz_bytes": sink.bytes,
            "start_map": len(starts), "truncated": bool(pages >= MAX_PRINT_PAGES and cursor)}


# ---------------------------------------------------------------- history (W169.5): per-ticker pull after the fact
HISTORY_DIR = "history"                 # under TRADE_PRINTS; kept apart from the forward feed so it never marks the feed "alive"
COVERED = "_covered.jsonl"              # one line per ticker fully pulled: {ticker, from, to, prints} (epoch s)
HISTORY_LEAD_S, HISTORY_TAIL_S = 60, 360   # window mode: before the first decision / after the last (longest resting lifetime 300 s)
HISTORY_RPS = 8.0                       # under half the documented 20 req/s
HISTORY_MAX_PAGES = 400
HISTORY_FLUSH = 250                     # tickers buffered before prints, then their manifest lines, are written
HISTORICAL_LOOKBACK_S = 30 * 86400      # full mode: a market first decided within this of the cutoff may have listed before it
KEEP_PRINT = ("ticker", "trade_id", "created_time", "yes_price_dollars", "no_price_dollars", "count_fp", "taker_side")


def _epoch(s: Any):
    t = parse_ts(s)
    return int(t.timestamp()) if t else None


def want_from(ledgers: Iterable[Path], streams: Iterable[Path]) -> dict:
    """ticker -> [first decision ts, last decision ts] from shadow ledgers (market_ticker, ts_utc) and order streams
    (ticker, ts; skips are not orders)."""
    out: dict = {}
    for paths, tk_key, ts_key in ((ledgers, "market_ticker", "ts_utc"), (streams, "ticker", "ts")):
        for p in paths:
            if not Path(p).exists():
                continue
            with open(p) as fh:
                for line in fh:
                    if '"arm_skip"' in line:
                        continue
                    try:
                        r = json.loads(line)
                        tk, ts = r[tk_key], _epoch(r[ts_key])
                    except (ValueError, KeyError, TypeError):
                        continue
                    if tk and ts:
                        w = out.setdefault(tk, [ts, ts])
                        w[0], w[1] = min(w[0], ts), max(w[1], ts)
    return out


def read_covered(tape: Path) -> dict:
    out: dict = {}
    try:
        with open(tape / COVERED) as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                    out.setdefault(r["ticker"], []).append((float(r["from"]), float(r["to"])))
                except (ValueError, KeyError, TypeError):
                    continue
    except OSError:
        pass
    return out


def fetch_ticker(fetch: Fetch, ticker: str, lo: int | None, hi: int, cutoff: int, historical: bool, live: bool):
    """(prints, complete). ``lo`` None = from listing."""
    got: dict = {}
    for path, use in (("/historical/trades", historical), ("/markets/trades", live)):
        cursor = None
        for _ in range(HISTORY_MAX_PAGES if use else 0):
            params = {"ticker": ticker, "max_ts": hi, "limit": 1000}
            if lo is not None:
                params["min_ts"] = lo
            if cursor:
                params["cursor"] = cursor
            d = fetch(path, params)
            for t in d.get("trades") or []:
                got[t.get("trade_id")] = {k: t[k] for k in KEEP_PRINT if k in t}
            cursor = d.get("cursor") or None
            if not cursor or not d.get("trades"):
                break
        if use and cursor:
            return list(got.values()), False
    return list(got.values()), True


def run_history(fetch: Fetch, now: datetime, out: Path, want: dict, *, window: bool = True, max_seconds: float = 3000.0,
                threads: int = 4, dry_run: bool = False) -> dict:
    """Pull prints for every wanted ticker not yet covered. Resumable: stops at ``max_seconds`` and reports what is left."""
    tape = out / "TRADE_PRINTS"
    have = read_covered(tape)
    cutoff = _epoch(fetch("/historical/cutoff", {}).get("trades_created_ts")) or 0
    now_s = int(now.timestamp())
    todo = []
    for tk, (a, b) in sorted(want.items(), key=lambda kv: kv[1][0]):
        need_lo, need_hi = int(a - HISTORY_LEAD_S), int(min(b + HISTORY_TAIL_S, now_s))   # the manifest holds whole seconds
        if not any(f <= need_lo and t >= need_hi for f, t in have.get(tk, [])):
            todo.append((tk, need_lo, need_hi))

    def one(item):
        tk, lo, hi = item
        if time.time() - t0 > max_seconds:
            return None
        try:
            if window:
                rows, ok = fetch_ticker(fetch, tk, lo, hi, cutoff, historical=lo < cutoff, live=hi >= cutoff)
                return tk, lo, hi, rows, ok
            rows, ok = fetch_ticker(fetch, tk, None, now_s, cutoff, historical=lo < cutoff + HISTORICAL_LOOKBACK_S, live=True)
            return tk, 0, now_s, rows, ok
        except Exception:  # noqa: BLE001 -- one bad ticker stays uncovered (unknown), counted
            return tk, lo, hi, [], False

    days: dict = {}
    lines: list = []
    n = {"wanted": len(want), "already": len(want) - len(todo), "pulled": 0, "failed": 0, "prints": 0, "gz_bytes": 0}

    def flush():
        for day, rows in sorted(days.items()):
            sink = Sink(tape / HISTORY_DIR, parse_ts(day + "T00:00:00Z"), dry_run)
            sink.write(rows)
            n["gz_bytes"] += sink.bytes
        if lines and not dry_run:   # manifest last: a ticker is covered only once its prints are on disk
            tape.mkdir(parents=True, exist_ok=True)
            with open(tape / COVERED, "a") as fh:
                fh.write("".join(json.dumps(x) + "\n" for x in lines))
        days.clear()
        lines.clear()

    t0 = time.time()
    with ThreadPoolExecutor(max_workers=max(1, threads)) as pool:
        for start in range(0, len(todo), HISTORY_FLUSH):
            if time.time() - t0 > max_seconds:
                break
            for res in pool.map(one, todo[start:start + HISTORY_FLUSH]):
                if res is None:
                    continue
                tk, lo, hi, rows, ok = res
                if not ok:
                    n["failed"] += 1
                    continue
                n["pulled"] += 1
                n["prints"] += len(rows)
                for r in rows:
                    days.setdefault(str(r.get("created_time"))[:10], []).append(r)
                lines.append({"ticker": tk, "from": lo, "to": hi, "prints": len(rows)})
            flush()
            sys.stderr.write("[history] %d/%d pulled, %.0f s\n" % (n["pulled"], len(todo), time.time() - t0))
    n["left"] = len(todo) - n["pulled"] - n["failed"]
    return {"mode": "history", "window": window, **n}


MODES = {"props": run_props, "games": run_games, "prints": run_prints}

# Cadence each mode runs at per day on the box (calls/day) -- used to extrapolate a dry run. Keep in step with
# deploy/cron.archive_dense; tests/test_w124_4_dense_capture.py asserts it.
RUNS_PER_DAY = {"props": 33, "games": 288, "prints": 288}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mode", choices=sorted(MODES) + ["history"], required=True)
    ap.add_argument("--want", type=Path, help="history: JSON {ticker: [first_ts, last_ts]}; default = read --ledger-glob and --stream")
    ap.add_argument("--ledger-glob", action="append", help="history: settled ledgers to take tickers from")
    ap.add_argument("--stream", action="append", type=Path, help="history: order streams to take tickers from")
    ap.add_argument("--full", action="store_true", help="history: listing to now, not just the decision window")
    ap.add_argument("--max-seconds", type=float, default=3000.0)
    ap.add_argument("--out", default="exp_output")
    ap.add_argument("--dry-run", action="store_true", help="write nothing; print requests and gz bytes for this one run")
    ap.add_argument("--now", help="override UTC now (tests / replays), ISO-8601")
    args = ap.parse_args(argv)
    now = parse_ts(args.now) or datetime.now(timezone.utc)
    http = Http(pause=0.0, rps=HISTORY_RPS) if args.mode == "history" else Http()
    t0 = time.time()
    try:
        if args.mode == "history":
            if args.want:
                want = {k: v[:2] for k, v in json.loads(args.want.read_text()).items()}  # ledger-read-ok: a ticker list of a few MB, not a ledger
            else:
                globs = args.ledger_glob or ["exp_output/PREGAME_SHADOW/settled/*.jsonl", "data/shadow/nhl/NHL_*.jsonl"]
                streams = args.stream or [Path("logs/arm_orders/orders.jsonl"), Path("logs/props_arm_orders/orders.jsonl")]
                want = want_from([p for g in globs for p in sorted(glob.glob(g))], streams)
            res = run_history(http, now, Path(args.out), want, window=not args.full, max_seconds=args.max_seconds,
                              dry_run=args.dry_run)
        else:
            res = MODES[args.mode](http, now, Path(args.out), args.dry_run)
    except Exception as e:  # noqa: BLE001 -- a cron run must report, not crash silently
        print(json.dumps({"mode": args.mode, "error": f"{type(e).__name__}: {e}", "requests": http.requests}))
        return 1
    secs = max(time.time() - t0, 1e-6)
    res.update({"requests": http.requests, "seconds": round(secs, 1), "dry_run": args.dry_run, "run_ts": now.isoformat()})
    print(json.dumps(res))
    return 0


if __name__ == "__main__":
    sys.exit(main())
