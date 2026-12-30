"""Muse daily snapshot families: what each one is, who reads it, and the vendored copy on the box (W153.5, B-134; live feed W160.6).

TWO DIRECTORIES under ``qualitative_data/archive_vendor/snapshots/`` (W160.6): ``live/<sport>/`` is refreshed daily by
``.github/workflows/muse_live_refresh.yml`` (``scripts/muse_snapshot_vendor.py --live``) and is what readers take by default;
``pinned/<test-id>/`` holds the bytes a frozen test was pre-registered on and is NEVER touched by the refresh (H-DEPTH-NHL-1 ->
``pinned/H-DEPTH-NHL-1/``, byte-identical to the old ``nhl/``). A frozen test's reader asks ``pinned_dir(test_id)``; everything else asks
``vendored_dir`` (live). Every file passes ``validate_rows`` (one row contract per family) before it is written; an unknown family is refused.

Muse (eignacio1/sports-intel-archive) writes ``L3-snapshots/<sport>/<kind>-YYYY-MM-DD.jsonl`` on a schedule. The box has no
token and does not clone, so a file reaches the bot only by being vendored into the repo at a pinned archive SHA
(``scripts/muse_snapshot_vendor.py``, read-only to the archive) and deployed with the code.

BUILT OFF. ``PM_MUSE_SNAPSHOT_VENDOR`` is unset by default (W159.3: a family added after W153.5 additionally needs its own
``sport:kind`` in ``PM_MUSE_SNAPSHOT_FAMILIES``, so turning the master key on for NHL never turns NBA on); with it unset ``vendored_dir`` returns None and nothing reads the vendored
files. The NHL reader (``filters/nhl_depth.muse_dir``) takes ``NHL_MUSE_DIR``: pointing it at ``vendored_dir("nhl")`` is the
switch-on step, and Earl approves it by name. A pin bump is a PREREG amendment (H-DEPTH-NHL-1 pins ``ab9951c``), also his.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

ARCHIVE_REPO = "eignacio1/sports-intel-archive"
KEY = "PM_MUSE_SNAPSHOT_VENDOR"
FAMILIES_KEY = "PM_MUSE_SNAPSHOT_FAMILIES"  # W159.3: comma list "sport:kind" (e.g. "nba:refs") that opts a NEW family in; unset = none
DEFAULT_ON = frozenset({("nhl", "goalies"), ("nhl", "refs")})  # what KEY=on has meant since W153.5; every later family is OFF until named
ROOT = Path(__file__).resolve().parents[3]
VENDOR_ROOT = ROOT / "qualitative_data" / "archive_vendor" / "snapshots"
LIVE_ROOT = VENDOR_ROOT / "live"      # W160.6: refreshed daily; readers take this by default
PINNED_ROOT = VENDOR_ROOT / "pinned"  # W160.6: <test-id>/ per frozen test; never refreshed
LEGACY_NHL = VENDOR_ROOT / "nhl"      # where the box's NHL_MUSE_DIR pointed before the move (W153.5); see resolve_legacy
HEARTBEAT_FILE = "HEARTBEAT.json"     # live/HEARTBEAT.json: when Muse's snapshot jobs last ran (tail of the archive's HEARTBEAT.md)
LIVE_DAYS = 45                        # live keeps this many days per family (older stay in git history and in the archive)
MANIFEST = "MANIFEST.json"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
NAME_RE = re.compile(r"^(?P<kind>[a-z]+)-(?P<day>\d{4}-\d{2}-\d{2})(?:-v(?P<ver>[2-9]))?\.jsonl$")  # -v2 = a corrected re-emit; it replaces the day's earlier file (SW-12)
MAX_FILE_BYTES = 1_000_000
MAX_TOTAL_BYTES = 8_000_000
SPORT_DIRS = ("nba", "nhl", "nfl")


@dataclass(frozen=True)
class Family:
    sport: str
    kind: str
    slots_pt: tuple          # Muse's job table (muse_check.first_slot, confirmed 2026-12-08)
    reader: Optional[str]    # the code that reads it at run time, or None
    note: str


FAMILIES = {
    ("nhl", "goalies"): Family("nhl", "goalies", ("08:00", "10:00", "14:00"), "decision_trees/filters/nhl_depth.py (depth_for_row, reads NHL_MUSE_DIR)",
                               "confirmed / expected starter; shadow tag only (nhl_v2 arm, split_applied False)"),
    ("nhl", "refs"): Family("nhl", "refs", ("07:00", "10:00"), None, "officials; NO run-time reader possible (W159.3): the crew prior is built from this season's SETTLED games and scored offline; "
                            "the free NHL API (right-rail gameInfo.referees) names the crew of a finished game, so Muse's pre-game file adds nothing a run-time read can use"),
    ("nhl", "closes"): Family("nhl", "closes", ("09:00",), None, "PRIOR day's scores + closing moneylines, written the next morning: a record, never a pre-game input"),
    ("nba", "refs"): Family("nba", "refs", ("07:00", "10:00"), "archive_intake/nba_refs.py (crew_for_row / depth_inputs_for_row; caller: filter_supply._default_depth_inputs, NOT yet wired)",
                            "crew; nba_depth S5 ref_crew@total is logged-only; built OFF (W159.3), needs family opt-in nba:refs AND the one-line wire in _default_depth_inputs"),
    ("nba", "lineups"): Family("nba", "lineups", ("16:00", "18:45"), None, "confirmed lineups; nba_depth S3 is logged-only and filter_supply never passes a snapshot (unknown)"),
    ("nfl", "inactives"): Family("nfl", "inactives", ("game days",), "nfl_engine.player_layer.inactives_as_of (W167.3)",
                                 "availability input to the player layer (player props only; spread / total are market-anchored); not wired into a live run"),
    ("nfl", "practice"): Family("nfl", "practice", ("game weeks",), None, "practice / game-status report, one row per player; stored and checked from 2026-12-23, no reader yet"),
    ("nba", "injuries"): Family("nba", "injuries", ("11:00", "15:00"), None, "official NBA injury report, one row per player, two reads a day; stored and checked from 2026-12-23, no reader yet (props_context mate_out)"),
    ("nhl", "injuries"): Family("nhl", "injuries", ("13:00",), None, "skater and goalie injuries for the day's teams; stored and checked from 2026-12-23, no reader yet (props_context mate_out)"),
    ("nfl", "roles"): Family("nfl", "roles", ("game weeks",), None, "receiving depth chart / role changes, one row per player; stored and checked from 2026-12-23, no reader yet"),
}


def enabled() -> bool:
    return os.environ.get(KEY, "").strip().lower() in ("on", "1", "true", "yes")


def family_enabled(sport: str, kind: str) -> bool:
    """Master key on AND (the family is one W153.5 already meant by KEY=on, or ``sport:kind`` is named in PM_MUSE_SNAPSHOT_FAMILIES)."""
    if not enabled():
        return False
    if (sport, kind) in DEFAULT_ON:
        return True
    asked = {x.strip().lower() for x in os.environ.get(FAMILIES_KEY, "").split(",") if x.strip()}
    return f"{sport}:{kind}" in asked


def vendored_dir(sport: str, root: Optional[Path] = None, kind: Optional[str] = None) -> Optional[Path]:
    """The vendored snapshot directory for a sport, or None while the key is off, the family is not opted in, the directory is absent, or
    its manifest does not verify. ``kind=None`` asks "any family of this sport is on" (NHL: yes whenever the master key is)."""
    on = family_enabled(sport, kind) if kind else any(family_enabled(s, k) for (s, k) in FAMILIES if s == sport)
    if not on:
        return None
    d = Path(root or LIVE_ROOT) / sport
    return d if d.is_dir() and not verify(d) else None


def pinned_dir(test_id: str, root: Optional[Path] = None) -> Optional[Path]:
    """The frozen directory a pre-registered test reads, or None if it is absent or its manifest does not verify. Not gated by the
    vendor key: a pin is the test's own data, and nothing refreshes it."""
    if not re.match(r"^[A-Za-z0-9][A-Za-z0-9._-]*$", test_id or ""):
        return None
    d = Path(root or PINNED_ROOT) / test_id
    return d if d.is_dir() and not verify(d) else None


