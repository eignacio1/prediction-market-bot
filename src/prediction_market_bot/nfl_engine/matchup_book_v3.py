"""W142.3 (GG-2044): the dated, point-in-time NFL matchup book that ONLY the v3 challenger reads.

The live book (``decision_trees/filter_data/nfl_team_games.csv``) is a one-off snapshot through 2026-11-10 that feeds router and arm-order
rows; it is untouched until H-EXEC-4 Look 2 (2026-12-08 10:00Z). This book is separate: one file per completed (season, week), written by
``scripts/nfl_build_matchup_book_v3.py`` in the weekly ``nfl_event_store`` workflow (never on the box), committed under
``data/nfl/matchup_book_v3/``. Every row is one offence-game from ``matchup_cross.build_team_games`` (identical arithmetic to the live book)
plus ``known_utc``: the moment the week was fully known (last game day of the week + 30 h, the live snapshot's own end-of-day convention).

Point in time, two independent guards: ``MatchupBook`` only reads games strictly before the priced game's (season, week); the loader here
additionally drops any file whose ``known_utc`` is after the ``as_of`` it is given. A week is written only when every scheduled game of
that week is in the play-by-play, so a half-played week never enters the book. Data: nflverse (CC-BY-4.0), $0.

``V3Providers`` is NflProviders with the team-game table and MatchupBook swapped for this book. Nothing else (schedule, weather, lines) changes,
and ``filter_supply`` / the live snapshot are not imported or written here. When the directory is absent or empty it falls back to the live
snapshot and says so (``book_id`` starts with ``live_snapshot``), so the challenger never loses a row to a missing book.
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import pandas as pd

from prediction_market_bot.nfl_engine import playoffs
from prediction_market_bot.nfl_engine.matchup_cross import MatchupBook, build_team_games
from prediction_market_bot.nfl_engine.providers import NflProviders

REPO_ROOT = Path(__file__).resolve().parents[3]
BOOK_DIR = REPO_ROOT / "data" / "nfl" / "matchup_book_v3"
ENV_DIR = "PM_NFL_MATCHUP_BOOK_V3_DIR"
MANIFEST = "manifest.json"
KNOWN_LAG_H = 30                      # end of the last game day (ET evening), same as nfl_snapshot_meta's data_through_utc
FIRST_SEASON = 2022                   # MatchupBook uses the current season plus two back; the live book also starts at 2022
COLS = ["season", "week", "game_id", "team", "opp", "pass_epa", "pass_n", "rush_succ", "rush_n", "pressured", "game_date"]
PBP_COLS = ["season", "season_type", "week", "game_id", "game_date", "posteam", "defteam", "play_type", "epa", "success", "sack", "qb_hit"]


def book_dir() -> Path:
    return Path(os.environ.get(ENV_DIR) or BOOK_DIR)


def week_filename(season: int, week: int) -> str:
    return f"{int(season)}_w{int(week):02d}.csv"


def _known_utc(game_dates: pd.Series) -> str:
    return (pd.to_datetime(game_dates).max() + pd.Timedelta(hours=KNOWN_LAG_H)).strftime("%Y-%m-%dT%H:%M:%SZ")


def complete_weeks(pbp_games: pd.DataFrame, schedule: pd.DataFrame, now: datetime) -> tuple[set, dict]:
    """Which (season, week) have every scheduled game (REG; playoffs too under PM_NFL_PLAYOFF_INPUTS) in the pbp and finished. -> (set, {(season, week): reason it is not})

    ``pbp_games``: one row per pbp game_id with season, week, game_date. ``schedule``: nflverse games (game_id, season, week, game_type, result).
    A game with no result counts as finished only if its last play is more than two days old (the cancelled CIN-BUF game of 2022 week 17)."""
    s = schedule[playoffs.schedule_rows(schedule) & (schedule.season >= FIRST_SEASON)]
    have = pbp_games.set_index("game_id").game_date.to_dict()
    cutoff = pd.Timestamp(now).tz_convert("UTC").tz_localize(None).normalize() - pd.Timedelta(days=2)
    ok, why = set(), {}
    for (season, week), g in s.groupby(["season", "week"]):
        missing = [gid for gid in g.game_id if gid not in have]
        unfinished = [gid for gid, r in zip(g.game_id, g.result) if gid in have and pd.isna(r) and pd.Timestamp(have[gid]) >= cutoff]
        if missing:
            why[(int(season), int(week))] = f"{len(missing)} scheduled game(s) not in pbp"
        elif unfinished:
            why[(int(season), int(week))] = f"{len(unfinished)} game(s) without a result and within two days"
        else:
            ok.add((int(season), int(week)))
    return ok, why


def build_weeks(pbp: pd.DataFrame, weeks: set) -> dict:
    """pbp -> {(season, week): frame in COLS + known_utc}. The arithmetic is build_team_games, byte for byte the live book's."""
    tg = build_team_games(pbp)
    gd = pbp.groupby("game_id").game_date.max().rename("game_date")
    tg = tg.merge(gd, on="game_id", how="left")
    out = {}
    for (season, week), g in tg.groupby(["season", "week"]):
        if (int(season), int(week)) in weeks:
            f = g[COLS].sort_values(["game_id", "team"]).reset_index(drop=True)
            f["known_utc"] = _known_utc(f.game_date)
            out[(int(season), int(week))] = f
    return out


