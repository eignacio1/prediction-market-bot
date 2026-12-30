#!/usr/bin/env python3
"""W185.1 / EXP-NBAREST-001: the morning-after scorer of the declared resting NO orders. Public reads only; no order is sent.

Scores ONLY the rows of ``orders.jsonl`` (written before tip by the hourly props run). It never builds an order.
* filled  = a one-minute trade candle wholly after placement and ending by the pull has a YES price strictly above 1 - our NO price.
* touched = the same with >=. Reported, never judged.
* worth   = filled ? (1 - yes settlement) - price - maker fee : 0, per order SENT. Settlement is Kalshi's own.
A missing candle answer or settlement writes nothing: the order is tried again next run.
Beside it, never judged: ``worth_news`` = the same order pulled at the first cached injury-report change for either team after placement.

  --run    score every order whose pull time has passed and that has no line yet -> fills.jsonl, then nights.jsonl for complete nights
  --read   the running record per cell (REST arm fields) and the last night
"""
from __future__ import annotations

import argparse
import json
import math
import re
import resource
import sys
import urllib.parse
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_pregame_features import et_date, et_midnight_utc  # noqa: E402
from prediction_market_bot.decision_trees.arm_costs import resting as R  # noqa: E402
from prediction_market_bot.quant import money, props_candles as PC  # noqa: E402

LEDGER_DIR = ROOT / "exp_output" / "PREGAME_SHADOW_NBAREST"
JUDGED_NIGHTS, HARM_NIGHTS = 92, 46
EPS = 1e-9
SETTLE_WAIT_S = 1800


def ts(s: str) -> float:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()


def rows(path: Path) -> list:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]  # ledger-read-ok: one line per order, about 30 a night


