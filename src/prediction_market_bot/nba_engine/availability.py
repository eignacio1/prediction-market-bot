"""NBA availability input (W168.4): who plays, from a pre-game lineup snapshot, fed to the engine's minutes. Challenger only.

Source: Muse lineup snapshots (``qualitative_data/archive_vendor/snapshots/live/nba/lineups-*.jsonl``). Only a snapshot taken strictly
before ``as_of`` is read. out / ruled out -> 0; starter on a "Confirmed" side -> 1; "Expected" starter and day-to-day -> a measured
rate passed by the caller; a player the snapshot does not name is left unchanged.

The engine input is a ``joint.JointRoster``. ``apply`` returns it unchanged under the default version "none". Under w168_4 each
teammate gains ``LAMBDA[stat]`` of the volume the absent players vacate, split in proportion to his own share. An out player gets
(near) zero minutes and volume; a player with a partial probability keeps his own numbers, because Kalshi settles a non-appearing
player at a fair price, so his own price is conditional on playing. Rule fit: 12_EXPLORATORY/availability_pit/nba_score.py.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import replace
from datetime import datetime
from pathlib import Path
from typing import Mapping, Optional, Sequence

from prediction_market_bot.nba_engine.joint import STATS, JointRoster

VERSION = "nba_availability_w168_4"
DEFAULT_VERSION = "none"
VERSIONS = (DEFAULT_VERSION, VERSION)
EPS = 1e-6
SWITCH = "PM_NBA_AVAILABILITY"          # W169.3: default off; the lineup file read also needs PM_MUSE_SNAPSHOT_VENDOR + family nba:lineups
# 12_EXPLORATORY/availability_pit/w168_4_nba.json, frozen: share of vacated volume, and P(plays) for the two uncertain statuses (the
# observed rate over the scored snapshots, shrunk to the box-game prior with K = 20).
LAMBDA = {"min": 0.113166, "points": 0.215594, "rebounds": 0.199270, "assists": 0.257023, "threes": 0.180727}
RATES = {"projected": 0.99181, "day_to_day": 0.65241}
_SCRATCH = re.compile(r"- (?P<name>.+?) \((?P<team>[A-Z]{2,4})\) ruled out")


class LeakError(ValueError):
    """A snapshot stamped at or after ``as_of``."""


def _ts(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def latest_before(rows: Sequence[Mapping], game_id: str, as_of: datetime) -> Optional[Mapping]:
    """The game's last snapshot taken strictly before ``as_of``; None when there is none."""
    got = [r for r in rows if r.get("game_id") == game_id and _ts(r["snapshot_at_utc"]) < as_of]
    return max(got, key=lambda r: _ts(r["snapshot_at_utc"]), default=None)


def _name(entry) -> str:
    return str(entry.get("name") if isinstance(entry, Mapping) else entry).split(",")[0].strip()


def statuses(snap: Mapping, side: str, as_of: datetime) -> dict:
    """{player name: "out" | "confirmed" | "projected" | "day_to_day"} for one side ("home" / "away"). Out beats everything."""
    if _ts(snap["snapshot_at_utc"]) >= as_of:
        raise LeakError(f"snapshot {snap['snapshot_at_utc']} is not before {as_of.isoformat()}")
    out: dict = {}
    start = "confirmed" if str(snap.get(f"{side}_status") or "").lower() == "confirmed" else "projected"
    for n in snap.get(f"{side}_starters") or []:
        out[_name(n)] = start
    for n in (snap.get("day_to_day") or {}).get(side) or []:
        if out.get(_name(n)) != "confirmed":
            out[_name(n)] = "day_to_day"
    for n in (snap.get("out_list") or {}).get(side) or []:
        out[_name(n)] = "out"
    teams = str(snap.get("game_id") or "").rsplit("-", 3)[0].split("@")
    for line in snap.get("late_scratches") or []:
        m = _SCRATCH.search(str(line))
        if m and len(teams) == 2 and m["team"] == teams[side == "home"]:
            out[m["name"].strip()] = "out"
    return out


def play_probability(status: Optional[str], rates: Mapping[str, float]) -> Optional[float]:
    if status is None:
        return None
    return {"out": 0.0, "confirmed": 1.0}[status] if status in ("out", "confirmed") else float(rates[status])


def apply(roster: JointRoster, p: Sequence[Optional[float]], lam: Mapping[str, float], version: str = DEFAULT_VERSION,
          present_frac: Optional[Sequence[float]] = None) -> JointRoster:
    """``p``: play probability per roster player (None = not named). ``lam``: fitted share per stat and for "min".
    ``present_frac``: share of the trailing window each player appeared in; a long absence is already in teammates' averages."""
    if version not in VERSIONS:
        raise KeyError(f"unknown availability version {version!r}; known: {VERSIONS}")
    k = len(roster.players)
    if len(p) != k:
        raise ValueError("one probability (or None) per roster player")
    if version == DEFAULT_VERSION:
        return roster
    pp = [1.0 if x is None else min(max(float(x), 0.0), 1.0) for x in p]
    frac = [1.0] * k if present_frac is None else list(present_frac)

    def move(vals: Sequence[float], key: str) -> list:
        out = [EPS if pp[j] == 0.0 else float(vals[j]) for j in range(k)]
        for i in range(k):
            vac = (1.0 - pp[i]) * frac[i] * float(vals[i])
            if vac <= 0.0:
                continue
            others = [j for j in range(k) if j != i and pp[j] > 0.0]
            tot = sum(pp[j] * float(vals[j]) for j in others)
            for j in others:
                out[j] += lam[key] * vac * float(vals[j]) / tot if tot > 0 else 0.0
        return out

    return replace(roster, mpg=move(roster.mpg, "min"), mu={s: move(roster.mu[s], s) for s in STATS})


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() in ("on", "1", "true", "yes")


