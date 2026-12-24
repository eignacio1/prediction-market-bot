"""Who is on the floor (W176.3): the value of any ten players from a dated "book", and the gap to the floor just played.

Pure functions, no I/O beyond ``load_book``. A book is fit on games before its ``asof`` date (12_EXPLORATORY/nba_floor/
floor.py): expected points per possession = intercept + home + off effects of the attacking five + def effects of the
defending five + role counts. Values are in points per 100 possessions; ``net`` is home minus away (winner and spread
lines), ``total`` is the two sides summed (total line). Logged only: nothing here arms or sizes anything.
"""
from __future__ import annotations

import gzip
import json
from bisect import bisect_left
from datetime import date as _date
from typing import Mapping, Optional, Sequence

from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name

ROLES = ("creator", "shooter", "rim")
TRAIL_SECS = 360          # "the five the price has been living with": the previous 6 game minutes


def load_book(path) -> dict:
    with gzip.open(path, "rt") as f:
        return json.load(f)  # ledger-read-ok: one dated floor book, under 1 MB


def game_seconds(period: int, clock: str) -> float:
    """Seconds elapsed at (period, clock "MM:SS[.t]" remaining)."""
    m, s = clock.split(":")
    left = int(m) * 60 + float(s)
    if period <= 4:
        return (period - 1) * 720 + 720 - left
    return 2880 + (period - 5) * 300 + 300 - left


def resolve(book: Mapping, name, team: Optional[str] = None) -> Optional[str]:
    """Player id for a name (or an id given as int/str of digits). Two players of one name are split by team code; if that
    does not settle it the name is unknown, never guessed."""
    if isinstance(name, int) or str(name).isdigit():
        return str(name) if str(name) in book["players"] else None
    hits = book["names"].get(norm_name(name), [])
    if len(hits) > 1 and team:
        hits = [h for h in hits if book["players"][h]["team"] == team]
    return hits[0] if len(hits) == 1 else None


def _side(book, off: Sequence[str], dfn: Sequence[str], home: bool) -> float:
    v = book["intercept"] + (book["home"] if home else 0.0)
    for pid in off:
        p = book["players"][pid]
        v += p["off"] + sum(book["role_off"][r] for r in p["roles"])
    for pid in dfn:
        p = book["players"][pid]
        v += p["def"] + sum(book["role_def"][r] for r in p["roles"])
    return 100.0 * v


def floor_value(book: Mapping, home: Sequence, away: Sequence, home_team: Optional[str] = None,
                away_team: Optional[str] = None) -> dict:
    """Ten names (or ids) -> value, rank, sample and the line it moves; or ``{"unknown": [...]}`` naming who is missing."""
    ids, unknown = [[], []], []
    for i, (five, team) in enumerate(((home, home_team), (away, away_team))):
        if len(five) != 5 or len(set(five)) != 5:
            return {"unknown": [f"side {i} is not five distinct players"]}
        for name in five:
            pid = resolve(book, name, team)
            (ids[i] if pid else unknown).append(pid or str(name))
    if unknown:
        return {"unknown": unknown}
    h, a = _side(book, ids[0], ids[1], True), _side(book, ids[1], ids[0], False)
    q = book["net_quantiles"]                                  # 101 points over floors seen before asof
    return {
        "asof": book["asof"],
        "home_ppp100": h, "away_ppp100": a, "net": h - a, "total": h + a,
        "net_percentile": min(100, bisect_left(q, h - a)),
        "sample": {"player_possessions": [[book["players"][p]["poss"] for p in s] for s in ids],
                   "five_possessions": [book["fives"].get("-".join(sorted(s, key=int)), 0) for s in ids]},
        "moves": {"net": ["winner", "spread"], "total": ["total"]},
        "stage": "leaf T4-LINEUP closed (W176.3): no bet; logged only",
    }


def value_on(book: Mapping, date: str, home: Sequence, away: Sequence, home_team: Optional[str] = None,
             away_team: Optional[str] = None) -> dict:
    """Ten names and a date -> the floor's value from a book of games before that date, or a named unknown. A book dated
    after the game would be look-ahead. ``stale_days`` says how old the ratings are."""
    if date < book["asof"]:
        return {"unknown": [f"book is as of {book['asof']}, after {date}: build one with floor.py {date}"]}
    out = floor_value(book, home, away, home_team, away_team)
    if "unknown" not in out:
        out["stale_days"] = (_date.fromisoformat(date) - _date.fromisoformat(book["asof"])).days
    return out


def gap(book: Mapping, history: Sequence[tuple], now: float, trail: float = TRAIL_SECS) -> dict:
    """``history``: [(game_seconds, home_five, away_five)] floor changes in time order, the last one at or before ``now``
    being the floor playing. gap = its net minus the time-weighted net over the previous ``trail`` game seconds."""
    past = [h for h in history if h[0] <= now]
    if not past:
        return {"unknown": ["no floor yet"]}
    cur = floor_value(book, past[-1][1], past[-1][2])
    if "unknown" in cur:
        return cur
    lo, tot, both, secs = max(0.0, now - trail), 0.0, 0.0, 0.0
    for i, (t, h, a) in enumerate(past):
        end = past[i + 1][0] if i + 1 < len(past) else now
        d = min(end, now) - max(t, lo)
        if d <= 0:
            continue
        v = floor_value(book, h, a)
        if "unknown" in v:
            continue
        tot, both, secs = tot + d * v["net"], both + d * v["total"], secs + d
    if secs < 60:
        return {"unknown": ["under one minute of earlier floor"]}
    return dict(cur, gap=cur["net"] - tot / secs, total_gap=cur["total"] - both / secs, trail_seconds=secs)


def feed_floors(payload: Mapping, home_id: str, away_id: str) -> tuple:
    """(source, rows) from Kalshi ``live_data`` game_stats. 2025-26 carries ``lineupchange`` events (one team's new five,
    with wall clock and score); autumn 2026 carries ``rotations`` per period instead, each entry ``{clock, home: [five
    names], away: [five names]}``, unordered, with no wall clock and no score (shape read 2026-12-23 on one game, which
    listed no entry at a period's start: the opening five has to come from elsewhere). Rows: {period, clock, wall, side, names, home_points, away_points}, in game order."""
    pbp = payload.get("pbp", payload)
    rows, source = [], None
    for k, period in enumerate(sorted(pbp.get("periods", []), key=_period_no)):
        num = _period_no(period) or k + 1
        events = [e for e in period.get("events", []) if e.get("event_type") == "lineupchange"]
        for e in reversed(events):                             # the feed lists newest first
            text = e.get("description", "")
            names = [n.strip() for n in text[text.find("(") + 1:text.rfind(")")].split(",") if n.strip()]
            side = "home" if e.get("attribution") == home_id else "away" if e.get("attribution") == away_id else None
            if side:
                source = "lineupchange"
                rows.append({"period": num, "clock": e["clock"], "wall": e.get("wall_clock"), "side": side, "names": names,
                             "home_points": e.get("home_points"), "away_points": e.get("away_points")})
        for r in period.get("rotations", []):                  # autumn 2026: both fives at a game clock
            for side in ("home", "away"):
                if r.get(side) and r.get("clock"):
                    source = "rotations"
                    rows.append({"period": num, "clock": r["clock"], "wall": None, "side": side, "names": list(r[side]),
                                 "home_points": None, "away_points": None})
    rows.sort(key=lambda r: (game_seconds(r["period"], r["clock"]), r["wall"] or 0))
    return source, rows


def _period_no(period: Mapping) -> int:
    for key in ("period_number", "number", "period"):
        if isinstance(period.get(key), int):
            return period[key]
    return 0
