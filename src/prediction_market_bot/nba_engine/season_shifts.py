"""W178.4: the one place the season pieces (form, stakes, player value) join the NBA engine's means. PM_NBA_SEASON_SHIFTS, default OFF;
needs PM_NBA_WHO_PLAYS. On, the engine's own coefficients also move to the
season file (W179.1: the recipe the pieces' weights were fitted against; the frozen v3/v4 artifacts are read elsewhere and never edited).
Margin and total each have their own weight per piece. Each provider is ``shift(home, away, game_date, as_of, inputs) -> {"margin", "total", "why"}`` in its own module;
a module that is not there, raises or returns a non-number adds zero and says so. Weights are committed.
Challenger rows only: nothing here touches an order or a size."""
from __future__ import annotations

import csv
import hashlib
import importlib
import json
import math
import os
from datetime import date, timedelta
from pathlib import Path
from typing import Mapping, Optional

from prediction_market_bot.io_jsonl import iter_lines

ROOT = Path(__file__).resolve().parents[3]
SWITCH = "PM_NBA_SEASON_SHIFTS"
PROVIDERS = (("form", "prediction_market_bot.nba_engine.team_form"), ("stakes", "prediction_market_bot.nba_engine.season_stakes"),
             ("value", "prediction_market_bot.nba_engine.player_value"),
             ("credit", "prediction_market_bot.nba_engine.player_credit"),   # W180.1: player worth on tonight's minutes, weight 0
             ("rest", "prediction_market_bot.nba_engine.season_shifts"))      # W179.1: ``shift`` below
WEIGHTS_PATH = ROOT / "data" / "reference" / "season_shift_weights.json"
RESIDUALS_PATH = ROOT / "data/reference/nba_residuals_2026_27_w179.csv"
COEFFS_PATH = ROOT / "data" / "reference" / "nba_coeffs_2027.json"
MORNING_NAME = "eng_morning.jsonl"                 # written beside the props box store (data/raw/nba_props on the server), never tracked


def enabled() -> bool:
    return os.environ.get(SWITCH, "").strip().lower() == "on"


def load_weights(path: Optional[Path] = None) -> tuple[dict, str]:
    """({provider: (margin weight, total weight)}, why). Unreadable or incomplete: every weight 0, and why."""
    path = path or WEIGHTS_PATH
    zero = {n: (0.0, 0.0) for n, _ in PROVIDERS}
    try:
        raw = json.loads(Path(path).read_text())["weights"]  # ledger-read-ok: a six-number committed file
        got = {n: (float(raw["margin"][n]), float(raw["total"][n])) for n in zero}
        if not all(math.isfinite(v) for pair in got.values() for v in pair):
            raise ValueError("not finite")
    except (OSError, ValueError, KeyError, TypeError) as e:
        return zero, f"weights unreadable ({type(e).__name__}): all 0"
    return got, ""


def load_coeffs(path: Optional[Path] = None) -> tuple[dict, dict, str]:
    """(V2Params fields, factor centers, sha) of the season coefficient file. Raises on a missing or altered file."""
    art = json.loads(Path(path or COEFFS_PATH).read_text())  # ledger-read-ok: a small committed coefficient file
    sha = art.pop("sha256")
    if hashlib.sha256(json.dumps(art, sort_keys=True, indent=1).encode()).hexdigest() != sha:
        raise ValueError("season coefficient file does not match its sha256")
    return art["params"], art["centers"], sha


def shift(home: str, away: str, game_date: str, as_of, inputs: Mapping) -> dict:
    """W179.1, the ``rest`` piece: margin points for a side that played the calendar day before, read off the box store's game dates.
    The two sizes are ``rest_points`` in the weights file. No total term (it did not pass). A day the box has not reached reads as rested."""
    pts = json.loads(Path(WEIGHTS_PATH).read_text())["rest_points"]  # ledger-read-ok: a small committed file
    before = (date.fromisoformat(str(game_date)[:10]) - timedelta(days=1)).isoformat()
    games = (inputs.get("games") or {}).values()
    if not games:
        return {"margin": 0.0, "total": 0.0, "why": "no rest term: no box games"}
    played = {t for g in games if str(g["date"])[:10] == before for t in (g["home"], g["away"])}
    margin = float(pts["home_b2b"]) * (home in played) + float(pts["away_b2b"]) * (away in played)
    tired = [t for t in (home, away) if t in played]
    said = f"{' and '.join(tired)} played the night before" if tired else f"neither played on {before}"
    return {"margin": margin, "total": 0.0, "why": f"{said} (box through {max(str(g['date'])[:10] for g in games)})."}


def _provider(module: str):
    return importlib.import_module(module).shift


def apply(home: str, away: str, game_date: str, as_of, inputs: Mapping, weights_path: Optional[Path] = None) -> dict:
    """{"margin", "total": the weighted sum; "pieces": {name: [margin, total, margin weight,
    total weight]} unweighted; "why": one sentence per piece}."""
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
        wm, wt = weights[name]
        pieces[name] = [m, t, wm, wt]
        margin += wm * m
        total += wt * t
        why.append(f"{name}: {said}")
    return {"margin": margin, "total": total, "pieces": pieces, "why": "; ".join(why)}


def record_morning(rec: Mapping, path: Path) -> None:
    """One line per morning build of a game: what the engine said before any season piece. The last line for a game wins."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "a") as f:
        f.write(json.dumps(dict(rec), sort_keys=True) + "\n")


def _row(r: Mapping) -> dict:
    """One committed row. The news columns (who-plays at an hour before tip) are what the weights were fitted against; the morning column
    holds no official report, so form read on it would count an absence a second time."""
    news = {k: r[k + "_news"] for k in ("eng_margin", "eng_total") if r.get(k + "_news") not in (None, "")}
    r = {**r, **news}
    return {**r, **{k: float(r[k]) for k in ("eng_margin", "eng_total", "margin", "total")}}


def residuals(games_before: str, finals: Mapping, committed: Optional[Path] = None, morning: Optional[Path] = None) -> list:
    """This season's rows dated before ``games_before``, oldest first: the committed file, then the box's morning lines joined with their
    final score. ``finals`` is {(date, away, home): (margin, total)}; a game with no final is left out."""
    committed = committed or RESIDUALS_PATH
    out: dict = {}
    if Path(committed).is_file():
        with open(committed, newline="") as f:
            for r in csv.DictReader(f):
                out[(r["date"], r["away"], r["home"])] = _row(r)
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