def resolve_legacy(path: str) -> str:
    """The box's .env still names ``snapshots/nhl`` (set 2026-12-09). That directory moved to ``pinned/H-DEPTH-NHL-1`` byte-identical in W160.6,
    so a path that is exactly the old one and no longer exists resolves to the pin; anything else is returned as given."""
    p = Path(os.path.normpath(path))
    if p == Path(os.path.normpath(LEGACY_NHL)) and not p.exists():
        moved = PINNED_ROOT / "H-DEPTH-NHL-1"
        if moved.is_dir():
            return str(moved)
    return path


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def parse_name(name: str):
    m = NAME_RE.match(name)
    return (m.group("kind"), m.group("day")) if m else None


def wanted(listing: list, sport: str, kinds: tuple) -> list:
    """Entries of one contents-API directory listing that are snapshot files of the wanted kinds, oldest first. A name that is not
    ``<kind>-YYYY-MM-DD.jsonl`` (or whose kind is not asked for) is dropped; nothing else is ever fetched."""
    out = []
    for e in listing:
        p = parse_name(e.get("name", ""))
        if e.get("type") == "file" and p and p[0] in kinds and (sport, p[0]) in FAMILIES and not any(
                (q := NAME_RE.match(o.get("name", ""))) and q.group("kind", "day") == p and int(q["ver"] or 1) > int(NAME_RE.match(e["name"])["ver"] or 1)
                for o in listing):  # a later version of the same day is in the listing: this one is superseded
            out.append(e)
    return sorted(out, key=lambda e: e["name"])


