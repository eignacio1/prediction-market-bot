"""W151.5: NBA engine v4 + PAM — each team's rotation archetype mix as a factor class INSIDE the game means. BUILT OFF.

v4 (``engine_v4``, EXP-NBAMATCHUP-001, pre-registered, flag ``PM_NBA_V4`` OFF waiting on box memory, B-141) is imported and not edited.
This file adds one more factor class on top of v4's means: the archetype mix of each team's EXPECTED rotation, point in time.

  inputs   ``nba_pam_inputs.rotation`` (the team's top-10 by mean minutes over its last 10 previous games, nothing that started less than
           4 h before the row) -> NBA.com ids by normalised name (``name_map``) -> ``PamSplits.lineup_mix`` (the PIT record in force that
           day, ``effective_from <= D`` and ``recorded_at <= D``) -> minutes-weighted share of the four role families
           (creator / wing / big / role). ``role`` is the remainder and is left out (shares sum to 1).
  factors  home - away share of creator, wing, big shift the MARGIN; home + away share shifts the TOTAL. 6 columns.
  fit      ridge on the residual of the v4 means over PAM-covered TRAINING games only, ``K_RIDGE`` pseudo-games of shrinkage toward 0
           (the same idea as v4's K = 10 / the PAM-5 40-game prior: thin evidence shrinks to "no shift"). hca, tbias, SDs, Platt stay v4's.
  missing  a team with fewer than ``MIN_COVERED`` classified rotation players has no mix; the game gets NO PAM shift (the factor is 0,
           i.e. exactly v4's price), never a guess.

Not an engine that prices anything by itself, and not reachable from the router: ``enabled()`` is False unless ``PM_NBA_V4_PAM`` is set,
and no caller in ``src/`` imports this module. ``pam_nba_mass_tier`` (the season-end archetypes) is deliberately NOT wired: its records
are stamped after the 2025-26 season ended, so any 2025-26 score using them reads the future (RESULT_W110_2 limit 2, same defect). The
point-in-time asset ``pam_nba_pit_archetypes`` is the one this reads.
"""
from __future__ import annotations

import os
from typing import Dict, Iterable, Mapping, Optional, Sequence, Tuple

import numpy as np

from prediction_market_bot.decision_trees import nba_pam_inputs as npi
from prediction_market_bot.decision_trees import pam_splits as ps
from prediction_market_bot.nba_engine import who_plays as WP
from prediction_market_bot.nba_engine import engine_v2 as V, engine_v3 as V3

# v4 is imported inside ``v4_params`` only: it pulls pandas, and the NBA late re-price (W177.1) runs on the small box without it.
V4_NAMES = ("d_mix", "s_mix", "d_perim", "s_perim", "d_int", "s_int", "s_pace")   # == engine_v4.NAMES (tested)

FLAG = "PM_NBA_V4_PAM"
FAMILIES = ("creator", "wing", "big")      # the fourth family, "role", is the remainder
K_RIDGE = 100.0                            # pseudo-games of shrinkage toward "no shift"
MIN_COVERED = ps.MIN_COVERED               # classified rotation players a team needs before it has a mix

FACTORS: Dict[str, Tuple[str, str]] = {
    **{f"d_pam_{f}": ("margin", f"home - away minutes-weighted share of {f}-family players in the expected rotation") for f in FAMILIES},
    **{f"s_pam_{f}": ("total", f"home + away share of {f}-family players in the expected rotation") for f in FAMILIES},
}
NAMES = tuple(FACTORS)


def load_pam() -> Optional[ps.PamSplits]:
    """The point-in-time NBA archetype index (``qualitative_data/pam_pit/nba/records.jsonl``); None when the file is absent."""
    from pathlib import Path
    return ps.load_pit("NBA", str(Path(__file__).resolve().parents[3] / "qualitative_data" / "pam_pit"))


def enabled() -> bool:
    return os.environ.get(FLAG, "").strip().lower() in ("1", "true", "on", "yes")


def team_mix(pam: ps.PamSplits, players: Optional[Sequence], as_of) -> Optional[Dict[str, float]]:
    """{family: share} of one team's rotation ``[(NBA.com id, minutes), ...]`` on ``as_of``, or None (too few classified players)."""
    mix, n = pam.lineup_mix(players, as_of)
    if n < MIN_COVERED or not mix:
        return None
    return {f: float(mix.get(f, 0.0)) for f in FAMILIES}


def rotation_ids(by_team: dict, team, row_ts, name_map: Mapping[str, str]) -> Optional[list]:
    """[(NBA.com id, mean minutes)] for the team's expected rotation at ``row_ts``: ``nba_pam_inputs.rotation`` then its name bridge."""
    rot = npi.rotation(by_team, team, row_ts)
    return None if rot is None else [(name_map[npi._norm(n)], m) for _p, n, m in rot if npi._norm(n) in name_map]


def pam_x(home: Optional[Mapping[str, float]], away: Optional[Mapping[str, float]]) -> Dict[str, float]:
    """The six factor values for one game; {} (no shift) unless BOTH teams have a mix."""
    if home is None or away is None:
        return {}
    out = {}
    for f in FAMILIES:
        out[f"d_pam_{f}"] = home[f] - away[f]
        out[f"s_pam_{f}"] = home[f] + away[f]
    return out


