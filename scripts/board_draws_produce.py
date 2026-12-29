#!/usr/bin/env python3
"""W161.3: the evening producer. For one sport and a decision time, emit ``GameDraws`` for every game of the slate that tips after it and
save them to the store (``board_draws/store.py``) for ``scripts/run_board_challenger.py`` to read. Challenger only: no order, no sizing.

  python3 scripts/board_draws_produce.py --sport nba --as-of 2026-12-17T22:00:00Z [--games 26DEC17ATLDEN,...] [--dry-run]
                                         [--root exp_output/BOARD_DRAWS] [--horizon-h 30] [--draws N] [--joint-version base] [--prune] [--next-slate]

Slate: Kalshi's public open events of the sport's game series (``KXNBAGAME`` ...), or the explicit ``--games`` suffixes; a game is produced when its
tip (the sport's schedule feed, via the source) is after ``--as-of`` and within ``--horizon-h``. ``--dry-run`` builds every game and measures its
bytes in a scratch directory, writes nothing to the store. Prints ONE JSON line: games, written, skipped by reason, seconds, peak RSS, bytes.
``--next-slate`` (W165.3): the dry-run keys run outside the 16Z-04Z window, so a slate is chosen by DATE, not by a horizon: as_of is now, and the games are
those of the earliest ticker date whose every known tip is after as_of (a date already part-tipped is passed over). The scheduled runner (run_board_engines.py) sets it with
``--part-slate``, which keeps a part-tipped date's untipped games instead of passing it over. The memory discipline is one game in hand at a time (built, saved, released). Exit 0 unless the run itself fails to start; a game that fails is a
counted skip, never a stop.
"""
from __future__ import annotations

import argparse
import json
import resource
import shutil
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from collections import Counter
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from run_board_engines import low_mem  # noqa: E402  (stdlib only)

low_mem()                                                  # W182.6: before any pyarrow import

from prediction_market_bot.board_draws import producers as PR  # noqa: E402
from prediction_market_bot.board_draws import store  # noqa: E402
from prediction_market_bot.board_draws.store import iso_z  # noqa: E402

KALSHI = "https://api.elections.kalshi.com/trade-api/v2"
GAME_SERIES = {"nba": "KXNBAGAME", "nfl": "KXNFLGAME", "nhl": "KXNHLGAME", "mlb": "KXMLBGAME"}
DEFAULT_ROOT = ROOT / "exp_output" / "BOARD_DRAWS"


def rss_mb() -> float:
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return round(r / 1e6 if sys.platform == "darwin" else r / 1e3, 1)


def open_events(sport: str, http_get=None) -> list:
    """Event tickers of the sport's open game-winner series (public, unauthenticated). Raises on a failed list: no slate = no run, said plainly."""
    def get(url):
        req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
        return json.load(urllib.request.urlopen(req, timeout=60))
    http_get = http_get or get
    out, cur = [], ""
    for _ in range(20):
        q = {"status": "open", "series_ticker": GAME_SERIES[sport], "limit": 200, **({"cursor": cur} if cur else {})}
        d = http_get(KALSHI + "/events?" + urllib.parse.urlencode(q))
        out += [e["event_ticker"] for e in d.get("events", [])]
        cur = d.get("cursor") or ""
        if not cur:
            break
    return sorted(set(out))


def slate(sport: str, events: list, source, as_of: datetime, horizon_h: float, skipped: Counter, next_slate: bool = False, part_slate: bool = False) -> list:
    """Games of ``events`` that tip after ``as_of`` and within ``horizon_h``. A game with no tip in the feed is a counted skip.
    ``next_slate``: no horizon; the games of the earliest ticker date none of whose games has tipped yet (see the module docstring)."""
    games = []
    if next_slate:
        return _next_slate(sport, events, source, as_of, skipped, part_slate)
    if getattr(source, "blocked", None):                      # the sport's input build is a registered gap: say so once, per game, not "no_tip"
        skipped[source.blocked] += len(events)
        return []
    for ev in events:
        try:
            g = PR.parse_game(sport, ev)
        except PR.ProducerSkip as e:
            skipped[e.reason] += 1
            continue
        tip = source.tip_for(g) if hasattr(source, "tip_for") else None
        if tip is None:
            skipped["no_tip"] += 1
            continue
        if as_of < tip <= as_of + timedelta(hours=horizon_h):
            games.append(PR.Game(g.sport, g.event, g.away, g.home, tip))
        else:
            skipped["outside_window"] += 1
    return sorted(games, key=lambda g: (g.tip_utc, g.event))


def _next_slate(sport: str, events: list, source, as_of: datetime, skipped: Counter, part_slate: bool = False) -> list:
    if getattr(source, "blocked", None):
        skipped[source.blocked] += len(events)
        return []
    by_date: dict = {}
    for ev in events:
        try:
            g = PR.parse_game(sport, ev)
        except PR.ProducerSkip as e:
            skipped[e.reason] += 1
            continue
        tip = source.tip_for(g) if hasattr(source, "tip_for") else None
        if tip is None:
            skipped["no_tip"] += 1
            continue
        by_date.setdefault(g.event[:7], []).append(PR.Game(g.sport, g.event, g.away, g.home, tip))
    # ticker dates sort by (year, month, day) not as strings ("26DEC19" < "26JAN02" alphabetically): order by the first tip of each date
    for _d, gs in sorted(by_date.items(), key=lambda kv: min(g.tip_utc for g in kv[1])):
        live = [g for g in gs if g.tip_utc > as_of]
        if live and (part_slate or len(live) == len(gs)):
            skipped["outside_next_slate"] += sum(len(v) for k, v in by_date.items() if v is not gs)
            if len(gs) > len(live):
                skipped["already_tipped"] += len(gs) - len(live)
            return sorted(live, key=lambda g: (g.tip_utc, g.event))
    skipped["no_untipped_date"] += len(by_date)
    return []