def snapshot_range(body: bytes) -> tuple:
    """(rows, earliest snapshot_at_utc, latest snapshot_at_utc) of a snapshot file; None for a file with no stamped row."""
    rows, stamps = 0, []
    for line in body.decode("utf-8").splitlines():
        if line.strip():
            rows += 1
            s = json.loads(line).get("snapshot_at_utc")
            if s:
                stamps.append(s)
    return rows, (min(stamps) if stamps else None), (max(stamps) if stamps else None)


def build_manifest(sha: str, files: dict, extra: Optional[dict] = None) -> dict:
    """``files`` = {relative path: bytes}. Deterministic: sorted, no clock (``extra`` carries any clock the caller wants recorded)."""
    if not SHA_RE.match(sha):
        raise ValueError("the archive pin must be a full 40-hex commit SHA")
    ents = []
    for rel in sorted(files):
        rows, lo, hi = snapshot_range(files[rel])
        ents.append({"path": rel, "bytes": len(files[rel]), "sha256": sha256_bytes(files[rel]), "rows": rows, "snapshot_first": lo, "snapshot_last": hi})
    man = {"archive_repo": ARCHIVE_REPO, "archive_sha": sha, "w": "W153.5", "built_off": f"read only when {KEY}=on",
           "point_in_time": "a row is usable only if snapshot_at_utc <= the decision row's ts_utc (nhl_depth.assert_pit)",
           "total_bytes": sum(e["bytes"] for e in ents), "files": ents}
    man.update(extra or {})
    return man


def verify(directory: Path) -> list:
    """Problems found re-checking ``directory`` against its manifest (no network). Empty list = clean."""
    directory = Path(directory)
    mp = directory / MANIFEST
    if not mp.is_file():
        return [f"{MANIFEST} missing"]
    man = json.loads(mp.read_text())  # ledger-read-ok: repo-tracked manifest, a few kB
    bad, seen = [], set()
    for e in man.get("files", []):
        p = directory / e["path"]
        seen.add(e["path"])
        if not p.is_file():
            bad.append(f"missing {e['path']}")
        elif sha256_bytes(p.read_bytes()) != e["sha256"]:  # ledger-read-ok: repo-tracked snapshot file, capped at 1 MB
            bad.append(f"hash {e['path']}")
    bad += [f"unlisted {p.name}" for p in sorted(directory.glob("*.jsonl")) if p.name not in seen]
    return bad


