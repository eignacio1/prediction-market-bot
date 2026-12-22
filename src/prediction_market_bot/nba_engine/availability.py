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

import re
from dataclasses import replace
from datetime import datetime
from typing import Mapping, Optional, Sequence

from prediction_market_bot.nba_engine.joint import STATS, JointRoster

VERSION = "nba_availability_w168_4"
DEFAULT_VERSION = "none"
VERSIONS = (DEFAULT_VERSION, VERSION)
EPS = 1e-6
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
