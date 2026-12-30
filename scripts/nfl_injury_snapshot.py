#!/usr/bin/env python3
"""W66.3 / T-803: NFL injury-report point-in-time snapshot. CAPTURE ONLY.  (W140.1: moved off ESPN, GG-2037 item 1.)

Appends what the injury picture looked like BEFORE kickoff for every game on the slate that has not started:

    exp_output/NFL/INJURY_SNAPSHOTS/
        snapshots.jsonl   append-only; a row only when the slate's injury content changed
        checks.jsonl      append-only; one heartbeat line per run (ts, hash, written/unchanged/why not)

Sources (ESPN is not used: its scoreboard and injury hosts return 403 to the box since 2026-12-04, GG-2033 / GG-2037)
  * Injuries: the nflverse `injuries` release, already wired in c1_signal_ingestion/nfl_event_store.py (SOURCES["injuries"],
    http_get, source_url). License: CC-BY-4.0 (nflverse-data, github.com/nflverse/nflverse-data/blob/main/LICENSE.md,
    confirmed against the GitHub license API 2026-12-04). Attribution: "nflverse-data (nflverse.com)". Free, no login.
  * Games and kickoff: the nflverse schedule the pre-game shadow already refreshes on the box
    (exp_output/NFL/cache_w47/schedule_extended.parquet; gameday + gametime, US/Eastern -> UTC). Its file time is stamped on
    every snapshot so a stale schedule is visible, not assumed fresh.

Point-in-time stamp (GG-732)
  nflverse injuries carry NO publication time for 2025+ (one row per season / week / team / player, `date_modified` absent).
  So the only honest stamp is OUR OWN clock: `captured_utc` is the instant this run read the file. It is also recorded
  beside the release's HTTP Last-Modified and the file's sha256 (what the upstream said and what bytes we saw), but
  Last-Modified is never used as the report time. A game whose kickoff is at or before `captured_utc` is excluded: a
  snapshot taken after kickoff is never a pre-kickoff snapshot, and nothing is ever backfilled or edited.

Source limits (disclosed): nflverse gives the weekly report: Out / Doubtful / Questionable, the injury, and the Wed / Thu / Fri
practice participation of the latest report in the file. It does NOT give the ~90-minute inactives list or when a status
changed; only the sequence of our own snapshots shows change. The file lists only players on that week's report: a player (a QB
included) with no row is ABSENT FROM THE REPORT, not evidence of health (real run 2026-12-04: 13 QB rows across 14 games). A week the file has no rows for yet is reported as
`injuries_not_published_for_week`, never as "no injuries". Feeds no model, adapter, sizing or run path.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

DEFAULT_STORE = ROOT / "exp_output" / "NFL" / "INJURY_SNAPSHOTS"
DEFAULT_SCHEDULE = ROOT / "exp_output" / "NFL" / "cache_w47" / "schedule_extended.parquet"
HORIZON_DAYS = 7           # a slate = games kicking off within the next week (the scoreboard's "this week")
SCHEMA_VERSION = 2         # 1 = the ESPN-era rows (no schema_version field)
SOURCE = "nflverse_injuries"
LICENSE = "CC-BY-4.0 nflverse-data https://github.com/nflverse/nflverse-data/blob/main/LICENSE.md"
PIT_BASIS = "captured_utc is this run's own clock; nflverse injuries carry no report time (GG-732)"
FULL_PRACTICE = "Full Participation in Practice"
ET = ZoneInfo("America/New_York")


def kickoff_utc(gameday, gametime):
    """UTC kickoff from nflverse gameday (YYYY-MM-DD) + gametime (HH:MM, US/Eastern); None if either is missing."""
    if not isinstance(gametime, str) or ":" not in gametime or gameday is None:
        return None
    hh, mm = gametime.split(":")[:2]
    local = datetime.fromisoformat(str(gameday)).replace(hour=int(hh), minute=int(mm), tzinfo=ET)
    return local.astimezone(timezone.utc)


def upcoming_games(schedule, now: datetime) -> tuple[list[dict], int]:
    """(games not yet started and inside the horizon, count of in-window games with no kickoff time). Strictly kickoff > now."""
    games, no_ko = [], 0
    for r in schedule.itertuples():
        ko = kickoff_utc(getattr(r, "gameday", None), getattr(r, "gametime", None))
        if ko is None:
            if str(getattr(r, "gameday", ""))[:10] >= now.strftime("%Y-%m-%d") and \
                    str(getattr(r, "gameday", ""))[:10] <= (now + timedelta(days=HORIZON_DAYS)).strftime("%Y-%m-%d"):
                no_ko += 1
            continue
        if ko <= now or ko > now + timedelta(days=HORIZON_DAYS):
            continue
        games.append({"game_id": r.game_id, "season": int(r.season), "week": int(r.week),
                      "kickoff_utc": ko.strftime("%Y-%m-%dT%H:%MZ"), "home": r.home_team, "away": r.away_team,
                      "minutes_to_kickoff": int((ko - now).total_seconds() // 60)})
    return sorted(games, key=lambda g: (g["kickoff_utc"], g["game_id"])), no_ko


def _s(v):
    return None if v is None or v != v else str(v)


def build_rows(injuries, games: list[dict]) -> tuple[list[dict], dict]:
    """Rows for the teams in `games`, for each game's own week. Also {game_id: injury rows present for that week}."""
    team_game = {}
    for g in games:
        team_game[(g["season"], g["week"], g["home"])] = g
        team_game[(g["season"], g["week"], g["away"])] = g
    present = {g["game_id"]: 0 for g in games}
    rows = []
    for x in injuries.itertuples():
        g = team_game.get((int(x.season), int(x.week), x.team))
        if g is None:
            continue
        present[g["game_id"]] += 1
        is_qb = x.position == "QB"
        practice = _s(x.practice_status)
        if _s(x.report_status) is None and (practice is None or practice == FULL_PRACTICE) and not is_qb:
            continue
        rows.append({
            "team": x.team, "game_id": g["game_id"], "week": int(x.week), "gsis_id": _s(x.gsis_id),
            "name": _s(x.full_name), "pos": _s(x.position), "is_qb": is_qb,
            "report_status": _s(x.report_status), "report_primary_injury": _s(x.report_primary_injury),
            "report_secondary_injury": _s(x.report_secondary_injury), "practice_status": practice,
            "practice_primary_injury": _s(x.practice_primary_injury),
            "practice_secondary_injury": _s(x.practice_secondary_injury)})
    return sorted(rows, key=lambda r: (r["team"], r["name"] or "", r["gsis_id"] or "")), present


