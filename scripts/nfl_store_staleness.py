#!/usr/bin/env python3
"""W186.1 (GG-2196): RED when the football stores stop taking finished weeks. Stdlib only; reads, never writes; exit 0 always.

The matchup book stopped at week 12 in December because its GitHub build failed three weeks running and nothing said so.
This compares what the book and the player store hold with the schedule. A week is finished two days after its last kickoff.
RED: a week that finished more than seven days ago is missing. Out of season it prints nothing.

    python3 scripts/nfl_store_staleness.py                      # the session scan's line
    python3 scripts/nfl_store_staleness.py --as-of 2026-12-16   # replay a past day (--book-manifest for the book of that day)
"""
from __future__ import annotations

import argparse
import csv
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[1]
SCHEDULE = "src/prediction_market_bot/decision_trees/filter_data/nfl_schedule.csv"
BOOK_MANIFEST = "data/nfl/matchup_book_v3/manifest.json"
STORE_MANIFEST = "02_ARCHITECTURE_DESIGN/NFL_ENGINE/event_store_manifest.json"
PLAYER_CACHE = ROOT / "exp_output" / "NFL" / "passyds_cache"

FINISHED_AFTER = timedelta(days=2)
RED_AFTER = timedelta(days=7)          # measured from "finished"
STORE_MAX_AGE = timedelta(days=9)      # the build is weekly (Tuesday); nine days means one run was missed
SEASON_TAIL = timedelta(days=21)       # after the last scheduled kickoff
RATINGS = "data/reference/nfl_game_ratings.json"
NEEDS_DATE = "data/reference/nfl_qb_needs_date.csv"
RATINGS_MAX_AGE = timedelta(days=5)      # W188.3: Tuesday and Friday builds are never more than four days apart


def _utc(s: str) -> datetime:
    d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def season_of(now: datetime) -> int:
    return now.year if now.month >= 3 else now.year - 1


def week_ends(schedule_text: str, season: int) -> dict:
    """{week: last kickoff} of one season."""
    out: dict = {}
    for r in csv.DictReader(schedule_text.splitlines()):
        if int(r["season"]) == season:
            w, k = int(r["week"]), _utc(r["kickoff_utc"])
            out[w] = max(k, out.get(w, k))
    return out


def in_season(ends: dict, now: datetime) -> bool:
    return bool(ends) and min(ends.values()) <= now <= max(ends.values()) + SEASON_TAIL


def verdict(name: str, held: set, ends: dict, now: datetime) -> str:
    """One line for a store holding the weeks in ``held``."""
    finished = sorted(w for w, k in ends.items() if k + FINISHED_AFTER <= now)
    if not finished:
        return f"  {name}: no finished week yet"
    missing = [w for w in finished if w not in held]
    newest = max(held, default=0)
    line = f"{name}: holds through week {newest}, newest finished week is {finished[-1]}"
    if not missing:
        return f"  {line} - current"
    late = [w for w in missing if ends[w] + FINISHED_AFTER + RED_AFTER < now]
    if late:
        return f"  RED {line}; missing for over a week: {', '.join(map(str, late))}"
    return f"  {line}; missing {', '.join(map(str, missing))} (not yet a week late)"


def book_weeks(manifest: dict, season: int) -> set:
    return {int(n[6:8]) for n in manifest.get("files", {}) if n.startswith(f"{season}_w")}


def playoff_rows_missing(ends: dict, now: datetime) -> Optional[str]:
    """The tracked schedule gains each playoff round by hand; say so when week 18 is over and it has none."""
    if 18 in ends and 19 not in ends and ends[18] + FINISHED_AFTER <= now:
        return "  RED schedule file has no playoff round yet: run scripts/nfl_build_snapshots.py --schedule-only <games.csv>"
    return None


def _tracked(path: str) -> Optional[str]:
    """origin/main's copy (a checkout can be behind), else the working file."""
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"origin/main:{path}"], capture_output=True, text=True)
    if r.returncode == 0:
        return r.stdout
    p = ROOT / path
    return p.read_text() if p.exists() else None  # ledger-read-ok: a small tracked manifest or schedule


