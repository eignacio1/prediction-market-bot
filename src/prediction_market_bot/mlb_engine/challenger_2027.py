"""W180.4: the 2027 MLB challenger. From a game's plate-appearance odds to every price, off ONE frozen file.

Applies: ten-season park effect on game totals (team strength removed, shrunk, restarted on a rebuild); the two
game-mean equations (expected margin and total of the simulation, each side's moving rating, each starter's recent
strikeout change, park in the total); one tilted score distribution for every game and team price; hitter prices from
`player_trips.simulate_players`. Does not apply: weather, umpire, bullpen availability, market prices (never an input).
Logging only: nothing here places an order, and nothing schedules it.
"""
from __future__ import annotations

import gzip
import hashlib
import json
from pathlib import Path
from typing import Dict, Tuple

import numpy as np
import pandas as pd

from prediction_market_bot.mlb_engine import player_trips as pt

LOG_NAME = "challenger_2027.jsonl"
VERSION = "MLB-CH27-v1"
RIDGE_TEAM = 20.0           # team-game rows of shrinkage on each offence and defence term
MIN_GAMES_TAU = 100         # parks with fewer team-games do not set the between-park variance
# first season of a new shape at the same venue id (moves get a new id). From team announcements / press; not measured.
PARK_CHANGES = {2: (2022, 2025),      # Camden Yards left field out, then partly back
                7: (2026,),           # Kauffman fences in
                14: (2023,),          # Rogers Centre
                2394: (2023,),        # Comerica Park
                2395: (2020,),        # Oracle Park
                4169: (2020,)}        # loanDepot park
N_SIMS = 2000
LINES = ("p_h1", "p_h2", "p_tb2", "p_hr1", "p_k1")


# ---------------------------------------------------------------- park

def build_of(venue_id: int, season: int) -> Tuple[int, int]:
    return int(venue_id), sum(season >= y for y in PARK_CHANGES.get(int(venue_id), ()))


def season_park_fit(g: pd.DataFrame) -> pd.DataFrame:
    """One season: runs by a team in a game = level + offence + defence(opponent) + home + venue. Returns per venue the
    effect in runs per team-game against the game-weighted average venue, its variance and its team-game count."""
    teams = sorted(set(g.home_id) | set(g.away_id))
    venues = sorted(set(g.venue_id))
    t = {x: i for i, x in enumerate(teams)}
    v = {x: i for i, x in enumerate(venues)}
    nt, nv, G = len(teams), len(venues), len(g)
    X, y = np.zeros((2 * G, 2 + 2 * nt + nv)), np.zeros(2 * G)
    for half, (off, opp, runs) in enumerate((("home_id", "away_id", "home_runs"), ("away_id", "home_id", "away_runs"))):
        rows = np.arange(G) + half * G
        X[rows, 0] = 1.0
        X[rows, 1] = 1.0 - half
        X[rows, 2 + g[off].map(t).to_numpy()] = 1.0
        X[rows, 2 + nt + g[opp].map(t).to_numpy()] = 1.0
        X[rows, 2 + 2 * nt + g.venue_id.map(v).to_numpy()] = 1.0
        y[rows] = g[runs].to_numpy(float)
    pen = np.full(X.shape[1], 1e-6)
    pen[2:2 + 2 * nt] = RIDGE_TEAM
    A = np.linalg.inv(X.T @ X + np.diag(pen))
    coef = A @ (X.T @ y)
    s2 = float(((y - X @ coef) ** 2).sum() / max(len(y) - nt * 2 - nv, 1))
    n = X[:, 2 + 2 * nt:].sum(0)
    C = np.zeros((nv, X.shape[1]))
    C[:, 2 + 2 * nt:] = np.eye(nv) - n[None, :] / n.sum()
    var = s2 * np.einsum("ij,jk,ik->i", C @ A, X.T @ X, C @ A)
    return pd.DataFrame({"venue_id": venues, "effect": C @ coef, "var": var, "n": n})


def park_effects(schedule: pd.DataFrame, before: int) -> pd.DataFrame:
    """Park effect on a game's TOTAL runs for the build each venue has in season `before`, from earlier seasons only."""
    s = schedule[(schedule.season < before) & (schedule.innings_scheduled == 9)]
    fits = []
    for season, g in s.groupby("season"):
        f = season_park_fit(g)
        f["build"] = [build_of(x, int(season))[1] for x in f.venue_id]
        fits.append(f)
    d = pd.concat(fits, ignore_index=True)
    d["w"] = 1.0 / d["var"]
    d["we"] = d.w * d.effect
    p = d.groupby(["venue_id", "build"], as_index=False).agg(w=("w", "sum"), we=("we", "sum"), n=("n", "sum"),
                                                              seasons=("w", "size"))
    p["raw"], p["var"] = p.we / p.w, 1.0 / p.w
    big = p[p.n >= MIN_GAMES_TAU]
    tau2 = max(float(np.average(big.raw ** 2 - big["var"], weights=big.n)), 1e-6)
    p["shrink"] = tau2 / (tau2 + p["var"])
    p["effect_total"] = 2.0 * p["shrink"] * p.raw
    p["raw_total"] = 2.0 * p.raw
    current = [build_of(x, before)[1] for x in p.venue_id]
    return p[p.build == np.array(current)][["venue_id", "build", "seasons", "n", "raw_total", "shrink", "effect_total"]]