def run(sport: str, as_of: datetime, events: list, source, root: str, *, dry_run: bool = False, horizon_h: float = 30.0,
        n_draws=None, joint_version: str = "base", prune: bool = False, clock=time.time, next_slate: bool = False, part_slate: bool = False,
        switches: str = "") -> dict:
    t0 = clock()
    skipped: Counter = Counter()
    errors: list = []
    games = slate(sport, events, source, as_of, horizon_h, skipped, next_slate, part_slate)
    scratch = tempfile.mkdtemp(prefix="board_draws_dry_") if dry_run else None
    target = scratch or root
    written, nbytes, per_game = 0, 0, []
    try:
        for game in games:
            try:
                g = PR.produce(game, as_of, joint_version=joint_version, source=source, n_draws=n_draws)
                if switches:                               # W184.2: the second pass names its switches in every saved game
                    g = replace(g, inputs_stamp={**g.inputs_stamp, "bundle_switches": switches}, n=None)
                p = store.save(target, g)
                if hasattr(source, "save_late"):           # W177.1: NBA only, and only with PM_NBA_WHO_PLAYS on
                    source.save_late(p, g)
                import os
                b = os.path.getsize(p)
                written += 1
                nbytes += b
                per_game.append(b)
            except PR.ProducerSkip as e:
                skipped[e.reason] += 1
                if len(errors) < 5:
                    errors.append(f"{game.event}: {e}"[:240])
            except Exception as e:  # noqa: BLE001  (one bad game never stops the slate; the type is the reason)
                skipped[f"error:{type(e).__name__}"] += 1
                if len(errors) < 5:
                    errors.append(f"{game.event}: {type(e).__name__}: {e}"[:240])
    finally:
        if scratch:
            shutil.rmtree(scratch, ignore_errors=True)
    pruned = store.prune(root) if prune and not dry_run else None
    return {"event": "BOARD_DRAWS_PRODUCE", "sport": sport, "as_of": iso_z(as_of), "dry_run": dry_run, "joint_version": joint_version,
            "games": len(games), "written": 0 if dry_run else written, "built": written, "skipped": dict(skipped), "first_errors": errors,
            "seconds": round(clock() - t0, 1), "peak_rss_mb": rss_mb(), "bytes": nbytes,
            "bytes_per_game": int(nbytes / written) if written else None, "bytes_max_game": max(per_game) if per_game else None,
            "store_bytes_after": None if dry_run else store.size_bytes(root, sport), "pruned": pruned, "retention_days": store.RETENTION_DAYS,
            "next_slate": next_slate, "slate_dates": sorted({g.event[:7] for g in games})}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sport", required=True, choices=sorted(PR.PRODUCERS))
    ap.add_argument("--as-of", default="now", help="decision time, UTC ISO or 'now' (inputs are cut at it; games must tip after it)")
    ap.add_argument("--games", help="comma-separated event suffixes (26DEC17ATLDEN) or event tickers; default: Kalshi open events of the game series")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--root", default=str(DEFAULT_ROOT))
    ap.add_argument("--horizon-h", type=float, default=30.0, help="produce games tipping within this many hours after --as-of (an evening's slate)")
    ap.add_argument("--draws", type=int, default=None)
    ap.add_argument("--joint-version", default="base")
    ap.add_argument("--next-slate", action="store_true", help="the next calendar slate (earliest ticker date with no game tipped yet), as_of now; for the dry-run keys outside 16Z-04Z")
    ap.add_argument("--part-slate", action="store_true", help="with --next-slate: keep the untipped games of a part-tipped date (W169.4, the scheduled runner's daytime pass)")
    ap.add_argument("--prune", action="store_true", help=f"after writing, delete draws files older than {store.RETENTION_DAYS} days")
    ap.add_argument("--nba-raw", default=str(ROOT / "exp_output" / "NBA_EVENTS" / "raw"))
    ap.add_argument("--props-raw", default=str(ROOT / "data" / "raw" / "nba_props"),
                    help="the props runner's store (box.json / tips.json): data/raw/nba_props, the dir run_nba_engine_props_shadow and nba_combo_shadow write")
    ap.add_argument("--archive-dir", default=str(ROOT / "exp_output" / "PRICE_ARCHIVE"))
    ap.add_argument("--switches", default="", help="W184.2 second pass only: stamped into every saved game; this season's NBA morning record is not written")
    a = ap.parse_args(argv)
    as_of = datetime.now(timezone.utc).replace(microsecond=0) if a.as_of == "now" else PR.utc(a.as_of)
    if a.sport == "mlb":
        print(json.dumps({"event": "BOARD_DRAWS_PRODUCE", "sport": "mlb", "as_of": iso_z(as_of), "games": 0, "written": 0, "skipped": {"idle": 1},
                          "seconds": 0.0, "peak_rss_mb": rss_mb()}))
        return 0
    from prediction_market_bot.board_draws import box_sources as BS
    source = BS.build_source(a.sport, raw=a.nba_raw, props_raw=a.props_raw, archive_dir=a.archive_dir, next_slate=a.next_slate)
    if a.switches and hasattr(source, "_record_morning"):
        source._record_morning = lambda *args, **kw: None     # one morning record a game, the first pass's; a second price must not feed its residuals
    events = [e.strip() for e in a.games.split(",") if e.strip()] if a.games else open_events(a.sport)
    print(json.dumps(run(a.sport, as_of, events, source, a.root, dry_run=a.dry_run, horizon_h=a.horizon_h, n_draws=a.draws,
                         joint_version=a.joint_version, prune=a.prune, next_slate=a.next_slate, switches=a.switches), sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