def player_cache_line(cache: Path, season: int, ends: dict, now: datetime) -> str:
    """The player-week cache is refetched every six hours where the football jobs run; an old copy elsewhere says nothing."""
    p = cache / f"w{season}.parquet"
    if not p.exists() or now - datetime.fromtimestamp(p.stat().st_mtime, timezone.utc) > timedelta(days=2):
        return "  player-week cache: no live copy on this machine, not checked (run this on the server)"
    try:
        import pyarrow.parquet as pq
        held = {int(w) for w in pq.read_table(p, columns=["week"]).column("week").to_pylist() if w is not None}  # ledger-read-ok: one column of one season
    except Exception as exc:  # noqa: BLE001 - an unreadable store is the thing to report
        return f"  RED player-week cache unreadable: {type(exc).__name__}"
    return verdict("player-week cache", held, ends, now)


def who_is_out_line(now: datetime, paths=None) -> Optional[str]:
    """W187.2: an empty or week-old who-is-out list is red; it used to read as a healthy team."""
    sys.path.insert(0, str(ROOT / "src"))
    from prediction_market_bot.nfl_engine import who_is_out as W
    bad = W.verdict(W.load(paths), now)
    return f"  {bad}" if bad else None


def ratings_line(now: datetime, ratings: Optional[str], needs: Optional[str]) -> str:
    """W188.3: the price refuses ratings over 9 days old; say so while there is still time to rebuild."""
    try:
        newest = max(_utc(w["state"]["as_of_utc"]) for w in json.loads(ratings)["weeks"])
        built = _utc(json.loads(ratings)["built_utc"])
    except (TypeError, ValueError, KeyError):
        return "  RED game ratings: file missing or unreadable"
    age = (now - built).days
    waiting = max(len([x for x in (needs or "").splitlines() if x.strip()]) - 1, 0)
    head = "  RED " if now - built > RATINGS_MAX_AGE else "  "
    tail = f"; {waiting} quarterback changes wait for a published date" if waiting else ""
    return f"{head}game ratings: built {built:%Y-%m-%d} ({max(age, 0)} days ago), newest week as of {newest:%Y-%m-%d}{tail}"


def report(now: datetime, schedule_text: str, book: dict, store: dict, cache: Path) -> list:
    season = season_of(now)
    ends = week_ends(schedule_text, season)
    if not in_season(ends, now):
        return []
    lines = [verdict("matchup book", book_weeks(book, season), ends, now)]
    built = store.get("build_as_of")
    if built:
        age = now - _utc(built)
        head = "  RED " if age > STORE_MAX_AGE else "  "
        lines.append(f"{head}event store (players, snaps, injuries): last built {built[:10]}, {max(age.days, 0)} days ago")
    else:
        lines.append("  RED event store: manifest has no build date")
    lines.append(player_cache_line(cache, season, ends, now))
    lines.append(who_is_out_line(now))
    lines.append(ratings_line(now, _tracked(RATINGS), _tracked(NEEDS_DATE)))
    lines = [x for x in lines if x]
    gap = playoff_rows_missing(ends, now)
    return lines + ([gap] if gap else [])


def main(argv: Optional[list] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--as-of")
    ap.add_argument("--book-manifest", type=Path)
    ap.add_argument("--player-cache", type=Path, default=PLAYER_CACHE)
    a = ap.parse_args(argv)
    now = _utc(a.as_of) if a.as_of else datetime.now(timezone.utc)
    try:
        book = json.loads(a.book_manifest.read_text() if a.book_manifest else _tracked(BOOK_MANIFEST))  # ledger-read-ok: a small manifest
        # --as-of does not replay the store manifest: its line always reads today's build
        store = json.loads(_tracked(STORE_MANIFEST))
        lines = report(now, _tracked(SCHEDULE), book, store, a.player_cache)
    except Exception as exc:  # noqa: BLE001 - a check that cannot run must say so
        lines = [f"  RED football store check could not run: {type(exc).__name__}: {exc}"]
    if lines:
        print("--- Football stores (GG-2196) ---")
        print("\n".join(lines))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