def game_x(by_team: dict, pam: ps.PamSplits, name_map: Mapping[str, str], home_team, away_team, row_ts, as_of) -> Dict[str, float]:
    """PAM factor values for one game, from rows that started before ``row_ts`` and PAM records known on ``as_of`` only."""
    h = team_mix(pam, rotation_ids(by_team, home_team, row_ts, name_map), as_of)
    a = team_mix(pam, rotation_ids(by_team, away_team, row_ts, name_map), as_of)
    return pam_x(h, a)


def fit_shifts(resid_margin: np.ndarray, resid_total: np.ndarray, cols: Mapping[str, np.ndarray], k: float = K_RIDGE) -> dict:
    """Ridge shifts on TRAINING residuals of the v4 means. ``cols`` hold NaN for a game with no PAM factors (it is left out of the fit).
    The penalty is ``k`` pseudo-games of each factor's own variance, so a column with no spread gets no shift."""
    x = np.column_stack([np.asarray(cols[f], float) for f in NAMES])
    ok = np.isfinite(x).all(axis=1)
    cen = {f: float(x[ok, i].mean()) for i, f in enumerate(NAMES)}
    xc = x[ok] - np.array([cen[f] for f in NAMES])
    out = {"centers": cen, "n_train_games": int(ok.sum()), "k_ridge": float(k)}
    for tag, y, names in (("margin", resid_margin, [f for f in NAMES if FACTORS[f][0] == "margin"]),
                          ("total", resid_total, [f for f in NAMES if FACTORS[f][0] == "total"])):
        idx = [NAMES.index(f) for f in names]
        X = xc[:, idx]
        yy = np.asarray(y, float)[ok]
        yy = yy - yy.mean()
        pen = k * X.var(axis=0)
        beta = np.linalg.solve(X.T @ X + np.diag(pen), X.T @ yy) if len(yy) else np.zeros(len(idx))
        out["shift_" + tag] = {f: float(b) for f, b in zip(names, beta)}
    return out


def shift_means(art: Mapping, x: Mapping[str, float]) -> Tuple[float, float]:
    """(margin shift, total shift) the PAM class adds to v4's means for one game; (0, 0) when the game has no PAM factors."""
    if not x:
        return 0.0, 0.0
    c = art["centers"]
    dm = sum(b * (x[f] - c[f]) for f, b in art["shift_margin"].items())
    dt = sum(b * (x[f] - c[f]) for f, b in art["shift_total"].items())
    return float(dm), float(dt)


def v4_params(frame, v4_cols: Iterable[str] = V4_NAMES) -> Tuple[V.V2Params, V3.Centers]:
    """v4's matchup recipe refit on a TRAINING frame (``engine_v4.training_frame`` output, already cut): hca / tbias / SDs and the seven
    matchup shifts. The frozen artifact is not used because it was fitted through 2026-04-13, i.e. on the games this block scores."""
    from prediction_market_bot.nba_engine import engine_v4 as V4   # v4 imported, never edited
    V4.assert_training_frame(frame)
    names = list(v4_cols)
    cols = {f: frame[f].to_numpy(float) for f in names}
    cen = V3.fit_centers(cols)
    mu_h = (frame["mu_poss"] * frame["ppp_h"] / 100.0).to_numpy()
    mu_a = (frame["mu_poss"] * frame["ppp_a"] / 100.0).to_numpy()
    mf = [f for f in names if V4.FACTORS[f][0] == "margin"]
    tf = [f for f in names if V4.FACTORS[f][0] == "total"]
    p = V.fit_params(mu_h, mu_a, frame["home_pts"].to_numpy(), frame["away_pts"].to_numpy(), {f: cols[f] - cen.mean[f] for f in names}, mf, tf)
    return p, cen


def means(p: V.V2Params, cen: V3.Centers, row: Mapping, art: Optional[Mapping] = None, x_pam: Optional[Mapping[str, float]] = None) -> Tuple[float, float]:
    """(mean margin, mean total) of one game: v4's, plus the PAM shift when ``art`` and ``x_pam`` are given."""
    mu_h, mu_a = row["mu_poss"] * row["ppp_h"] / 100.0, row["mu_poss"] * row["ppp_a"] / 100.0
    # W177.1: who_plays' four player factors travel on the row when known; a factor that is absent adds no shift.
    x = {f: row[f] for f in V4_NAMES}
    x.update({f: row[f] for f in WP.FACTORS if f in row})
    m, t = V3.game_means(p, cen, mu_h, mu_a, x)
    if art is not None:
        dm, dt = shift_means(art, x_pam or {})
        m, t = m + dm, t + dt
    # W178.4: the season pieces' weighted sum travels on the row when PM_NBA_SEASON_SHIFTS is on; absent adds nothing.
    return m + row.get("season_margin", 0.0), t + row.get("season_total", 0.0)


def p_home(p: V.V2Params, m: float, t: float) -> float:
    """P(home wins) from the means, with the params' Platt step (v4's, identical for both variants)."""
    return V.calibrated(p, "ml", V.raw_prob(p, "ml", m, t, 1))
