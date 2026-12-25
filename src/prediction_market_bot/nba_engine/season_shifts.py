"""W178.4: the one place the season pieces (form, stakes, player value) join the NBA engine's means. PM_NBA_SEASON_SHIFTS, default OFF;
needs PM_NBA_WHO_PLAYS. Each provider is ``shift(home, away, game_date, as_of, inputs) -> {"margin", "total", "why"}`` in its own module;
a module that is not there, raises or returns a non-number adds zero and says so. Weights are committed, all 0 until the window fits them.
Challenger rows only: nothing here touches an order or a size."""
from __future__ import annotations

import csv
import importlib
import json
import math
import os
from pathlib import Path
from typing import Mapping, Optional

from prediction_market_bot.io_jsonl import iter_lines

ROOT = Path(__file__).resolve().parents[3]
SWITCH = "PM_NBA_SEASON_SHIFTS"
PROVIDERS = (("form", "prediction_market_bot.nba_engine.team_form"), ("stakes", "prediction_market_bot.nba_engine.season_stakes"),
             ("value", "prediction_market_bot.nba_engine.player_value"))
WEIGHTS_PATH = ROOT / "data" / "reference" / "season_shift_weights.json"
RESIDUALS_PATH = ROOT / "data" / "reference" / "nba_residuals_2026_27.csv"
MORNING_NAME = "eng_morning.jsonl"                 # written beside the props box store (data/raw/nba_props on the server), never tracked


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() == "on"


def load_weights(path: Optional[Path] = None) -> tuple[dict, str]:
    """({provider: weight}, why). Unreadable or incomplete: every weight 0, and why."""
    path = path or WEIGHTS_PATH
    zero = {n: 0.0 for n, _ in PROVIDERS}
    try:
        raw = json.loads(Path(path).read_text())  # ledger-read-ok: a three-number committed file
        got = {n: float(raw["weights"][n]) for n in zero}
        if not all(math.isfinite(v) for v in got.values()):
            raise ValueError("not finite")
    except (OSError, ValueError, KeyError, TypeError) as e:
        return zero, f"weights unreadable ({type(e).__name__}): all 0"
    return got, ""


def _provider(module: str):
    return importlib.import_module(module).shift


def apply(home: str, away: str, game_date: str, as_of, inputs: Mapping, weights_path: Optional[Path] = None) -> dict:
    """{"margin", "total": the weighted sum; "pieces": {name: [margin, total, weight]} unweighted; "why": one sentence per piece}."""
    weights, bad = load_weights(weights_path)
    margin = total = 0.0
    pieces, why = {}, [bad] if bad else []
    for name, module in PROVIDERS:
        try:
            out = _provider(module)(home, away, game_date, as_of, inputs)
            m, t = float(out["margin"]), float(out["total"])
            if not (math.isfinite(m) and math.isfinite(t)):
                raise ValueError("not finite")
            said = str(out.get("why") or "no reason given")
        except Exception as e:                                   # a provider may not stop the board
            m = t = 0.0
            said = f"failed, adds 0 ({type(e).__name__})"
        pieces[name] = [m, t, weights[name]]
        margin += weights[name] * m
        total += weights[name] * t
        why.append(f"{name}: {said}")
    return {"margin": margin, "total": total, "pieces": pieces, "why": "; ".join(why)}


def record_morning(rec: Mapping, path: Path) -> None:
    """One line per morning build of a game: what the engine said before any season piece. The last line for a game wins."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps(dict(rec), sort_keys=True) + "\n")


def residuals(games_before: str, finals: Mapping, committed: Optional[Path] = None, morning: Optional[Path] = None) -> list:
    """This season's rows dated before ``games_before``, oldest first: the committed file, then the box's morning lines joined with their
    final score. ``finals`` is {(date, away, home): (margin, total)}; a game with no final is left out."""
    committed = committed or RESIDUALS_PATH
    out: dict = {}
    if Path(committed).is_file():
        with open(committed, newline="") as f:
            for r in csv.DictReader(f):
                out[(r["date"], r["away"], r["home"])] = {**r, **{k: float(r[k]) for k in ("eng_margin", "eng_total", "margin", "total")}}
    if morning is not None and Path(morning).is_file():
        late: dict = {}
        for line in iter_lines(morning):
            try:
                r = json.loads(line)
                late[(r["date"], r["away"], r["home"])] = r
            except (ValueError, KeyError, TypeError):
                continue
        for key, r in late.items():
            if key not in out and key in finals:
                out[key] = {**r, "margin": float(finals[key][0]), "total": float(finals[key][1])}
    return [out[k] for k in sorted(out) if k[0] < games_before]