def park_map(effects: pd.DataFrame) -> Dict[int, float]:
    """venue id -> runs added to the total; a venue or rebuild not listed reads 0 at the caller."""
    return {int(v): float(e) for v, e in zip(effects.venue_id, effects.effect_total)}


# ---------------------------------------------------------------- the two game means

def design(d: pd.DataFrame, park: bool = True) -> Tuple[np.ndarray, np.ndarray]:
    """Columns: exp_home, exp_away, r_off_h/a, r_def_h/a, d_k_h/a, park_total."""
    d_h, d_a = d.d_k_h.fillna(0.0), d.d_k_a.fillna(0.0)
    m = [np.ones(len(d)), d.exp_home - d.exp_away, (d.r_off_h + d.r_def_a) - (d.r_off_a + d.r_def_h), d_h - d_a]
    t = [np.ones(len(d)), d.exp_home + d.exp_away, d.r_off_h + d.r_def_a + d.r_off_a + d.r_def_h, d_h + d_a]
    if park:
        t.append(d.park_total)
    return np.column_stack(m).astype(float), np.column_stack(t).astype(float)


def fit_game_equations(d: pd.DataFrame, park: bool = True) -> dict:
    """Least squares on results. `d` also has home_runs, away_runs; rows must be games already played."""
    xm, xt = design(d, park)
    cm = np.linalg.lstsq(xm, (d.home_runs - d.away_runs).to_numpy(float), rcond=None)[0]
    ct = np.linalg.lstsq(xt, (d.home_runs + d.away_runs).to_numpy(float), rcond=None)[0]
    return {"margin": cm.tolist(), "total": ct.tolist(), "park": park, "games": len(d)}


def game_means(eq: dict, d: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
    xm, xt = design(d, eq["park"])
    return xm @ np.array(eq["margin"]), xt @ np.array(eq["total"])


# ---------------------------------------------------------------- one game, every price

def price_game(frozen: dict, P: np.ndarray, bf_mean: np.ndarray, game: dict, seed: int, n: int = N_SIMS) -> dict:
    """`P`, `bf_mean` as `pa_model.game_inputs` (without the home factor, applied here). `game` holds r_off_h/a,
    r_def_h/a, d_k_h/a and venue_id."""
    cum = np.asarray(frozen["transition_cum"])
    removal, factor = np.asarray(frozen["removal"]), np.asarray(frozen["home_factor"])
    s = pt.simulate_players(pt.apply_home(P, factor), bf_mean, cum, n, seed, removal)
    row = pd.DataFrame([{**{k: game[k] for k in ("r_off_h", "r_off_a", "r_def_h", "r_def_a", "d_k_h", "d_k_a")},
                         "exp_home": s["home_runs"].mean(), "exp_away": s["away_runs"].mean(),
                         "park_total": float(frozen["park"].get(str(int(game["venue_id"])), 0.0))}])
    margin, total = game_means(frozen["equations"], row)
    dist = pt.tilt(pt.joint_hist(s["home_runs"], s["away_runs"]), float(margin[0]), float(total[0]))
    hitters = {"p_h1": (s["hits"] >= 1).mean(0), "p_h2": (s["hits"] >= 2).mean(0), "p_tb2": (s["tb"] >= 2).mean(0),
               "p_hr1": (s["hrs"] >= 1).mean(0), "p_k1": (s["ks"] >= 1).mean(0), "exp_pa": s["pa"].mean(0)}
    return {"margin": float(margin[0]), "total": float(total[0]), "sim_home": float(row.exp_home[0]),
            "sim_away": float(row.exp_away[0]), "park_total": float(row.park_total[0]),
            "prices": pt.game_prices(dist), "hitters": hitters}


# ---------------------------------------------------------------- the frozen file

def write_frozen(path: Path, frozen: dict) -> str:
    """Deterministic bytes (sorted keys, no timestamp); returns their sha256."""
    body = json.dumps(frozen, sort_keys=True, separators=(",", ":")).encode()
    with open(path, "wb") as f, gzip.GzipFile(filename="", fileobj=f, mode="wb", mtime=0) as z:
        z.write(body)
    # ledger-read-ok: frozen coefficient file, fixed size, never a ledger
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def load_frozen(path: Path, expect_sha: str = "") -> dict:
    """Refuses a file whose hash is not the one asked for."""
    # ledger-read-ok: frozen coefficient file, fixed size, never a ledger
    raw = Path(path).read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if expect_sha and sha != expect_sha:
        raise ValueError(f"frozen file {path} has sha256 {sha}, expected {expect_sha}")
    out = json.loads(gzip.decompress(raw))
    out["sha256"] = sha
    return out