def lineup_rows(date: str, root: Optional[Path] = None) -> Optional[list]:
    """The date's vendored lineup rows; None while the vendored read is off or unverified, [] when there is no file for the date."""
    from prediction_market_bot.archive_intake import snapshots as S
    d = S.vendored_dir("nba", root=root, kind="lineups")
    if d is None:
        return None
    f = d / f"lineups-{date}.jsonl"
    if not f.is_file():
        return []
    with open(f) as fh:
        return games_from_player_rows([json.loads(x) for x in fh if x.strip()], date)


def games_from_player_rows(rows: Sequence[Mapping], date: str) -> list:
    """Muse's format from 2026-12-23 (one row per player: team, player, status confirmed / projected / out, full team names) as the one row per game
    the rest of this module reads. Other rows pass through. A side counts as confirmed only when all its listed starters are; a player whose team
    is neither side is dropped, never guessed."""
    from prediction_market_bot.archive_intake.nba_refs import TEAM_CODE
    from prediction_market_bot.c1_signal_ingestion import nba_current_season as CS, nba_ingest as NI
    out, games = [], {}
    for r in rows:
        away, home = TEAM_CODE.get(r.get("away_team")), TEAM_CODE.get(r.get("home_team"))
        if not (r.get("player") and r.get("team") and away and home):
            out.append(r)
            continue
        try:
            team = TEAM_CODE.get(r["team"], r["team"])  # GG-2176: Muse writes full names; codes pass through
            code = NI.kalshi_code(CS.ESPN_TO_NBA_ABBR.get(team, team))
        except NI.UnknownTeam:
            continue
        side = {away: "away", home: "home"}.get(code)
        status = str(r.get("status")).lower()
        if side is None or status not in ("confirmed", "projected", "out"):
            continue
        g = games.setdefault((r["snapshot_at_utc"], away, home), {
            "snapshot_at_utc": r["snapshot_at_utc"], "game_id": f"{away}@{home}-{date}", "away_starters": [], "home_starters": [],
            "away_status": "Confirmed", "home_status": "Confirmed", "out_list": {"away": [], "home": []}})
        if status == "out":
            g["out_list"][side].append(r["player"])
        else:
            g[f"{side}_starters"].append(r["player"])
            if status != "confirmed":
                g[f"{side}_status"] = "Expected"
    return out + list(games.values())


def game_snapshot(rows: Sequence[Mapping], away: str, home: str, date: str, as_of: datetime) -> Optional[Mapping]:
    """Latest starters-format snapshot of (away, home, date) strictly before ``as_of``; team codes are Kalshi's. Rows without the
    starters fields (markers; the status format announced from 12-23, whose fields are not specified) are never read."""
    from prediction_market_bot.c1_signal_ingestion import nba_current_season as CS, nba_ingest as NI
    mine = []
    for r in rows:
        m = re.match(r"(\w+)@(\w+)-(\d{4}-\d\d-\d\d)$", str(r.get("game_id") or ""))
        if not m or m[3] != date or "home_starters" not in r:
            continue
        try:
            a, h = (NI.kalshi_code(CS.ESPN_TO_NBA_ABBR.get(t, t)) for t in (m[1], m[2]))
        except NI.UnknownTeam:
            continue
        if (a, h) == (away, home):
            mine.append(r)
    return max((r for r in mine if _ts(r["snapshot_at_utc"]) < as_of), key=lambda r: _ts(r["snapshot_at_utc"]), default=None)


def adjust(roster: JointRoster, snap: Mapping, side: str, as_of: datetime, official_out: Sequence[str],
           present_frac: Sequence[float]) -> JointRoster:
    """``apply`` for one side. ``official_out``: names the props forecaster already zeroed and redistributed from the injury report,
    so here they get no minutes and vacate nothing a second time."""
    from prediction_market_bot.pregame_shadow.nba_player_points_forecaster import _initial, _norm_surname
    code = lambda n: _initial(n) + _norm_surname(n)
    st = {code(n): v for n, v in statuses(snap, side, as_of).items()}
    codes = [code(n) for n in roster.players]
    gone = {code(n) for n in official_out}
    p = [0.0 if c in gone else None if codes.count(c) != 1 else play_probability(st.get(c), RATES) for c in codes]
    frac = [0.0 if c in gone else f for c, f in zip(codes, present_frac)]
    return apply(roster, p, LAMBDA, VERSION, frac)