def write_vendor(directory: Path, sha: str, files: dict, extra: Optional[dict] = None, prune: bool = False) -> dict:
    """Write snapshot files (rel path -> bytes) and the manifest under ``directory`` only; refuses a path that escapes it or over the caps.
    ``prune`` deletes ``*.jsonl`` in the directory that are not in ``files`` (the live window rolling forward); a pin is never written with it."""
    directory = Path(directory)
    total = sum(len(b) for b in files.values())
    if total > MAX_TOTAL_BYTES or any(len(b) > MAX_FILE_BYTES for b in files.values()):
        raise ValueError("over the byte caps")
    directory.mkdir(parents=True, exist_ok=True)
    for rel, body in files.items():
        if Path(rel).name != rel or not parse_name(rel):
            raise ValueError(f"not a snapshot file name: {rel}")
        tmp = directory / (rel + ".tmp")
        tmp.write_bytes(body)
        os.replace(tmp, directory / rel)
    if prune:
        for old in directory.glob("*.jsonl"):
            if old.name not in files:
                old.unlink()
    man = build_manifest(sha, files, extra)
    (directory / MANIFEST).write_text(json.dumps(man, indent=2, sort_keys=True) + "\n")
    return man


# ---- the row contract (W160.6): one shape for every family, as the goalie files already have ----------------------------------------
# Every DATA row (one with a game_id) carries snapshot_at_utc (a UTC instant, the PIT stamp), game_id, home_team, away_team, source_url, plus the
# family's own fields. Muse also writes MARKER rows with no game_id (a run that found nothing, or a note on a run): ``status`` in MARKER_STATUSES
# (all four occur in the archive as of 2026-12-16), snapshot_at_utc, a source pointer (``source`` or ``source_url``) and usually ``reason``. Readers
# skip them (nhl_depth._read drops rows without a game_id); they are kept so a gap in the files is visible, never back-filled.
COMMON_FIELDS = ("snapshot_at_utc", "game_id", "home_team", "away_team", "source_url")
FAMILY_FIELDS = {
    ("nhl", "goalies"): ("home_goalie", "away_goalie", "home_confirmed", "away_confirmed"),
    ("nhl", "refs"): ("referees", "linesmen"),
    ("nhl", "closes"): ("game_date", "home_score", "away_score", "moneyline_home", "moneyline_away"),
    ("nba", "refs"): ("crew_chief", "referee", "umpire"),
    ("nba", "lineups"): ("tipoff_utc", "home_starters", "away_starters"),
    ("nfl", "inactives"): ("announced_at_utc", "home_inactives", "away_inactives"),
    ("nfl", "practice"): ("team", "player", "position", "injury", "practice_status", "game_status", "posted_at_utc"),
    ("nba", "injuries"): ("team", "player", "status", "reason", "report_at_utc"),
    ("nhl", "injuries"): ("team", "player", "status", "reason", "report_at_utc"),
    ("nfl", "roles"): ("team", "player", "position", "depth_rank", "role_change"),
}
# W167.3: from 2026-12-23 Muse writes NBA lineups with ``status`` confirmed / projected / out and a ``game_id``. Such a row needs only those two beyond the stamp
# (its other fields are not specified anywhere yet); a row without that status is the older starters format above and is checked as before.
NBA_LINEUP_STATUSES = frozenset({"confirmed", "projected", "out"})
MARKER_STATUSES = frozenset({"MISSED", "NO_GAMES", "PARTIAL", "COMPLETE", "NOT_POSTED"})
_GOALIE_ID_RE = re.compile(r"^[A-Z]{2,3}-[A-Z]{2,3}-\d{4}-\d{2}-\d{2}$")  # any other id matches no game in nhl_depth, silently (SW-12); older files (two odd rows, pinned) stand
_UTC_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")


