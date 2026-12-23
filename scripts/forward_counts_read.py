#!/usr/bin/env python3
"""W156 power-ledger counts: games per (sport, market_type) in the settled shadow ledgers since each forward start. COUNTS ONLY, READ-ONLY.

Feeds `power_ledger.py --counts` (rate per week and n so far for every live forward test). COMMON_RULES_W156 rule 3: this reader never reads a
price, a model probability or an outcome VALUE: the fields it touches are start_time_utc, sport, market_type, event_ticker and whether `y` is
present (a boolean). Two ledgers that differ only in the values of y give byte-identical output (a test pins it).
A game is counted when at least one of its rows is settled (y present). Memory: one 8-byte hash per (family, game). Python 3.9-safe (the box).
Output: {"families": {"NFL|NFL_SPREAD": {"games_settled_total", "games_since": {iso: n}, "games_trailing_14d", "per_week_trailing_14d"}}, "asof", "peak_rss_mb"}.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))
from prediction_market_bot import io_jsonl  # noqa: E402
from prediction_market_bot.timeparse import parse_ts  # noqa: E402

SPORTS = ("NFL", "NBA", "NHL")
FORWARD_STARTS = ("2026-11-12T00:25:00Z", "2026-12-05T00:00:00Z", "2026-12-14T00:00:00Z")   # LEAF-MAP-FWD freeze, LEAF-KEY-FAV-FWD start, H-POOLED-1 F


class Counts:
    def __init__(self, now):
        self.now = now
        self.starts = [(s, parse_ts(s)) for s in FORWARD_STARTS]
        self.games = {}   # family -> {game hash: start_epoch}

    def add(self, r):
        if not isinstance(r, dict) or r.get("sport") not in SPORTS:
            return
        t = parse_ts(r.get("start_time_utc"))
        if t is None or r.get("y") is None or not r.get("market_type") or not r.get("event_ticker"):
            return                                           # `y is None` is a presence check; the value is never looked at
        fam = "%s|%s" % (r["sport"], r["market_type"])
        ev = r["event_ticker"]
        g = hashlib.blake2b((ev.split("-", 1)[1] if "-" in ev else ev).encode(), digest_size=8).digest()
        d = self.games.setdefault(fam, {})
        if g not in d or t.timestamp() < d[g]:
            d[g] = t.timestamp()

    def result(self):
        fams = {}
        lo14 = (self.now - timedelta(days=14)).timestamp()
        for fam, d in sorted(self.games.items()):
            since = {s: sum(1 for v in d.values() if v >= t.timestamp()) for s, t in self.starts}
            t14 = sum(1 for v in d.values() if lo14 <= v <= self.now.timestamp())
            fams[fam] = {"games_settled_total": len(d), "games_since": since, "games_trailing_14d": t14, "per_week_trailing_14d": round(t14 / 2.0, 2)}
        return fams


def nhl_settled_rows(nhl_dir):
    """NHL game rows settle beside their own ledger, with the result under `outcome` (GG-2169). Given back in the shape of every other settled row."""
    d = Path(nhl_dir) / "settled"
    for f in sorted({str(p) for p in io_jsonl.ledger_files(d, "NHL_*.jsonl")} | set(io_jsonl.jsonl_files(d, "NHL_*.jsonl"))):
        for r in io_jsonl.iter_ledger_rows(f):
            if isinstance(r, dict):
                tick = r.get("event_ticker") or "-".join(str(r.get("market_ticker") or "").split("-")[:2])
                yield {"sport": "NHL", "market_type": r.get("market_type"), "start_time_utc": r.get("start_time_utc"), "event_ticker": tick, "y": r.get("outcome")}


def stream(shadow_dir, c, nhl_dir=None):
    settled = Path(shadow_dir) / "settled"
    for f in sorted({str(p) for p in io_jsonl.ledger_files(settled, "*.jsonl")} | set(io_jsonl.jsonl_files(settled, "*.jsonl"))):
        for r in io_jsonl.iter_ledger_rows(f):
            c.add(r)
    for r in nhl_settled_rows(nhl_dir) if nhl_dir else ():
        c.add(r)
    return c


def _rss_mb():
    try:
        import resource
        r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return round(r / (1024.0 * 1024.0 if sys.platform == "darwin" else 1024.0), 1)
    except Exception:  # pragma: no cover
        return None


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--shadow", default=os.environ.get("PM_SHADOW_DIR", str(REPO / "exp_output" / "PREGAME_SHADOW")))
    ap.add_argument("--nhl", default=str(REPO / "data" / "shadow" / "nhl"))
    ap.add_argument("--now", default=None, help="test hook: ISO UTC")
    a = ap.parse_args(argv)
    now = parse_ts(a.now) if a.now else datetime.now(timezone.utc)
    c = stream(a.shadow, Counts(now), a.nhl)
    print(json.dumps({"asof": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "mode": "counts_only", "forward_starts": list(FORWARD_STARTS), "families": c.result(), "peak_rss_mb": _rss_mb()}, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