def frame_bytes(f: pd.DataFrame) -> bytes:
    return f.to_csv(index=False, lineterminator="\n").encode()


def write_weeks(frames: dict, out_dir: Path, *, source: Optional[dict] = None, built_utc: Optional[str] = None) -> dict:
    """Write only the files whose bytes changed. Returns {'written': [...], 'unchanged': n, 'removed': [...]}; writes manifest.json."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    written, same, entries = [], 0, {}
    for (season, week), f in sorted(frames.items()):
        name, raw = week_filename(season, week), frame_bytes(f)
        p = out_dir / name
        if p.exists() and p.read_bytes() == raw:  # ledger-read-ok: one committed week file (~4 kB), not a ledger
            same += 1
        else:
            p.write_bytes(raw)
            written.append(name)
        entries[name] = {"season": season, "week": week, "rows": int(len(f)), "known_utc": f.known_utc.iloc[0], "sha256": hashlib.sha256(raw).hexdigest()}
    stale = sorted(p.name for p in out_dir.glob("*_w*.csv") if p.name not in entries)
    manifest = {"built_utc": built_utc or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "source": source or {},
                "known_lag_h": KNOWN_LAG_H, "files": entries}
    old = out_dir / MANIFEST
    if written or stale or not old.exists():
        old.write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")
    return {"written": written, "unchanged": same, "removed": stale}


def load_book(d: Optional[Path] = None, as_of: Optional[str] = None) -> tuple[pd.DataFrame, dict]:
    """(team_games frame, info). Verifies each file against the manifest sha. Drops weeks known after ``as_of`` (UTC ISO string)."""
    d = Path(d) if d else book_dir()
    mf = d / MANIFEST
    if not mf.exists():
        raise FileNotFoundError(f"no matchup book v3 manifest in {d}")
    man = json.loads(mf.read_text())  # ledger-read-ok: committed manifest (~20 kB), not a ledger
    parts, kept, dropped = [], [], []
    for name, e in sorted(man["files"].items()):
        raw = (d / name).read_bytes()  # ledger-read-ok: one committed week file (~4 kB), not a ledger
        if hashlib.sha256(raw).hexdigest() != e["sha256"]:
            raise ValueError(f"matchup book v3 file {name} does not match its manifest sha256")
        if as_of is not None and e["known_utc"] > as_of:
            dropped.append(name)
            continue
        parts.append(pd.read_csv(d / name))  # ledger-read-ok: committed matchup-book week file, not a ledger
        kept.append(e)
    if not parts:
        raise FileNotFoundError(f"matchup book v3 in {d} has no week known by {as_of}")
    tg = pd.concat(parts, ignore_index=True)
    last = max(kept, key=lambda e: (e["season"], e["week"]))
    book_sha = hashlib.sha256("".join(e["sha256"] for e in kept).encode()).hexdigest()
    info = {"book_id": f"matchup_book_v3@{book_sha[:12]}", "files": len(kept), "dropped_after_as_of": dropped,
            "last_season": last["season"], "last_week": last["week"], "known_through_utc": max(e["known_utc"] for e in kept),
            "manifest_built_utc": man.get("built_utc"), "source": man.get("source", {})}
    return tg, info


class V3Providers(NflProviders):
    """NflProviders whose matchup book is the dated v3 book. Everything else is the parent's."""

    def __init__(self, *a, book_dir_: Optional[Path] = None, **kw):
        super().__init__(*a, **kw)
        try:
            tg, info = load_book(book_dir_)
            self.tg = tg
            self.book = MatchupBook(tg)
            self.book_info = info
            self.book_id = info["book_id"]
        except FileNotFoundError:
            self.book_info = {"fallback": True}
            self.book_id = "live_snapshot_fallback"      # the parent's live snapshot, stamped as such on every row


_V3: Optional[V3Providers] = None


def v3_providers() -> Optional[V3Providers]:
    """Lazy singleton for the T1 run's challenger stage; None when even the live snapshots are missing."""
    global _V3
    if _V3 is None:
        try:
            _V3 = V3Providers()
        except FileNotFoundError:
            return None
    return _V3