STATUS_ROWS_KEY = "PM_MUSE_STATUS_ROWS"  # on: a goalie row may say {side}_status instead of {side}_confirmed (Muse's 12-29 shape)


def validate_rows(sport: str, kind: str, body: bytes) -> list:
    """Problems with a snapshot file against its family's row contract; empty = clean. An unknown family is a problem, never a guess."""
    if (sport, kind) not in FAMILIES or (sport, kind) not in FAMILY_FIELDS:
        return [f"unknown family {sport}:{kind}"]
    bad, n = [], 0
    for i, line in enumerate(body.decode("utf-8").splitlines(), 1):
        if not line.strip():
            continue
        n += 1
        try:
            r = json.loads(line)
        except ValueError:
            bad.append(f"line {i}: not JSON")
            continue
        if not isinstance(r, dict):
            bad.append(f"line {i}: not an object")
            continue
        if not _UTC_RE.match(str(r.get("snapshot_at_utc") or "")):
            bad.append(f"line {i}: snapshot_at_utc missing or not a UTC instant")
        if not r.get("game_id"):  # a marker row
            if str(r.get("status")).upper() not in MARKER_STATUSES:
                bad.append(f"line {i}: no game_id and status {r.get('status')!r} is not a known marker")
            elif not (r.get("source") or r.get("source_url")):
                bad.append(f"line {i}: {r['status']} marker has no source")
            continue
        if (sport, kind) == ("nba", "lineups") and str(r.get("status")).lower() in NBA_LINEUP_STATUSES:
            continue  # game_id and snapshot_at_utc are already checked
        missing = [f for f in COMMON_FIELDS if r.get(f) in (None, "")] + [f for f in FAMILY_FIELDS[(sport, kind)] if f not in r]
        if (sport, kind) == ("nhl", "goalies") and os.environ.get(STATUS_ROWS_KEY, "").strip().lower() == "on":
            missing = [f for f in missing if not (f.endswith("_confirmed") and f.replace("_confirmed", "_status") in r)]
        if missing:
            bad.append(f"line {i}: missing {','.join(missing)}")
        if (sport, kind) == ("nhl", "goalies") and str(r.get("snapshot_at_utc")) >= "2026-12-23" and not _GOALIE_ID_RE.match(str(r["game_id"])):
            bad.append(f"line {i}: game_id {r['game_id']!r} is not HOME-AWAY-YYYY-MM-DD (nhl_depth joins on those team codes)")
    if n == 0:
        bad.append("empty file")
    return bad


def git_blob_sha(body: bytes) -> str:
    """The git blob id of ``body`` (what the contents API lists as ``sha``), so an unchanged file is never re-fetched."""
    return hashlib.sha1(b"blob %d\0" % len(body) + body).hexdigest()


def live_window(listing: list, sport: str, kinds: tuple, today: str, days: int = LIVE_DAYS) -> list:
    """``wanted`` entries dated within ``days`` of ``today`` (YYYY-MM-DD), oldest first."""
    cut = (datetime.fromisoformat(today) - timedelta(days=days)).strftime("%Y-%m-%d")
    return [e for e in wanted(listing, sport, kinds) if parse_name(e["name"])[1] >= cut]


def _utc(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)


def latency_minutes(written_utc: str, first_event_utc: str) -> float:
    """Minutes from a Muse write to the day's first game; positive = the file landed before the first game."""
    return round((_utc(first_event_utc) - _utc(written_utc)).total_seconds() / 60, 1)


def parse_heartbeat(text: str, now: datetime, hours: int = 96) -> list:
    """UTC stamps (sorted, ``...Z``) of Muse's ``snapshot`` jobs in the last ``hours`` hours, from the archive's HEARTBEAT.md
    (lines ``<ts> <job-id> <kind> ...``). Other kinds (queue jobs) and malformed lines are ignored; a future stamp is dropped."""
    cut, out = now - timedelta(hours=hours), []
    for line in text.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[2] == "snapshot" and _UTC_RE.match(parts[0]):
            t = _utc(parts[0])
            if cut <= t <= now:
                out.append(parts[0])
    return sorted(out)
