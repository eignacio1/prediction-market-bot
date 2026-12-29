"""W182.5: the nightly parlay log. Public GETs only: no key, no order code, Kelly 0. SPEC: 12_EXPLORATORY/parlay_182/SPEC.md.

One pass logs the tickets of two to four legs that traded since the last pass or show an ask: the price paid, each leg's quote at that minute,
our price (market singles joined by the tested pair links, ``board_draws/pairs.py``), the independent price, the fee, and a status for every
pair and for the ticket. A ticket with no trade and no ask is counted, not logged. Each live pass then writes the results of earlier
nights' tickets and their legs (``settle``).

    python3 scripts/run_parlay_log.py                                  # live pass, writes exp_output/PARLAY_LOG/night-<date>.jsonl.gz
    python3 scripts/run_parlay_log.py --inputs <file.json.gz>          # replay saved inputs, no network
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import os
import resource
import shutil
import sys
import time
import urllib.parse
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.board_draws import pairs as P  # noqa: E402
from prediction_market_bot.decision_trees import one_machine as OM  # noqa: E402
from prediction_market_bot.quant.money import fee_k007  # noqa: E402

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
OUT = ROOT / "exp_output" / "PARLAY_LOG"
MAX_CALLS, GAP_S = 600, 0.2                  # 5 calls a second
WINDOW_S, MAX_WINDOWS = 300, 24              # one page of trades from the 5 minutes before each hour
ASK_PAGES = 100
WIDEST = 0.10                                # a leg quote counts when bid > 0, ask < 1 and the spread is at most this (181.6)
MAX_BYTES = 1_000_000                        # gzipped rows a night
MIN_FREE_MB, MIN_DISK_MB = 280, 1024
SETTLE_NIGHTS = 7                            # a night is asked for its results for this many passes, then left as it is
LINKS_SWITCH = "PM_PARLAY_LINKS_V2"          # W184.5, default OFF: "on" adds buy | sell | pass to each row from the market-leg linked price


class Calls:
    """Rate limited, budgeted public GET."""

    def __init__(self, opener=urllib.request.urlopen, sleep=time.sleep, budget=MAX_CALLS):
        self.opener, self.sleep, self.budget, self.n = opener, sleep, budget, 0

    def __call__(self, path: str, **q) -> dict:
        url = f"{KALSHI}{path}?{urllib.parse.urlencode(q)}"
        for i in range(5):
            if self.n >= self.budget:
                raise OutOfCalls
            self.n += 1
            self.sleep(GAP_S)
            try:
                with self.opener(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60) as r:
                    return json.load(r)
            except Exception:  # noqa: BLE001 -- 429 or a dropped read: back off, then give up loudly
                if i == 4:
                    raise
                self.sleep(2 ** i)


class OutOfCalls(Exception):
    pass


def stamp(s: str) -> int:
    s = s.replace("Z", "+00:00")
    if "." in s:
        head, tail = s.split(".", 1)
        zone = tail[tail.index("+"):] if "+" in tail else ""
        s = head + zone
    return int(datetime.fromisoformat(s).timestamp())


def legs_of(market: dict) -> list:
    return [[x.get("market_ticker"), x.get("side") or "yes"] for x in market.get("mve_selected_legs") or []]


def quote_of(candles: list, t: int):
    ok = [c for c in candles if c["end_period_ts"] <= t and c.get("yes_bid", {}).get("close_dollars") and c.get("yes_ask", {}).get("close_dollars")]
    if not ok:
        return None
    c = max(ok, key=lambda x: x["end_period_ts"])
    return [float(c["yes_bid"]["close_dollars"]), float(c["yes_ask"]["close_dollars"]), t - c["end_period_ts"]]


def gather(get, since: int, now: int) -> dict:
    """{"tickets": [...], "counts": {...}}: each ticket carries its legs, the trade or ask seen and each leg's quote at that minute."""
    counts: Counter = Counter()
    tickets: dict = {}
    try:
        hours = list(range(since // 3600 * 3600 + 3600, now + 1, 3600))[-MAX_WINDOWS:] or [now]
        first: dict = {}
        for h in hours:
            for x in get("/markets/trades", min_ts=h - WINDOW_S, max_ts=h, limit=1000).get("trades", []):
                if not x["ticker"].startswith("KXMVE"):
                    continue
                side = x.get("taker_outcome_side") or x.get("taker_side")
                yes = float(x["yes_price_dollars"])
                old = first.get(x["ticker"])
                if old is None:
                    first[x["ticker"]] = {"ts": stamp(x["created_time"]), "paid": yes if side == "yes" else round(1 - yes, 4), "taker": side,
                                          "trades": 1, "contracts": float(x.get("count_fp") or 0)}
                else:
                    old["trades"] += 1
                    old["contracts"] += float(x.get("count_fp") or 0)
        counts["traded_tickets"] = len(first)
        cursor = ""
        for _ in range(ASK_PAGES):
            page = get("/markets", status="open", mve_filter="only", limit=1000, **({"cursor": cursor} if cursor else {}))
            for m in page.get("markets", []):
                if not m.get("mve_selected_legs"):
                    continue
                counts["open_tickets_seen"] += 1
                ask = float(m.get("yes_ask_dollars") or 0)
                if m["ticker"] in first:
                    first[m["ticker"]].update(legs=legs_of(m), ask=ask if 0 < ask < 1 else None)
                elif 0 < ask < 1:
                    tickets[m["ticker"]] = {"ticker": m["ticker"], "kind": "ask", "ts": now, "ask": ask, "legs": legs_of(m)}
                else:
                    counts["no_trade_no_ask"] += 1
            cursor = page.get("cursor") or ""
            if not cursor:
                break
        counts["open_listing_cut_short"] = int(bool(cursor))
        missing = sorted(t for t, v in first.items() if "legs" not in v)
        for i in range(0, len(missing), 100):
            for m in get("/markets", tickers=",".join(missing[i:i + 100]), limit=1000).get("markets", []):
                first[m["ticker"]]["legs"] = legs_of(m)
        for t, v in first.items():
            if "legs" in v:
                tickets[t] = {"ticker": t, "kind": "trade", **v}
            else:
                counts["traded_ticket_without_legs"] += 1
        for t in [t for t, v in tickets.items() if not 2 <= len(v["legs"]) <= P.MAX_LEGS]:
            counts["not_two_to_four_legs"] += 1
            del tickets[t]
        quotes_for(get, list(tickets.values()), counts)
    except OutOfCalls:
        counts["stopped_at_call_budget"] = 1
    return {"tickets": list(tickets.values()), "counts": dict(counts), "since": since, "now": now}


def quotes_for(get, tickets: list, counts: Counter) -> None:
    """Sets ticket["q"] = {leg: [bid, ask, age] | None}, one candle call per minute and 100 legs. Traded tickets first."""
    by_minute: dict = {}
    for t in sorted(tickets, key=lambda x: (x["kind"] != "trade", x["ticker"])):
        sport = [a for a, s in t["legs"] if P.parse(a, s)[0].kind]
        if len(sport) == len(t["legs"]):                                   # a ticket we cannot price asks for no quote
            by_minute.setdefault(t["ts"] // 60 * 60 + 60, []).append(t)
    for minute, group in by_minute.items():
        legs = sorted({a for t in group for a, _ in t["legs"]})
        got: dict = {}
        for i in range(0, len(legs), 100):
            page = get("/markets/candlesticks", market_tickers=",".join(legs[i:i + 100]), start_ts=minute - 120, end_ts=minute,
                       period_interval=1, include_latest_before_start="true")
            got.update({m["market_ticker"]: quote_of(m["candlesticks"], minute) for m in page.get("markets", [])})
        for t in group:
            t["q"] = {a: got.get(a) for a, _ in t["legs"]}


def mid_of(q):
    if not q or not (q[0] > 0 and q[1] < 1 and q[1] - q[0] <= WIDEST + 1e-9):
        return None
    return (q[0] + q[1]) / 2


def pair_statuses(parsed: list) -> dict:
    """{"i-j": status} for every pair of legs, quoted or not."""
    out = {}
    for i, j in combinations(range(len(parsed)), 2):
        a, b = parsed[i], parsed[j]
        if not a.kind or not b.kind or a.period or b.period:
            out[f"{i}-{j}"] = "unnamed"
        elif a.game_key != b.game_key:
            out[f"{i}-{j}"] = "other_game_independent"
        else:
            k = P.pair_key(a, b)
            out[f"{i}-{j}"] = f"{P.LINKS.get(k, (0, 'untested', 0))[1]}:{'|'.join(k)}" if k else "unnamed"
    return out


def row_of(t: dict, cache: dict) -> dict:
    """One logged ticket. Status: priced | unproven | refused | no_quote | status_only (a leg is not a sport) | unnamed_leg."""
    legs = tuple(tuple(x) for x in t["legs"])
    parsed = [P.parse(a, s)[0] for a, s in legs]
    q = t.get("q") or {}
    games = len({p.game_key for p in parsed if p.kind})
    row = {"t": t["ticker"], "kind": t["kind"], "ts": t["ts"], "n": len(legs), "sports": "+".join(sorted({p.sport or "other" for p in parsed})),
           "games": games, "legs": [[a, s, *(q.get(a) or [None, None, None])] for a, s in legs], "pairs": pair_statuses(parsed),
           "paid": t.get("paid"), "taker": t.get("taker"), "ask": t.get("ask"), "trades": t.get("trades", 0), "contracts": t.get("contracts", 0),
           "ours": None, "indep": None, "fee": None, "fee_verified": False, "cross_game_independent": games > 1, "approx": False}
    links_on = os.environ.get(LINKS_SWITCH, "").strip().lower() == "on"
    if links_on:
        row["decision"] = "pass"                                           # until the ticket is priced
    price = t.get("paid") or t.get("ask")
    if price:
        row["fee"] = round(fee_k007(price), 4)
    if any(not p.sport for p in parsed):
        return {**row, "status": "status_only", "why": "a_leg_is_not_a_sport"}
    if any(not p.kind or p.period for p in parsed):
        return {**row, "status": "unnamed_leg", "why": next(p.reason or "period_leg" for p in parsed if not p.kind or p.period)}
    mids = {a: m for a, _ in legs if (m := mid_of(q.get(a))) is not None}
    key = (legs, tuple(mids.get(a) for a, _ in legs))
    if key not in cache:
        cache[key] = P.price(legs, mids)
    r = cache[key]
    status = "no_quote" if r["reason"] == "leg_has_no_quote" else r["status"]
    market = r["ours"] if r["ours"] is not None else r["product"]
    if os.environ.get("PM_ONE_MACHINE_PLAYERS", "").strip().lower() == "on" and market is not None and row["sports"] == "nba" and games == 1:
        # the cell's choice for this price; a ticker carries no tip time, so the band is the cell's own (T3), not measured here
        row["choice"] = OM.choose(OM.load_choices("nba"), "NBA_SAME_GAME_COMBO", "T3", {"price": market})
    if links_on:
        row["decision"] = P.verdict({**r, "status": status}, yes_price(t))
    return {**row, "status": status, "why": r["reason"], "approx": r["approx"],
            "ours": None if r["ours"] is None else round(r["ours"], 4), "indep": None if r["product"] is None else round(r["product"], 4)}


def yes_price(t: dict):
    """The ticket's YES price: the ask when one was seen, else the traded price turned to the YES side."""
    if t.get("ask"):
        return t["ask"]
    paid = t.get("paid")
    return paid if paid is None or t.get("taker") != "no" else round(1 - paid, 4)


def read_rows(path: Path) -> list:
    if not path.exists():
        return []
    return [json.loads(x) for x in gzip.decompress(path.read_bytes()).decode().splitlines()]  # ledger-read-ok: one night, under MAX_BYTES gzipped


def results_of(get, tickers: list) -> dict:
    """{ticker: "yes" | "no" | ...} for the markets that have a result."""
    out = {}
    for i in range(0, len(tickers), 100):
        for m in get("/markets", tickers=",".join(tickers[i:i + 100]), limit=1000).get("markets", []):
            if m.get("result"):
                out[m["ticker"]] = m["result"]
    return out


def settle(get, out: Path) -> dict:
    """Beside each recent ``night-<date>`` file, ``settled-<date>.jsonl.gz``: each settled ticket's result and each leg's (in the order of its
    legs), so a ticket says whether its legs or its links were wrong. The logged rows are never rewritten."""
    counts: Counter = Counter()
    for night in sorted(out.glob("night-*.jsonl.gz"))[-SETTLE_NIGHTS:]:
        path = out / night.name.replace("night-", "settled-")
        done = {r["t"]: r for r in read_rows(path)}
        waiting = [r for r in read_rows(night) if r["t"] not in done]
        if not waiting:
            continue
        try:
            results = results_of(get, sorted(r["t"] for r in waiting))
            settled = [r for r in waiting if r["t"] in results]
            legs = results_of(get, sorted({leg[0] for r in settled for leg in r["legs"]}))
        except OutOfCalls:
            counts["stopped_at_call_budget"] = 1
            break
        done.update({r["t"]: {"t": r["t"], "result": results[r["t"]], "legs": [legs.get(leg[0]) for leg in r["legs"]]} for r in settled})
        counts["settled"] += len(settled)
        counts["not_settled_yet"] += len(waiting) - len(settled)
        path.write_bytes(gzip.compress("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in done.values()).encode(), mtime=0))
    return dict(counts)


def build(inputs: dict) -> tuple:
    cache: dict = {}
    rows = [row_of(t, cache) for t in inputs["tickets"]]
    summary = {"rows": len(rows), "since": inputs.get("since"), "now": inputs.get("now"), "counts": inputs.get("counts", {}),
               "status": dict(Counter(r["status"] for r in rows)),
               "why": dict(Counter(r["why"] for r in rows if r["why"])),
               "by_sports": {s: dict(Counter(r["status"] for r in rows if r["sports"] == s)) for s in sorted({r["sports"] for r in rows})},
               "pair_status": dict(Counter(v.split(":")[0] for r in rows for v in r["pairs"].values())),
               "fee_rate": "0.07*p*(1-p), NOT verified for combos", "other_games": "independent legs in our price"}
    return rows, summary


def write(path: Path, rows: list, summary: dict, cap: int = MAX_BYTES) -> int:
    """Gzipped rows under ``cap`` bytes; over it, a fixed share by ticker hash is kept and the rest counted. Returns the bytes written."""
    rows = sorted(rows, key=lambda r: hashlib.sha256(r["t"].encode()).hexdigest())
    keep = len(rows)
    while True:
        blob = gzip.compress("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rows[:keep]).encode(), mtime=0)
        if len(blob) <= cap or keep == 0:
            break
        keep = int(keep * cap / len(blob) * 0.97)
    summary.update(rows_written=keep, rows_dropped_for_size=len(rows) - keep, bytes=len(blob))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(blob)
    return len(blob)


def mem_free_mb(path: str = "/proc/meminfo"):
    try:
        for line in Path(path).read_text().splitlines():  # ledger-read-ok: /proc/meminfo, a few KB
            if line.startswith("MemAvailable:"):
                return int(line.split()[1]) // 1024
    except OSError:
        pass
    return None


def peak_mb() -> float:
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(peak / (1024 * 1024 if sys.platform == "darwin" else 1024), 1)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--inputs", type=Path, help="replay a saved inputs file (no network)")
    ap.add_argument("--save-inputs", type=Path)
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args(argv)
    started = time.time()
    a.out.mkdir(parents=True, exist_ok=True)
    free, disk = mem_free_mb(), shutil.disk_usage(a.out).free // (1024 * 1024)
    if not a.inputs and ((free is not None and free < MIN_FREE_MB) or disk < MIN_DISK_MB):
        print(json.dumps({"skipped": "not_enough_room", "mem_free_mb": free, "disk_free_mb": disk}))
        return 0
    state = a.out / "state.json"
    if a.inputs:
        inputs = json.loads(gzip.decompress(a.inputs.read_bytes()))  # ledger-read-ok: saved replay inputs, hand-run only, a few KB a night
    else:
        now = int(time.time())
        since = json.loads(state.read_text())["now"] if state.exists() else now - 86400  # ledger-read-ok: state.json, one timestamp
        get = Calls()
        inputs = gather(get, since, now)
    if a.save_inputs:
        a.save_inputs.write_bytes(gzip.compress(json.dumps(inputs, separators=(",", ":")).encode(), mtime=0))
    rows, summary = build(inputs)
    day = datetime.fromtimestamp(inputs.get("now") or time.time(), timezone.utc).strftime("%Y%m%d")
    write(a.out / f"night-{day}.jsonl.gz", rows, summary)
    if not a.inputs:
        summary["settle"] = settle(get, a.out)                             # with what is left of the call budget
    summary.update(seconds=round(time.time() - started, 1), peak_mb=peak_mb(), mem_free_mb=free, disk_free_mb=disk)
    (a.out / f"night-{day}.summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    if not a.inputs:
        state.write_text(json.dumps({"now": inputs["now"]}))
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
