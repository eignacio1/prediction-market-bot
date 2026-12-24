"""W177.5: the floor's effect on the REST of a game, as points to add to ``rest_of_game.draw_rest``.

The pre-game margin and total already hold team strength, so only a difference is added, per side:

    delta(x) = rho(x) * [V(five now) - V(usual available)]  +  [V(usual available) - V(usual)]

``x`` is seconds from now, ``rho`` how much of tonight's departure from the usual rotation is still there x seconds later (measured
2022-23..2024-25, ``12_EXPLORATORY/w177_5_nba_inplay/lineup_table.py``), ``usual available`` the rotation without anyone who fouled
out, with five-foul and long-absent players scaled down. ``V`` is (attack, defence) per possession from a dated floor book; a player
the book does not know is league average (0, 0). No five, or no usual rotation: that side adds nothing. Logged prices only.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Mapping, Optional

import numpy as np

DEFAULT_LINEUPS = Path(__file__).resolve().parents[3] / "12_EXPLORATORY" / "w177_5_nba_inplay" / "lineup_table.json"
CAP = 0.9                  # no player is expected on the floor more than this share of the time
REGULAR = 0.5              # the absence factor was measured on players who usually play at least this much
FOULED_OUT = 6


@lru_cache(maxsize=4)
def load_lineups(path: str = str(DEFAULT_LINEUPS)) -> dict:
    return json.loads(Path(path).read_text())  # ledger-read-ok: the static lineup-process table (~15 kB)


def margin_state(lineups: Mapping, margin: float) -> int:
    return int(np.searchsorted(lineups["state_edges"], abs(margin), side="right"))


def player_values(book: Mapping) -> dict:
    """{player id: (attack, defence)} per possession, role effects included."""
    return {pid: (p["off"] + sum(book["role_off"][r] for r in p["roles"]),
                  p["def"] + sum(book["role_def"][r] for r in p["roles"])) for pid, p in book["players"].items()}


def factors(lineups: Mapping, usual: Mapping, fouls: Mapping, off_secs: Mapping, period: int) -> dict:
    """{player: share multiplier} for those who fouled out, sit on five fouls, or have been off a long time."""
    out = {}
    for p, share in usual.items():
        n = fouls.get(p, 0)
        if n >= FOULED_OUT:
            out[p] = 0.0
            continue
        f = lineups["foul5_factor"] if n == FOULED_OUT - 1 else 1.0
        if share >= REGULAR:
            secs = [int(k.split("|")[0]) for k in lineups["absence"] if int(k.split("|")[1]) == period]
            run = max((s for s in secs if s <= off_secs.get(p, 0)), default=None)
            if run is not None:
                f = min(f, lineups["absence"][f"{run}|{period}"]["factor"])
        if f < 1.0:
            out[p] = f
    return out


def rotation(shares: Mapping, scale: Optional[Mapping] = None) -> dict:
    """Shares summing to five (none above CAP). With ``scale``, the named players are cut and their time goes to the others."""
    scale = scale or {}
    base = {p: s for p, s in shares.items() if s > 0}
    fixed = {p: min(CAP, base[p]) * scale[p] for p in base if p in scale}
    free = {p: s for p, s in base.items() if p not in scale}
    for _ in range(len(base) + 1):
        left, tot = 5.0 - sum(fixed.values()), sum(free.values())
        if tot <= 0 or left <= 0:
            break
        over = [p for p, s in free.items() if s * left / tot > CAP]
        if not over:
            return {**fixed, **{p: s * left / tot for p, s in free.items()}}
        for p in over:
            fixed[p] = CAP
            del free[p]
    return {**fixed, **{p: 0.0 for p in free}}


def side_delta(values: Mapping, usual: Mapping, five: Optional[list], out: set, scale: Mapping) -> tuple:
    """((five - available) as (attack, defence), (available - usual) as (attack, defence)). ``usual`` are raw shares before tonight,
    ``out`` those not playing at all. Empty usual rotation: zeros."""
    here = {p: s for p, s in usual.items() if p not in out}
    if not here:
        return (0.0, 0.0), (0.0, 0.0)
    want = rotation(here)
    avail = rotation(want, scale)

    def v(w: Mapping) -> np.ndarray:
        return sum((s * np.asarray(values.get(p, (0.0, 0.0))) for p, s in w.items()), np.zeros(2))

    now = np.zeros(2) if five is None else v({p: 1.0 for p in five}) - v(avail)
    return tuple(now), tuple(v(avail) - v(want))


class FloorPath:
    """``add(now_left, end_left)`` -> (margin points, total points) the floor adds between two clock readings (seconds of regulation
    left). ``home`` / ``away``: dicts with ``now``, ``rest`` (from side_delta), ``kind`` ('live' | 'break') and ``period`` (the period
    the five was seen in)."""

    def __init__(self, lineups: Mapping, intercept: float, total_mean: float, seconds_left: float, margin: float,
                 home: Mapping, away: Mapping) -> None:
        self.left = float(seconds_left)
        x = np.arange(0.0, self.left + 1.0)                      # seconds from now
        state = margin_state(lineups, margin)
        curves = []
        for s in (home, away):
            pre = f"{s['kind']}|{s['period']}|{state}|"
            pts = sorted((int(k[len(pre):]), v) for k, v in lineups["rho"].items() if k.startswith(pre))
            if pts:
                pts = [(0, 1.0 if s["kind"] == "live" else pts[0][1])] + pts
                rho = np.interp(x, [p[0] for p in pts], [p[1] for p in pts])
            else:
                rho = np.zeros_like(x)
            d = np.outer(rho, s["now"]) + np.asarray(s["rest"])           # (seconds, attack/defence)
            curves.append(d)
        h, a = curves
        per_sec = total_mean / (2.0 * intercept) / 2880.0                 # possessions per team per second
        dh, da = (h[:, 0] + a[:, 1]) * per_sec, (a[:, 0] + h[:, 1]) * per_sec
        self._x = x
        self._m = np.concatenate([[0.0], np.cumsum(((dh - da)[1:] + (dh - da)[:-1]) / 2.0)])
        self._t = np.concatenate([[0.0], np.cumsum(((dh + da)[1:] + (dh + da)[:-1]) / 2.0)])

    def add(self, now_left: float, end_left: float) -> tuple:
        lo, hi = self.left - now_left, self.left - end_left
        return (float(np.interp(hi, self._x, self._m) - np.interp(lo, self._x, self._m)),
                float(np.interp(hi, self._x, self._t) - np.interp(lo, self._x, self._t)))
