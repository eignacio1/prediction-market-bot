"""W178.3: what an absent player is worth, and the margin and total shift that follows.

A player's value is points per 100 possessions above average, offence ``o`` and defence ``d`` (positive prevents points): ridge
plus-minus on stints, shrunk toward a box-score value. ``ridge`` and ``absence_features`` are the fitting code the study uses;
``shift`` reads the committed values file and tonight's out list, so the study and the live path price an absence with one formula.
Spec and results: ``12_EXPLORATORY/nba_player_value/``. Nothing here places an order."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable, Mapping, Optional, Sequence

import numpy as np

from prediction_market_bot.nba_engine import who_plays as WP

VALUES_PATH = Path(__file__).resolve().parents[3] / "12_EXPLORATORY" / "nba_player_value" / "player_values.json"
VERSION = "player_value-1"
DECAY = 0.5                    # weight of an earlier season, per season back
BOX_SHRINK_MIN = 500.0         # minutes at which the box value counts as much as replacement
TOP_OUTSIDE = 9                # replacement = players outside their team's top nine in minutes


def box_blend(box_value: float, minutes: float, replacement: float) -> float:
    w = minutes / (minutes + BOX_SHRINK_MIN)
    return w * box_value + (1.0 - w) * replacement


def ridge(gram: np.ndarray, rhs: np.ndarray, prior: np.ndarray, lam: float, n_free: int) -> np.ndarray:
    """Solve (X'WX + L) b = X'Wy + L prior, where L is ``lam`` on every coefficient after the first ``n_free``."""
    pen = np.full(len(rhs), float(lam))
    pen[:n_free] = 1e-9
    a = gram.copy()
    a[np.diag_indices_from(a)] += pen
    return np.linalg.solve(a, rhs + pen * prior)


def absence_features(home_out: Sequence[tuple], away_out: Sequence[tuple], replacement: Mapping, pace: float) -> dict:
    """From each side's players out as ``(minutes, o, d)`` (``o``/``d`` None = unknown, worth replacement):
    ``x``/``z`` for the margin (value and minutes missing, away less home) and ``xt``/``zt`` for the total (both sides)."""
    side = {}
    for name, out in (("home", home_out), ("away", away_out)):
        v = s = m = 0.0
        for minutes, o, d in out:
            f = float(minutes) / 48.0
            m += f
            if o is None or d is None:
                continue
            v += f * ((o + d) - (replacement["o"] + replacement["d"]))
            s += f * ((o - d) - (replacement["o"] - replacement["d"]))
        side[name] = (v, s, m)
    h, a = side["home"], side["away"]
    k = pace / 100.0
    return {"x": k * (a[0] - h[0]), "z": a[2] - h[2], "xt": k * (h[1] + a[1]), "zt": h[2] + a[2]}


def apply_weights(f: Mapping, weights: Mapping) -> tuple:
    (a, b), (c, e) = weights["margin"], weights["total"]
    return a * f["x"] + b * f["z"], c * f["xt"] + e * f["zt"]


def load_values(path: Path = VALUES_PATH) -> dict:
    return json.loads(Path(path).read_text())  # ledger-read-ok: one small versioned table in git


def _out_lists(who, home: str, away: str) -> Optional[dict]:
    """Either ``who_plays``' ``meta["who_out"]`` ({"home": [{name, minutes}], ...}) or its saved stamp body
    ({"out": {team: [[name, minutes, status]]}}); None when a side is missing."""
    if isinstance(who, str):
        who = json.loads(who)
    out = {}
    for side, team in (("home", home), ("away", away)):
        rows = (who["out"] if "out" in who else who)[team if "out" in who else side]
        out[side] = [(r["name"], r["minutes"]) if isinstance(r, Mapping) else (r[0], r[1]) for r in rows]
    return out


def price_out(out: Iterable[tuple], values: Mapping) -> list:
    """[(name, minutes)] -> [(minutes, o, d)] from the values file."""
    players = values["players"]
    rows = []
    for name, minutes in out:
        p = players.get(WP.norm_name(name))
        rows.append((minutes, None, None) if p is None else (minutes, p["o"], p["d"]))
    return rows


def shift(home: str, away: str, game_date: str, as_of, inputs: Mapping, values: Optional[Mapping] = None) -> dict:
    """{"margin": points to add to home less away, "total": points to add to the total, "why": one sentence}. Never raises.

    Reads ``inputs["who_out"]``: ``who_plays``' out list for this game. Without it, or without the values file, both are 0."""
    zero = lambda why: {"margin": 0.0, "total": 0.0, "why": why}
    try:
        who = (inputs or {}).get("who_out")
        if not who:
            return zero("No out list for this game, so no player value is applied.")
        if values is None:
            values = load_values()
        if str(game_date)[:10] <= values["as_of"]:
            return zero(f"The player values run through {values['as_of']}, which is not before this game.")
        out = _out_lists(who, home, away)
        f = absence_features(price_out(out["home"], values), price_out(out["away"], values), values["replacement"], values["pace"])
        margin, total = apply_weights(f, values["weights"])
        names = [n for side in ("home", "away") for n, _ in out[side]]
        unknown = sum(WP.norm_name(n) not in values["players"] for n in names)
        if not names:
            return zero("Nobody is listed out.")
        why = f"{len(names)} out ({unknown} unrated, priced as replacement); values through {values['as_of']}."
        return {"margin": round(float(margin), 3), "total": round(float(total), 3), "why": why}
    except Exception as exc:  # the caller is a live pricing path: a bad input prices as no information
        return zero(f"Player value not applied: {type(exc).__name__}: {exc}"[:200])