def append(path: Path, row: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")


def key(o: dict) -> tuple:
    return (o["event_ticker"], norm_name(o["player"]), o["stat"])


def candles_for(fetch, ticker: str, start: int, end: int) -> list:
    """One market a request: the batch endpoint refuses more than 10,000 one-minute candles in one answer. Empty = nothing was
    answered and is never read as 'no trade'."""
    q = urllib.parse.urlencode({"market_tickers": ticker, "start_ts": start, "end_ts": end, "period_interval": 1})
    got = [c for mk in (fetch("/markets/candlesticks?" + q) or {}).get("markets", []) for c in mk.get("candlesticks") or []]
    return got or PC.fetch_candles_one(fetch, ticker, start, end)


def high(c: dict):
    p = c.get("price") or {}
    v = p.get("high_dollars", p.get("high"))
    return None if v in (None, "") else float(v)


def fill(candles: list, price: float, placed: float, pulled: float) -> tuple:
    """(filled, touched). Only a candle that starts at or after placement counts: part of an earlier one traded before we were in line."""
    level = 1.0 - price
    hs = [h for c in candles if c["end_period_ts"] - 60 >= placed and c["end_period_ts"] <= pulled for h in [high(c)] if h is not None]
    return any(h > level + EPS for h in hs), any(h >= level - EPS for h in hs)


def settlement(fetch, ticker: str):
    m = (fetch(f"/markets/{ticker}") or {}).get("market") or {}
    if m.get("settlement_value_dollars") in (None, "") and m.get("result") not in ("yes", "no"):
        m = (fetch(f"/historical/markets/{ticker}") or {}).get("market") or m
    v = m.get("settlement_value_dollars")
    if v not in (None, ""):
        return float(v)
    return {"yes": 1.0, "no": 0.0}.get(m.get("result"))


def store_games(path: Path, chunk: int = 1 << 16):
    """(game id, game) one at a time from the box store: neither the file's text nor the parsed season is ever whole in memory."""
    dec, ws = json.JSONDecoder(), re.compile(r"[\s,:]*")
    with path.open() as fh:
        buf, i = fh.read(chunk), 0

        def more():
            nonlocal buf, i
            got = fh.read(chunk)
            buf, i = buf[i:] + got, 0
            return bool(got)

        def skip():
            nonlocal i
            while True:
                i = ws.match(buf, i).end()
                if i < len(buf) or not more():
                    return

        def value():
            nonlocal i
            while True:
                skip()
                try:
                    out, i = dec.raw_decode(buf, i)
                    return out
                except ValueError:
                    if not more():
                        raise

        skip()
        i += 1                                          # the opening brace
        while True:
            skip()
            if buf[i:i + 1] != '"':
                if buf[i:i + 1] != "}":
                    raise ValueError("box store ends early")
                return
            yield value(), value()


class Box:
    """The props run's own box store and tip times, read only. Keeps dates, team names and the lines from ``since`` on."""

    def __init__(self, raw: Path, since: str = "") -> None:
        from prediction_market_bot.pregame_shadow.nba_engine_props_forecaster import parse_box, parse_market_ticker
        self.parse = parse_market_ticker
        store = raw / "box.json"
        self.played, self.team_names, self.lines = set(), defaultdict(set), {}
        for gid, g in store_games(store) if store.exists() else ():
            games, pl = parse_box({gid: g})
            for one in games.values():
                self.played.add((one["date"][:10], frozenset((one["home"], one["away"]))))
            for (team, name), rs in pl.items():
                n = norm_name(name)
                self.team_names[team].add(n)
                for d, r in rs:
                    if d[:10] >= since:
                        self.lines[(n, d[:10])] = r
        self.last = max((d for d, _ in self.played), default="")
        self.tips = {}
        tp = raw / "tips.json"
        for k, v in (json.loads(tp.read_text()) if tp.exists() else {}).items():  # ledger-read-ok: tip times, a few hundred short keys
            d, a, b = k.split("|")
            self.tips[(d, frozenset((a, b)))] = ts(v)

    def game(self, o: dict):
        t = self.parse(o["ticker"])
        return (o["game_date"], frozenset((t["home"], t["away"]))) if t else None

    def void(self, o: dict) -> bool:
        """The box has later game dates and not this game: postponed or cancelled. A stale box never voids."""
        g = self.game(o)
        return bool(g) and g not in self.played and self.last > o["game_date"]

    def value(self, o: dict):
        r = self.lines.get((norm_name(o["player"]), o["game_date"]))
        return None if r is None else r[o["stat"]]

    def names(self, teams: frozenset) -> set:
        return set().union(*(self.team_names.get(t, set()) for t in teams))


def news_time(box: Box, o: dict, inj_dir: Path):
    """(seen, first change): the first cached injury-report slot after placement and before the pull whose listing for either team
    differs from the latest slot at placement. Cached files only, nothing is fetched. seen False = no two reports to compare."""
    g = box.game(o)
    if not g:
        return False, None
    placed, pulled = ts(o["place_ts"]), ts(o["cancel_ts"])
    d = et_date(datetime.fromisoformat(o["tip_utc"]))
    base = et_midnight_utc(d)
    slots = []
    for f in sorted(inj_dir.glob(f"inj_{d}_*.json")):
        hhmm = f.stem.rsplit("_", 1)[-1]
        slots.append(((base + timedelta(hours=int(hhmm[:2]), minutes=int(hhmm[2:]))).timestamp(), f))
    before = [s for s in slots if s[0] <= placed]
    after = [s for s in slots if placed < s[0] <= pulled]
    if not before or not after:
        return False, None
    names = box.names(g[1])

    def listing(f):
        return {n: st for n, st in json.loads(f.read_text()).items() if n in names}  # ledger-read-ok: one night of box lines

    was = listing(before[-1][1])
    for t, f in after:
        if listing(f) != was:
            return True, t
    return True, None


def score(*, fetch, box: Box, ledger_dir: Path, inj_dir: Path, now: datetime) -> dict:
    fills_path = ledger_dir / "fills.jsonl"
    done = {key(r) for r in rows(fills_path)}
    orders, seen = [], set()
    for o in rows(ledger_dir / "orders.jsonl"):
        k = key(o)
        if k in done or k in seen:
            continue
        seen.add(k)
        if ts(o["ts_utc"]) >= ts(o["tip_utc"]):      # not declared before the game: cannot be scored
            continue
        if now.timestamp() >= ts(o["cancel_ts"]) + SETTLE_WAIT_S:
            orders.append(o)
    counts = {"due": len(orders), "scored": 0, "void": 0, "no_candles": 0, "not_settled": 0}
    for o in sorted(orders, key=lambda o: o["game_date"]):
        head = {k: o[k] for k in ("ticker", "event_ticker", "game_date", "player", "stat", "strike", "judged", "price",
                                  "rule_version")}
        head["scored_ts"] = now.isoformat()
        if box.void(o):
            append(fills_path, {**head, "void": True})
            counts["void"] += 1
            continue
        placed, pulled = ts(o["place_ts"]), ts(o["cancel_ts"])
        cs = candles_for(fetch, o["ticker"], int(placed) - 86400, int(pulled) + 60)
        if not cs:
            counts["no_candles"] += 1
            continue
        settle = settlement(fetch, o["ticker"])
        if settle is None:
            counts["not_settled"] += 1
            continue
        g = box.game(o)
        if g in box.tips:                                  # the game moved earlier: pulled 30 minutes before the real tip
            pulled = min(pulled, box.tips[g] - R.CANCEL_MINUTES * 60)
        filled, touched = fill(cs, o["price"], placed, pulled)
        fee = money.fee_rate(o["ticker"].split("-")[0], o["price"], "maker", at=datetime.fromtimestamp(pulled, timezone.utc))
        net = (1.0 - settle) - o["price"] - fee
        had_news, news = news_time(box, o, inj_dir)
        news_filled = fill(cs, o["price"], placed, min(pulled, news))[0] if news else filled
        value = box.value(o)
        mismatch = value is not None and settle in (0.0, 1.0) and (value >= o["strike"] - EPS) != (settle == 1.0)
        append(fills_path, {**head, "void": False, "filled": filled, "touched": touched, "settle": settle, "fee": fee,
                            "worth": round(net, 4) if filled else 0.0, "pull_ts": pulled, "box_value": value,
                            "box_mismatch": mismatch, "news_seen": had_news, "news_ts": news,
                            "worth_news": (round(net, 4) if news_filled else 0.0) if had_news else None})
        counts["scored"] += 1
    counts["nights_written"] = write_nights(ledger_dir, now)
    return counts


def stats(xs: list) -> dict:
    """Mean worth per order sent, its standard error clustered by night, and the counts beside it."""
    g = defaultdict(lambda: [0.0, 0])
    for r in xs:
        g[r["game_date"]][0] += r["worth"]
        g[r["game_date"]][1] += 1
    n, k = len(xs), len(g)
    if not n:
        return {"orders": 0, "games": 0, "nights": 0, "net": None, "se": None, "fill": None, "touched": None}
    mean = sum(r["worth"] for r in xs) / n
    se = math.sqrt(k / (k - 1) * sum((a - mean * c) ** 2 for a, c in g.values())) / n if k > 1 else None
    return {"orders": n, "games": len({r["event_ticker"] for r in xs}), "nights": k, "net": round(mean, 5),
            "se": None if se is None else round(se, 5), "fill": round(sum(r["filled"] for r in xs) / n, 3),
            "touched": round(sum(r["touched"] for r in xs) / n, 3)}


def write_nights(ledger_dir: Path, now: datetime) -> int:
    """One line per game date, once every order declared for it has a line."""
    path = ledger_dir / "nights.jsonl"
    have = {r["game_date"] for r in rows(path)}
    fills = defaultdict(list)
    for r in rows(ledger_dir / "fills.jsonl"):
        fills[r["game_date"]].append(r)
    declared = defaultdict(set)
    for o in rows(ledger_dir / "orders.jsonl"):
        declared[o["game_date"]].add(key(o))
    n = 0
    for d in sorted(set(declared) - have):
        if d >= str(et_date(now)) or declared[d] - {key(r) for r in fills[d]}:
            continue
        live = [r for r in fills[d] if not r["void"]]
        append(path, {"game_date": d, "declared": len(declared[d]), "void": len(fills[d]) - len(live),
                      "judged": stats([r for r in live if r["judged"]]),
                      "cells": {s: stats([r for r in live if r["stat"] == s]) for s in R.JUDGED + R.LOGGED},
                      "judged_dollars": round(sum(r["worth"] for r in live if r["judged"]), 4),
                      "box_mismatches": sum(r["box_mismatch"] for r in live), "written_ts": now.isoformat()})
        n += 1
    return n


def record(ledger_dir: Path) -> dict:
    """The running record. Judged rows are cut at the first JUDGED_NIGHTS game dates: later nights never move the verdict."""
    fills = [r for r in rows(ledger_dir / "fills.jsonl") if not r["void"]]
    nights = sorted({r["game_date"] for r in fills if r["judged"]})
    first = set(nights[:JUDGED_NIGHTS])
    judged = [r for r in fills if r["judged"] and r["game_date"] in first]
    pooled = stats(judged)
    out = {"pooled": pooled, "judged_nights": len(first), "of": JUDGED_NIGHTS, "verdict": "not at the judged number"}
    if pooled["se"] is not None:
        if len(first) >= JUDGED_NIGHTS:
            out["verdict"] = "passed" if pooled["net"] - 1.2816 * pooled["se"] > 0 else "not passed"
        harm = stats([r for r in judged if r["game_date"] in set(nights[:HARM_NIGHTS])])
        out["harm_stop"] = len(first) >= HARM_NIGHTS and harm["net"] + 1.645 * harm["se"] < 0
    out["arms"] = {s: {"REST": {**{k: v for k, v in stats([r for r in fills if r["stat"] == s]).items()},
                                "side": "no", "offer": "one cent inside", "start": "4 to 5 h before", "cancel": R.CANCEL_MINUTES}}
                   for s in R.JUDGED + R.LOGGED}
    news = [r for r in judged if r.get("worth_news") is not None]
    out["pulled_at_news_not_judged"] = {"orders": len(news), "net": round(sum(r["worth_news"] for r in news) / len(news), 5) if news else None,
                                        "same_orders_as_declared": round(sum(r["worth"] for r in news) / len(news), 5) if news else None}
    out["box_mismatches"] = sum(r["box_mismatch"] for r in fills)
    return out


def main(argv=None, fetch=None, now=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--read", action="store_true")
    ap.add_argument("--ledger-dir", default=str(LEDGER_DIR))
    ap.add_argument("--raw", default=str(ROOT / "data" / "raw" / "nba_props"))
    ap.add_argument("--injury-cache", default=str(ROOT / "data" / "raw" / "nba_injury"))
    a = ap.parse_args(argv)
    if not (a.run or a.read):
        ap.error("--run or --read")
    now = now or datetime.now(timezone.utc)
    d = Path(a.ledger_dir)
    if a.run:
        done = {key(r) for r in rows(d / "fills.jsonl")}
        since = min((o["game_date"] for o in rows(d / "orders.jsonl") if key(o) not in done), default="9999")
        counts = score(fetch=fetch or PC.make_fetch(sleep=0.3, timeout=30), box=Box(Path(a.raw), since), ledger_dir=d,
                       inj_dir=Path(a.injury_cache), now=now)
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024 if sys.platform == "darwin" else 1024)
        print(f"resting_forward: {counts} peak_mb={peak:.0f}")
    if a.read:
        print(json.dumps(record(d), indent=1, sort_keys=True))
        for r in rows(d / "nights.jsonl")[-1:]:
            print("last night:", json.dumps(r, sort_keys=True))
        declared, scored = {key(o) for o in rows(d / "orders.jsonl")}, {key(r) for r in rows(d / "fills.jsonl")}
        print(f"declared {len(declared)} scored {len(scored)} waiting {len(declared - scored)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