def content_hash(games: list[dict], rows: list[dict]) -> str:
    stable = {"games": [{k: g[k] for k in ("game_id", "kickoff_utc", "home", "away")} for g in games], "rows": rows}
    return hashlib.sha256(json.dumps(stable, sort_keys=True).encode()).hexdigest()


def last_hash(path: Path):
    if not path.exists():
        return None
    last = None
    with path.open() as fh:
        for line in fh:
            if line.strip():
                last = json.loads(line)
    return last["content_hash"] if last else None


def append(path: Path, row: dict) -> None:
    with path.open("a") as fh:
        fh.write(json.dumps(row, sort_keys=True) + "\n")


def run(store: Path, now: datetime, schedule, injuries, meta: dict) -> dict:
    """One capture. `meta` = {source_url, source_last_modified, source_sha256, schedule_mtime_utc} (provenance only)."""
    store.mkdir(parents=True, exist_ok=True)
    ts = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    games, no_ko = upcoming_games(schedule, now)
    if not games:
        out = {"ts": ts, "status": "no_upcoming_games", "games": 0, "games_without_kickoff": no_ko}
        append(store / "checks.jsonl", out)
        return out
    rows, present = build_rows(injuries, games)
    missing = sorted(gid for gid, n in present.items() if n == 0)
    if len(missing) == len(games):
        out = {"ts": ts, "status": "injuries_not_published_for_week", "games": len(games),
               "weeks": sorted({g["week"] for g in games}), "games_without_kickoff": no_ko,
               "source_last_modified": meta.get("source_last_modified")}
        append(store / "checks.jsonl", out)
        return out
    h = content_hash(games, rows)
    prior = last_hash(store / "snapshots.jsonl")
    out = {"ts": ts, "content_hash": h, "games": len(games), "rows": len(rows),
           "qb_rows": sum(r["is_qb"] for r in rows), "games_without_injury_rows": missing,
           "games_without_kickoff": no_ko, "source_last_modified": meta.get("source_last_modified"),
           "min_minutes_to_kickoff": min(g["minutes_to_kickoff"] for g in games)}
    if h == prior:
        out["status"] = "unchanged"
    else:
        append(store / "snapshots.jsonl", {
            "schema_version": SCHEMA_VERSION, "source": SOURCE, "license": LICENSE, "pit_basis": PIT_BASIS,
            "captured_utc": ts, "content_hash": h, "week": min(g["week"] for g in games),
            "source_url": meta.get("source_url"), "source_last_modified": meta.get("source_last_modified"),
            "source_sha256": meta.get("source_sha256"), "schedule_mtime_utc": meta.get("schedule_mtime_utc"),
            "games_without_injury_rows": missing, "games": games, "rows": rows})
        out["status"] = "written"
    append(store / "checks.jsonl", out)
    return out


