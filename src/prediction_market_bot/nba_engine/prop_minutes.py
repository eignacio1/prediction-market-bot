"""W179.2: tonight's expected minutes for one NBA player-prop row, given who is listed out. LOGGED ONLY: nothing here prices,
sizes, routes or places. Switch ``PM_PROPS_TONIGHT``, default OFF.

The rule and its four weights are the ones judged on 2025-26 (12_EXPLORATORY/nba_props_179, FIT.json and JUDGE.json): season
minutes, last five games, this player's share of the listed-out teammates' minutes, and the minutes listed out in the same
position. "Out" is the last injury report at least 4 hours before tip. No report is an error on the row, never "nobody out".
"""
from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np

SWITCH = "PM_PROPS_TONIGHT"
COEF = (0.236222109001315, 0.3952092106859982, 0.5827310994208824, 0.029660489116601307, 0.026308668052846443)
ROLE_TABLE = Path("data") / "reference" / "nba_shot_matchup_2025_26.json"


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() == "on"


def expected(rotation: list, out: set, roles: dict, player: str) -> dict:
    """``rotation``: [(name, [minutes of each earlier game, oldest first])]; ``out``: rotation names listed out."""
    season = {n: float(np.mean(m)) for n, m in rotation}
    if player in out:
        return {"listed_out": True, "season_min": round(season[player], 2)}
    role = {n: roles.get(n) or "F" for n in season}
    gone = [n for n in season if n in out]
    vacated = sum(season[n] for n in gone)
    share = season[player] / sum(v for n, v in season.items() if n not in out)
    x = (1.0, season[player], float(np.mean(dict(rotation)[player][-5:])), vacated * share,
         sum(season[n] for n in gone if role[n] == role[player]))
    return {"exp_min": round(float(np.clip(np.dot(COEF, x), 1.0, 44.0)), 2), "season_min": round(season[player], 2),
            "teammates_out": len(gone), "vacated_min": round(vacated, 2), "role_default": player not in roles}


def row_fn(forecaster, root: Path, now, parse, initial, surname):
    """None when the switch is OFF; else ``fn(ticker) -> dict`` for ``row_extra_for``. A failure is a reason on the row."""
    if not enabled():
        return None
    from ..c1_signal_ingestion.nba_injury_reports import InjurySnapshots, norm_name
    from .who_plays import match
    snaps = InjurySnapshots(root / "data" / "raw" / "nba_injury")
    try:
        table = json.loads((root / ROLE_TABLE).read_text())["players"]  # ledger-read-ok: a small tracked role table, not a ledger
    except (OSError, ValueError, KeyError):
        table = {}

    def fn(ticker: str) -> dict:
        try:
            p = parse(ticker)
            tip = forecaster.tip_for(p) if p else None
            if tip is None:
                return {"error": "no_tip"}
            names = [n for _, n, _ in forecaster.roster(p["team"], p["game_date"])]
            hits = [n for n in names if initial(n) == p["initial"] and surname(n) == p["surname"]]
            if len(hits) != 1:
                return {"error": "name_not_matched"}
            report = snaps.snapshot(tip, now)[0]
            if not report:
                return {"error": "no_injury_report"}
            out = {n for n, status in match(names, report).items() if status == "Out"}
            roles = {n: table[norm_name(n)]["role"] for n in names if norm_name(n) in table}
            rotation = [(n, [r["min"] for d, r in sorted(forecaster.pl[(p["team"], n)], key=lambda v: v[0])
                             if d < p["game_date"]]) for n in names]
            return expected(rotation, out, roles, hits[0])
        except Exception as e:  # noqa: BLE001  (never a lost row)
            return {"error": f"{type(e).__name__}: {e}"[:120]}

    return fn
