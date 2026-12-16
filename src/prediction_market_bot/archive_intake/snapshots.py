"""Muse daily snapshot families: what each one is, who reads it, and the vendored copy on the box (W153.5, B-134).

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
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

ARCHIVE_REPO = "eignacio1/sports-intel-archive"
KEY = "PM_MUSE_SNAPSHOT_VENDOR"
FAMILIES_KEY = "PM_MUSE_SNAPSHOT_FAMILIES"  # W159.3: comma list "sport:kind" (e.g. "nba:refs") that opts a NEW family in; unset = none
DEFAULT_ON = frozenset({("nhl", "goalies"), ("nhl", "refs")})  # what KEY=on has meant since W153.5; every later family is OFF until named
ROOT = Path(__file__).resolve().parents[3]
VENDOR_ROOT = ROOT / "qualitative_data" / "archive_vendor" / "snapshots"
MANIFEST = "MANIFEST.json"
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
NAME_RE = re.compile(r"^(?P<kind>[a-z]+)-(?P<day>\d{4}-\d{2}-\d{2})\.jsonl$")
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
    ("nfl", "inactives"): Family("nfl", "inactives", ("game days",), None, "inactives; NO reader built (W159.3): at one run a day only 6 of 27 past games had inactives before kickoff; "
                                 "the box has its own injury snapshots (nfl_injury_snapshot cron) feeding passyds_model's QB gate"),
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
    d = Path(root or VENDOR_ROOT) / sport
    return d if d.is_dir() and not verify(d) else None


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
        if e.get("type") == "file" and p and p[0] in kinds and (sport, p[0]) in FAMILIES:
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


def build_manifest(sha: str, files: dict) -> dict:
    """``files`` = {relative path: bytes}. Deterministic: sorted, no clock."""
    if not SHA_RE.match(sha):
        raise ValueError("the archive pin must be a full 40-hex commit SHA")
    ents = []
    for rel in sorted(files):
        rows, lo, hi = snapshot_range(files[rel])
        ents.append({"path": rel, "bytes": len(files[rel]), "sha256": sha256_bytes(files[rel]), "rows": rows, "snapshot_first": lo, "snapshot_last": hi})
    return {"archive_repo": ARCHIVE_REPO, "archive_sha": sha, "w": "W153.5", "built_off": f"read only when {KEY}=on",
            "point_in_time": "a row is usable only if snapshot_at_utc <= the decision row's ts_utc (nhl_depth.assert_pit)",
            "total_bytes": sum(e["bytes"] for e in ents), "files": ents}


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


def write_vendor(directory: Path, sha: str, files: dict) -> dict:
    """Write snapshot files (rel path -> bytes) and the manifest under ``directory`` only; refuses a path that escapes it or over the caps."""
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
    man = build_manifest(sha, files)
    (directory / MANIFEST).write_text(json.dumps(man, indent=2, sort_keys=True) + "\n")
    return man


def _utc(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)


def latency_minutes(written_utc: str, first_event_utc: str) -> float:
    """Minutes from a Muse write to the day's first game; positive = the file landed before the first game."""
    return round((_utc(first_event_utc) - _utc(written_utc)).total_seconds() / 60, 1)