def fetch_injuries(season: int):
    """(DataFrame, provenance) from the nflverse release, through the event store's own downloader."""
    import pandas as pd
    from prediction_market_bot.c1_signal_ingestion import nfl_event_store as es
    src = es.SOURCES["injuries"]
    url = es.source_url(src, season)
    body, headers = es.http_get(url)
    return pd.read_parquet(io.BytesIO(body)), {
        "source_url": url, "source_last_modified": headers.get("last-modified"),
        "source_sha256": es.sha256_bytes(body)}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--store", type=Path, default=DEFAULT_STORE)
    ap.add_argument("--schedule", type=Path, default=DEFAULT_SCHEDULE)
    a = ap.parse_args(argv)
    try:
        import pandas as pd
        if not a.schedule.exists():
            raise FileNotFoundError(f"schedule cache missing: {a.schedule} (written by run_pregame_shadow.py --refresh)")
        sched = pd.read_parquet(a.schedule)
        now = datetime.now(timezone.utc)      # stamped BEFORE the injury read: the snapshot is no later than this
        season = int(sched[sched.gameday.astype(str) >= now.strftime("%Y-%m-%d")].season.min()) \
            if (sched.gameday.astype(str) >= now.strftime("%Y-%m-%d")).any() else int(sched.season.max())
        inj, meta = fetch_injuries(season)
        meta["schedule_mtime_utc"] = datetime.fromtimestamp(a.schedule.stat().st_mtime, timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    except Exception as e:  # network / upstream / missing cache: record nothing as captured
        print(f"REFUSED: source read failed: {type(e).__name__}: {e}", file=sys.stderr)
        return 2
    print(json.dumps(run(a.store, now, sched, inj, meta)))
    refresh_who_is_out(season, now)
    return 0


def refresh_who_is_out(season: int, now: datetime) -> None:
    """W187.2: keep the who-is-out list the football prices read. Nothing unless its switch is on; never fails the capture."""
    from prediction_market_bot.nfl_engine import who_is_out as W
    if not W.wanted():
        return
    try:
        print(f"who_is_out: {W.refresh(season, now=now)}")
    except Exception as e:  # noqa: BLE001  the old list ages and the scan says so
        print(f"who_is_out REFUSED: {type(e).__name__}: {e}", file=sys.stderr)


if __name__ == "__main__":
    sys.exit(main())
