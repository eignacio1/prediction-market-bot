"""NFL player-prop layer for same-game combos (W134.4, EXP-NFLCOMBO-002): one player stat given the GAME DRAW.

The board (``board_v2``) draws one joint (home margin, total) per game. A player stat is drawn conditionally on each support point of
that board: ``y | (home pts, away pts) ~ NegBin(mu, alpha)``, ``log mu = b0 + b1*log(rate + eps) + b2*log((own_pts+3)/25) +
b3*log((opp_pts+3)/25)`` where ``rate`` is the player's recency-weighted, shrunk per-game rate from nflverse player-week data (all
prior games, point-in-time). The combo probability is then ``sum over support of p(point) * prod over legs P(leg | point)``: legs are
independent GIVEN the game draw, so game-level dependence (shootouts lift every passer / receiver, blowouts lift rushers) is carried
exactly as the board carries it; nothing is multiplied as if independent across the game.

What is NOT in the draw (carried as flags on every combo that has a player leg): ``teammate_residual_correlation_unmodelled`` (two
receivers of one QB are conditionally independent here; in life a QB's good day is shared), ``same_player_cross_stat_unmodelled``,
``availability_unchecked`` (no injury or snap data; a player who sits is a 0 in life and a miss here), ``opponent_defense_unmodelled``.
A stat whose frozen holdout gate failed is disabled in the artifact and its legs stay ``unpriced``. Kalshi's strike convention is the
same as the game legs: ticker number N means ``>= N``.
"""
from __future__ import annotations

import copy
import os
import hashlib
import json
import math
import re
import unicodedata
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
from scipy.special import betainc

from prediction_market_bot.nfl_engine import playoffs

MODEL_ID = "nfl_player_layer_v1"
HALFLIFE = 6.0       # games, exponential weighting (same as passyds_model)
SHRINK_K = 4.0       # pseudo-games toward the position prior
MAX_WEEKS_STALE = 4  # last game more than 4 weeks before the newest week in the cache -> unpriced
MIN_PRIOR = 3        # fewer prior games -> cold start, unpriced
PTS_C = 3.0
PTS_SCALE = 25.0

# series -> stat key. ``cols`` are summed; ``topk`` = how many players per team-game (by prior rate) the fit and the gate cover.
STATS = {
    "PASSYDS": dict(cols=("passing_yards",), topk=1), "PASSTDS": dict(cols=("passing_tds",), topk=1),
    "PASSATT": dict(cols=("attempts",), topk=1), "PASSCOMP": dict(cols=("completions",), topk=1),
    "PASSINT": dict(cols=("passing_interceptions",), topk=1),
    "RSHYDS": dict(cols=("rushing_yards",), topk=3), "RSHATT": dict(cols=("carries",), topk=3),
    "RECYDS": dict(cols=("receiving_yards",), topk=5), "REC": dict(cols=("receptions",), topk=5),
    "RRYDS": dict(cols=("rushing_yards", "receiving_yards"), topk=4),
    "TD": dict(cols=("rushing_tds", "receiving_tds"), topk=8),
}
SERIES = {"KXNFL" + k: k for k in STATS}
_PLAYER_TAIL = re.compile(r"^([A-Z]+?)([A-Z][A-Z\.\-']*?)(\d{1,2})$")


def norm_code(s: str) -> str:
    """nflverse 'T.McMillan' / 'D.J. Moore' -> 'TMCMILLAN' / 'DJMOORE' (letters only, upper)."""
    return re.sub(r"[^A-Z]", "", (s or "").upper())


def parse_player_tail(tail: str, teams: tuple) -> Optional[tuple]:
    """'CARTMCMILLAN4' with the game's Kalshi team codes -> ('CAR', 'TMCMILLAN', 4). None when no team prefix matches."""
    m = re.match(r"^([A-Z]+?)(\d{1,2})$", tail)
    if not m:
        return None
    body, jersey = m.group(1), int(m.group(2))
    for t in sorted(teams, key=len, reverse=True):
        if body.startswith(t) and len(body) > len(t):
            return t, body[len(t):], jersey
    return None


def nb_sf(k: np.ndarray, mu: np.ndarray, alpha: float) -> np.ndarray:
    """P(Y >= k) for NegBin2 (mean mu, variance mu + alpha mu^2), k integer >= 0 (scalar or array like mu)."""
    k = np.asarray(k, dtype=float)
    mu = np.maximum(np.asarray(mu, dtype=float), 1e-9)
    if alpha <= 1e-9:                                    # Poisson limit
        from scipy.special import gammainc
        return np.where(k <= 0, 1.0, gammainc(np.maximum(k, 1e-9), mu))
    r = 1.0 / alpha
    p = r / (r + mu)
    # P(Y <= k-1) = I_p(r, k)
    return np.where(k <= 0, 1.0, 1.0 - betainc(r, np.maximum(k, 1e-9), p))


# ---------------------------------------------------------------- features (point-in-time, shared by the fit and the runtime)
RUNTIME_COLS = tuple(sorted({"player_id", "player_name", "player_display_name", "position_group", "season", "week", "season_type", "team", "targets"}
                            | {c for spec in STATS.values() for c in spec["cols"]}))


def load_week_stats(cache: Path, seasons: range, columns: Optional[tuple] = None) -> pd.DataFrame:
    """``columns`` (W142.1): read only these parquet columns. The cache files carry 150 columns and the runtime needs ~20; the full read
    peaked at ~810 MB RSS, the column read ~100 MB (the box has 961 MB). None = every column (the fit scripts)."""
    parts = []
    for y in seasons:
        p = Path(cache) / f"w{y}.parquet"
        if p.exists():
            cols = list(columns) if columns else None
            if cols:                                                    # optional: inactives name match / share redistribution
                import pyarrow.parquet as pq
                have = set(pq.read_schema(p).names)
                cols = [c for c in cols if c in have or c not in ("player_display_name", "targets")]
            d = pd.read_parquet(p, columns=cols)
            d = d[playoffs.season_type_rows(d)]
            parts.append(d)
    if not parts:
        return pd.DataFrame()
    d = pd.concat(parts, ignore_index=True)
    d["code"] = d["player_name"].map(norm_code)
    return d


def add_rates(d: pd.DataFrame, priors: dict) -> pd.DataFrame:
    """Per player, chronologically: the shrunk recency-weighted rate of every stat BEFORE each game and the count of prior games.
    ``priors[stat][position_group]`` is the shrink target (frozen from the training window). Adds ``n_prior`` and ``rate_<STAT>``."""
    d = d.sort_values(["player_id", "season", "week"]).reset_index(drop=True)
    decay = 0.5 ** (1.0 / HALFLIFE)
    for st, spec in STATS.items():
        d["y_" + st] = d[list(spec["cols"])].fillna(0).sum(axis=1).clip(lower=0).astype(float)   # negative yardage -> 0 (strikes are >= N >= 1)
    n = len(d)
    out = {st: np.zeros(n) for st in STATS}
    post = {st: np.zeros(n) for st in STATS}       # rate AFTER the row's own game (the runtime's current rate)
    nprior = np.zeros(n, dtype=int)
    pid = d["player_id"].to_numpy()
    posg = d["position_group"].fillna("NA").to_numpy()
    ys = {st: d["y_" + st].to_numpy() for st in STATS}
    s = {st: 0.0 for st in STATS}
    w = 0.0
    cnt = 0
    prev = None
    for i in range(n):
        if pid[i] != prev:
            s = {st: 0.0 for st in STATS}; w = 0.0; cnt = 0; prev = pid[i]
        for st in STATS:
            pr = priors[st].get(posg[i], priors[st]["_all"])
            out[st][i] = (s[st] + SHRINK_K * pr) / (w + SHRINK_K)
        nprior[i] = cnt
        for st in STATS:
            s[st] = decay * s[st] + ys[st][i]
        w = decay * w + 1.0
        cnt += 1
        for st in STATS:
            pr = priors[st].get(posg[i], priors[st]["_all"])
            post[st][i] = (s[st] + SHRINK_K * pr) / (w + SHRINK_K)
    for st in STATS:
        d["rate_" + st] = out[st]
        d["post_" + st] = post[st]
    d["n_prior"] = nprior
    return d


# unshrunk recency-weighted usage (W168.4): the quantities the share redistribution is fit and applied in
USAGE = {"targets": ("targets",), "carries": ("carries",), "receptions": ("receptions",), "receiving_yards": ("receiving_yards",),
         "rushing_yards": ("rushing_yards",), "tds": ("rushing_tds", "receiving_tds")}


def add_usage(d: pd.DataFrame) -> pd.DataFrame:
    """Per player, chronologically: ``pre_<u>`` (before the row's game) and ``post_u_<u>`` (after it), same HALFLIFE as the rates, no shrink."""
    d = d.sort_values(["player_id", "season", "week"]).reset_index(drop=True)
    decay = 0.5 ** (1.0 / HALFLIFE)
    pid = d["player_id"].to_numpy()
    vals = np.column_stack([d[list(c)].fillna(0).sum(axis=1).clip(lower=0).to_numpy(float) for c in USAGE.values()])
    pre, post = np.zeros_like(vals), np.zeros_like(vals)
    s, w, prev = np.zeros(vals.shape[1]), 0.0, None
    for i in range(len(d)):
        if pid[i] != prev:
            s, w, prev = np.zeros(vals.shape[1]), 0.0, pid[i]
        pre[i] = s / w if w else 0.0
        s, w = decay * s + vals[i], decay * w + 1.0
        post[i] = s / w
    for j, u in enumerate(USAGE):
        d["pre_" + u], d["post_u_" + u] = pre[:, j], post[:, j]
    return d


def priors_from(d: pd.DataFrame) -> dict:
    pri = {}
    for st, spec in STATS.items():
        y = d[list(spec["cols"])].fillna(0).sum(axis=1).clip(lower=0)
        g = y.groupby(d["position_group"].fillna("NA")).mean().to_dict()
        pri[st] = {**{k: float(v) for k, v in g.items()}, "_all": float(y.mean())}
    return pri


# ---------------------------------------------------------------- frozen model
@dataclass
class StatModel:
    coef: tuple          # b0, b1, b2, b3
    alpha: float
    eps: float
    enabled: bool

    def mu(self, rate: float, own_pts: np.ndarray, opp_pts: np.ndarray) -> np.ndarray:
        b0, b1, b2, b3 = self.coef
        return np.exp(b0 + b1 * math.log(rate + self.eps) + b2 * np.log((own_pts + PTS_C) / PTS_SCALE)
                      + b3 * np.log((opp_pts + PTS_C) / PTS_SCALE))


class PlayerLayer:
    def __init__(self, art: dict, sha: str = ""):
        self.art, self.sha256 = art, sha
        self.priors = art["priors"]
        self.stats = {k: StatModel(tuple(v["coef"]), float(v["alpha"]), float(v["eps"]), bool(v["enabled"])) for k, v in art["stats"].items()}

    def enabled(self, stat: str) -> bool:
        return stat in self.stats and self.stats[stat].enabled


def sha256_file(p: Path) -> str:
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()  # ledger-read-ok: frozen model / map / table committed to git (4-200 kB), changes only through a PR


def write_frozen(art: dict, models_dir: Path) -> str:
    md = Path(models_dir)
    p = md / f"{MODEL_ID}.json"
    p.write_text(json.dumps({**art, "model_id": MODEL_ID}, indent=1, sort_keys=True) + "\n")
    (md / f"{MODEL_ID}.sha256").write_text(f"{sha256_file(p)}  {MODEL_ID}.json\n")
    return sha256_file(p)


def load_frozen(models_dir: Path) -> PlayerLayer:
    """Load models/nfl_player_layer_v1.json, refusing if its bytes do not match the committed sha256."""
    p = Path(models_dir) / f"{MODEL_ID}.json"
    want = (Path(models_dir) / f"{MODEL_ID}.sha256").read_text().split()[0]  # ledger-read-ok: frozen model / map / table committed to git (4-200 kB), changes only through a PR
    got = sha256_file(p)
    if got != want:
        raise RuntimeError(f"{MODEL_ID} artifact hash mismatch: {got} != {want}")
    return PlayerLayer(json.loads(p.read_text()), got)  # ledger-read-ok: frozen model / map / table committed to git (4-200 kB), changes only through a PR


# ---------------------------------------------------------------- runtime roster (latest rates per player)
class Roster:
    """Per (nflverse team, norm code) the player's current shrunk rates; built from the week-stat cache (every game before kickoff)."""

    def __init__(self, layer: PlayerLayer, d: pd.DataFrame):
        self.layer = layer
        self.out: set = set()          # (team, code) listed inactive (apply_inactives); empty = base
        d = add_rates(d, layer.priors)
        use = "targets" in d.columns                    # W168.4 share redistribution needs usage; without targets it is refused
        if use:
            d = add_usage(d)
        team_weeks = {t: set(zip(g["season"], g["week"])) for t, g in d.groupby("team")}
        self.by_key: dict = {}
        self.now_idx = int(d["season"].max()) * 18 + int(d[d["season"] == d["season"].max()]["week"].max())
        last = d.sort_values(["player_id", "season", "week"]).groupby("player_id").tail(1)
        for _, r in last.iterrows():
            rec = dict(name=str(r.get("player_display_name") or ""), pid=r["player_id"], n=int(r["n_prior"]) + 1, last=(int(r["season"]), int(r["week"])),
                       rates={st: float(r["post_" + st]) for st in STATS})
            if use:
                rec.update(pos=str(r.get("position_group") or "NA"), usage={u: float(r["post_u_" + u]) for u in USAGE},
                           missed=sum(w > rec["last"] for w in team_weeks.get(r["team"], ())))
            self.by_key.setdefault((r["team"], r["code"]), []).append(rec)

    def lookup(self, nfl_team: str, code: str) -> tuple:
        """-> (record | None, reason | None)."""
        c = self.by_key.get((nfl_team, code), [])
        if not c:
            return None, "player_not_found"
        if len(c) > 1:
            return None, "player_ambiguous"
        r = c[0]
        if r["n"] < MIN_PRIOR:
            return None, "player_cold_start"
        if self.now_idx - (r["last"][0] * 18 + r["last"][1]) > MAX_WEEKS_STALE:
            return None, "player_inactive_recent"
        return r, None


# ---------------------------------------------------------------- W161.4 versioned teammate dependence
# The base layer is conditionally independent given the game draw (flag teammate_residual_correlation_unmodelled): a QB and his top receiver correlate only through
# the team's points (draws 0.02-0.03 against 0.25-0.40 realised on 2022-25, 12_EXPLORATORY/joint_structure/RESULT_W161_4.md). ``w161_4_nfl_a`` adds ONE mean-one log-normal
# passing-volume factor per team-game, shared by the stats in PASS_FACTOR_STATS of every player of that team. Fitted on 2022-23 weeks, held out 2024-25. A leg stays
# P(leg | game point, factor node); a combo is the sum over support points AND quadrature nodes of p(point) w(node) prod_legs P(leg | point, node) (``factor_nodes``): the
# combo pricer (not in this file's ownership) must integrate over the nodes, or the dependence does not reach the price. ``z=None`` / version "base" = today's output, bit-identical.
PASS_FACTOR_STATS = ("PASSATT", "PASSCOMP", "PASSYDS", "REC", "RECYDS", "RRYDS")
PASS_FACTOR_VERSIONS: dict = {"base": 0.0, "w161_4_nfl_a": 0.30}      # sd of the log factor
DEFAULT_JOINT_VERSION = "base"


def factor_nodes(version: str = DEFAULT_JOINT_VERSION, n_nodes: int = 9) -> tuple:
    """(z, w): Gauss-Hermite nodes for the mean-one log-normal factor exp(s*N - s^2/2), weights summing to 1. Base: one node, z = 1."""
    if version not in PASS_FACTOR_VERSIONS:
        raise KeyError(f"unknown joint_version {version!r}; known: {sorted(PASS_FACTOR_VERSIONS)}")
    s = PASS_FACTOR_VERSIONS[version]
    if s <= 0:
        return np.ones(1), np.ones(1)
    x, wt = np.polynomial.hermite_e.hermegauss(n_nodes)          # weight exp(-x^2/2)
    return np.exp(s * x - 0.5 * s * s), wt / wt.sum()


def player_leg_prob(layer: PlayerLayer, rec: dict, stat: str, k: int, own_pts: np.ndarray, opp_pts: np.ndarray, z: Optional[float] = None) -> np.ndarray:
    """P(stat >= k | game draw) over the support points. ``z`` (W161.4): the team's passing-volume factor node, applied to the stats in PASS_FACTOR_STATS only; None = none."""
    sm = layer.stats[stat]
    mu = sm.mu(rec["rates"][stat], own_pts, opp_pts)
    if z is not None and stat in PASS_FACTOR_STATS:
        mu = mu * float(z)
    return nb_sf(k, mu, sm.alpha)


# ---------------------------------------------------------------- W166.2 versioned dependence (w166_2_nfl_a)
# Same idea as w161_4_nfl_a, three changes: (1) every factor is MEAN-ONE, the stat's loadings are capped so their log-variance never exceeds ln(1+alpha), and alpha is shrunk to (1+alpha)/exp(s^2)-1: the leg's MARGINAL mean and variance are kept (dependence is added, marginals are not inflated; REC, alpha 0.10, can carry little); (2) a per-PLAYER factor shared by one receiver's REC and RECYDS (same-player dependence, the largest unmodelled pair in
# 12_EXPLORATORY/nfl_joint_structure/RESULT_W166_2.md); (3) a game-script term tying rushing / receiving / TD stats to the board's own margin / total (centred on the board mean, so a
# favourite's level is untouched). Fitted on 2025 weeks, checked on 2026 weeks (RESULT_W166_2.md). ``version="base"`` / ``spec=None`` = today's output, bit-identical.
# A leg is P(leg | game point, team node zt, player node zp). A combo pricer must integrate over the team node (shared by every leg) and one player node PER PLAYER; a leg of a
# player-factor stat priced with zp = 1 and zt = 1 is the base leg (the factors are mean one). NOT wired into any pricer by this change; default unchanged.
JOINT_V2_TEAM_STATS = ("PASSATT", "PASSCOMP", "PASSYDS", "REC", "RECYDS", "RRYDS")
JOINT_V2_PLAYER_STATS = ("REC", "RECYDS")
JOINT_V2_SPECS: dict = {
    "base": None,
    "w166_2_nfl_a": dict(s_team=0.5, s_player=1.0, g_margin={"RSHYDS": 0.2}, g_total={"RECYDS": 0.5, "TD": 0.2}),   # fit on 2025, checked on 2026: 12_EXPLORATORY/nfl_joint_structure/RESULT_W166_2.md
}


def joint_v2_spec(version: str) -> Optional[dict]:
    if version not in JOINT_V2_SPECS:
        raise KeyError(f"unknown joint_version {version!r}; known: {sorted(JOINT_V2_SPECS)}")
    return JOINT_V2_SPECS[version]


def joint_v2_nodes(sd: float, n_nodes: int = 9) -> tuple:
    """(z, w) Gauss-Hermite nodes of a mean-one log-normal factor with log-sd ``sd`` (sd 0 -> one node, z = 1)."""
    if sd <= 0:
        return np.ones(1), np.ones(1)
    x, wt = np.polynomial.hermite_e.hermegauss(n_nodes)
    return np.exp(sd * x - 0.5 * sd * sd), wt / wt.sum()


def joint_v2_mu_alpha(layer: PlayerLayer, stat: str, rate: float, own_pts: np.ndarray, opp_pts: np.ndarray, spec: Optional[dict],
                      zt: float = 1.0, zp: float = 1.0, ctr: Optional[tuple] = None) -> tuple:
    """(mu, alpha) of the stat's NegBin given the game point and the factor nodes. ``ctr`` = (board mean margin, board mean total) for the script terms (None = script terms off)."""
    sm = layer.stats[stat]
    mu = sm.mu(rate, own_pts, opp_pts)
    if spec is None:
        return mu, sm.alpha
    # log-variance each factor adds to this stat; the total may not exceed the stat's own overdispersion ln(1+alpha) (the factors REPLACE part of the NegBin mixing,
    # they do not add to it), so every loading is scaled by sqrt(min(1, ln(1+alpha) / total)): marginal mean and variance stay the base layer's.
    st = spec["s_team"] if stat in JOINT_V2_TEAM_STATS else 0.0
    sp = spec["s_player"] if stat in JOINT_V2_PLAYER_STATS else 0.0
    gm = spec["g_margin"].get(stat, 0.0) if ctr is not None else 0.0
    gt = spec["g_total"].get(stat, 0.0) if ctr is not None else 0.0
    tot = st * st + sp * sp + gm * gm + gt * gt
    if tot <= 0:
        return mu, sm.alpha
    k = math.sqrt(min(1.0, math.log1p(sm.alpha) / tot))
    st, sp, gm, gt = st * k, sp * k, gm * k, gt * k
    if st > 0:
        mu = mu * np.exp(st * (np.log(np.asarray(zt, float)) / spec["s_team"] + 0.5 * spec["s_team"]) - 0.5 * st * st)      # zt = exp(s_team N - s_team^2/2): recover N
    if sp > 0:
        mu = mu * np.exp(sp * (np.log(np.asarray(zp, float)) / spec["s_player"] + 0.5 * spec["s_player"]) - 0.5 * sp * sp)
    if gm:
        mu = mu * np.exp(gm * ((own_pts - opp_pts) - ctr[0]) / 13.5 - 0.5 * gm * gm)
    if gt:
        mu = mu * np.exp(gt * ((own_pts + opp_pts) - ctr[1]) / 13.0 - 0.5 * gt * gt)
    s2 = st * st + sp * sp + gm * gm + gt * gt
    return mu, max((1.0 + sm.alpha) / math.exp(s2) - 1.0, 1e-4)      # floor: a fully used budget is a Poisson leg (NegBin needs alpha > 0)


PLAYER_FLAGS = ("teammate_residual_correlation_unmodelled", "same_player_cross_stat_unmodelled", "availability_unchecked",
                "opponent_defense_unmodelled")


# ---------------------------------------------------------------- W167.3 versioned availability input (inactives)
# "base" = no availability input, output bit-identical. ``nfl_availability_w167_3``: a player listed inactive in a snapshot stamped before the price time takes zero
# snaps; the rate he vacates goes to the next players on the layer's own depth order (prior rate, STATS[stat]["topk"]), pro rata. The frozen fit is not touched: only
# the roster's per-player rates change, so both the analytic layer and v3_players' draws (team_slots reads roster.by_key) see it. Not fitted and not held out.
AVAILABILITY_VERSION = "nfl_availability_w167_3"
_SUFFIX = re.compile(r"\s+(jr|sr|ii|iii|iv|v)\.?$", re.IGNORECASE)
# ``nfl_availability_w168_4`` (W168.4): a listed player's recent targets / carries, discounted by the games he has already missed
# (those are already in the teammates' own recent usage), move to priced teammates by position: SHARE_LAMBDA[kind][absent pos][teammate pos]
# of the vacated volume, split within the teammate position by each teammate's own recent share. Fit on 2019-2025 + 2026 weeks 1-9
# (12_EXPLORATORY/availability_pit/fit_shares.py). Passing keeps the w167_3 backup rule. A listed player is UNPRICED, not zero: Kalshi
# settles a player who never takes the field at a fair price, not No.
SHARE_VERSION = "nfl_availability_w168_4"
AVAILABILITY_VERSIONS = (AVAILABILITY_VERSION, SHARE_VERSION)
FRESH_DECAY = 0.5 ** (1.0 / HALFLIFE)
SHARE_LAMBDA: dict = {
    "targets": {"RB": {"QB": 0.002, "RB": 0.306, "TE": 0.04, "WR": 0.092}, "WR": {"RB": 0.044, "TE": 0.057, "WR": 0.164}, "TE": {"QB": 0.002, "RB": 0.042, "TE": 0.192, "WR": 0.194}},
    "carries": {"QB": {"QB": 0.206, "RB": 0.155, "TE": 0.008}, "RB": {"QB": 0.013, "RB": 0.369, "WR": 0.018}},
}


def _share_transfer(vacating: list, left: list, lam: dict) -> None:
    """Add each teammate's share of the vacated targets / carries to the rates of the non-passing stats, at his own per-touch efficiency."""
    gain = {r["pid"]: {"targets": 0.0, "carries": 0.0} for r in left}
    for kind in ("targets", "carries"):
        vacated: dict = {}
        for r in vacating:
            vacated[r["pos"]] = vacated.get(r["pos"], 0.0) + r["usage"][kind] * FRESH_DECAY ** r["missed"]
        group: dict = {}
        for r in left:
            group[r["pos"]] = group.get(r["pos"], 0.0) + r["usage"][kind]
        for r in left:
            if group[r["pos"]] <= 0:
                continue
            share = r["usage"][kind] / group[r["pos"]]
            gain[r["pid"]][kind] = share * sum(lam[kind].get(p, {}).get(r["pos"], 0.0) * v for p, v in vacated.items())
    for r in left:
        u, dt, dc = r["usage"], gain[r["pid"]]["targets"], gain[r["pid"]]["carries"]
        per = lambda num, den: u[num] / u[den] if u[den] > 0 else 0.0
        rec_yds, rush_yds = dt * per("receiving_yards", "targets"), dc * per("rushing_yards", "carries")
        add = {"REC": dt * per("receptions", "targets"), "RECYDS": rec_yds, "RSHATT": dc, "RSHYDS": rush_yds, "RRYDS": rec_yds + rush_yds,
               "TD": u["tds"] * (dt + dc) / (u["targets"] + u["carries"]) if u["targets"] + u["carries"] > 0 else 0.0}
        for stat, x in add.items():
            r["rates"][stat] += x


TEAM_CODES = {
    "Arizona Cardinals": "ARI", "Atlanta Falcons": "ATL", "Baltimore Ravens": "BAL", "Buffalo Bills": "BUF", "Carolina Panthers": "CAR", "Chicago Bears": "CHI",
    "Cincinnati Bengals": "CIN", "Cleveland Browns": "CLE", "Dallas Cowboys": "DAL", "Denver Broncos": "DEN", "Detroit Lions": "DET", "Green Bay Packers": "GB",
    "Houston Texans": "HOU", "Indianapolis Colts": "IND", "Jacksonville Jaguars": "JAX", "Kansas City Chiefs": "KC", "Las Vegas Raiders": "LV",
    "Los Angeles Chargers": "LAC", "Los Angeles Rams": "LA", "Miami Dolphins": "MIA", "Minnesota Vikings": "MIN", "New England Patriots": "NE",
    "New Orleans Saints": "NO", "New York Giants": "NYG", "New York Jets": "NYJ", "Philadelphia Eagles": "PHI", "Pittsburgh Steelers": "PIT",
    "San Francisco 49ers": "SF", "Seattle Seahawks": "SEA", "Tampa Bay Buccaneers": "TB", "Tennessee Titans": "TEN", "Washington Commanders": "WAS"}


def _name_key(name: str) -> str:
    plain = unicodedata.normalize("NFKD", name or "").encode("ascii", "ignore").decode()      # 'Estimé' == 'Estime'
    return norm_code(_SUFFIX.sub("", plain.strip()))


def inactives_as_of(directory, price_time: datetime, home: str, away: str) -> tuple:
    """({nflverse team: [names]}, stamp) for one game (nflverse codes) from the vendored ``inactives-*.jsonl`` files. PIT: only rows with
    ``snapshot_at_utc`` strictly before ``price_time``, and written in the three days before it; the latest such row wins. A null list is
    unknown (that team is absent from the dict), never "nobody out". ``stamp`` is None when no row qualified."""
    if price_time.tzinfo is None:
        raise ValueError("price_time must be timezone-aware UTC")
    best = None
    for f in sorted(Path(directory).glob("inactives-*.jsonl")):
        for line in f.read_text().splitlines():  # ledger-read-ok: repo-tracked snapshot file, capped at 1 MB by snapshots.MAX_FILE_BYTES
            r = json.loads(line) if line.strip() else {}
            if not r.get("game_id") or (TEAM_CODES.get(r.get("home_team")), TEAM_CODES.get(r.get("away_team"))) != (home, away):
                continue
            at = datetime.fromisoformat(r["snapshot_at_utc"].replace("Z", "+00:00"))
            if timedelta(0) < price_time - at <= timedelta(days=3) and (best is None or at >= best[0]):
                best = (at, r)
    if best is None:
        return {}, None
    out = {team: list(best[1][key]) for team, key in ((home, "home_inactives"), (away, "away_inactives")) if isinstance(best[1].get(key), list)}
    return out, f"muse_nfl_inactives@{best[1]['snapshot_at_utc']}"


def apply_inactives(roster: "Roster", inactives: dict, version: str = AVAILABILITY_VERSION) -> tuple:
    """(new Roster, report). ``inactives`` = {nflverse team: [player names]}; ``roster`` is not modified. Names match on team by full name
    (suffixes dropped); only a roster with no display names falls back to a unique first initial + last name. A listed player the layer would not price has no rate to vacate (``unmatched``
    or ``nothing_to_vacate``). The new roster's ``out`` = {(team, code)} prices as zero snaps under w167_3 and is unpriced under w168_4."""
    if version not in AVAILABILITY_VERSIONS:
        raise KeyError(f"unknown availability version {version!r}; known: {AVAILABILITY_VERSIONS}")
    shares = version == SHARE_VERSION
    if shares and not all("usage" in r for v in roster.by_key.values() for r in v):
        raise ValueError(f"{version} needs a roster built from week stats with a targets column")
    new = copy.copy(roster)
    new.out_unpriced = shares
    new.by_key = {k: [dict(r, rates=dict(r["rates"])) for r in v] for k, v in roster.by_key.items()}
    new.out = set(roster.out)
    report = {"version": version, "matched": [], "unmatched": [], "nothing_to_vacate": []}

    def priced(r):
        return r["n"] >= MIN_PRIOR and new.now_idx - (r["last"][0] * 18 + r["last"][1]) <= MAX_WEEKS_STALE

    for team, names in inactives.items():
        mine = [(code, r) for (t, code), v in new.by_key.items() if t == team for r in v]
        gone = []
        for name in names:
            key, parts = _name_key(name), _SUFFIX.sub("", name.strip()).split()
            hit = [(c, r) for c, r in mine if _name_key(r["name"]) == key]
            if not hit and len(parts) > 1 and not any(r["name"] for _, r in mine):   # no display names loaded: initial + last name
                short = norm_code(parts[0][0] + "".join(parts[1:]))
                hit = [(c, r) for c, r in mine if c == short]
                hit = hit if len(hit) == 1 else []
            if len(hit) > 1:                      # two players, one name: the one who played last, if only one did
                newest = max(r["last"] for _, r in hit)
                hit = [(c, r) for c, r in hit if r["last"] == newest]
            if len(hit) != 1:
                report["unmatched"].append(f"{team}:{name}")
                continue
            new.out.add((team, hit[0][0]))
            gone.append(hit[0][1])
            report["matched" if priced(hit[0][1]) else "nothing_to_vacate"].append(f"{team}:{name}")
        vacating = [r for r in gone if priced(r)]
        if not vacating:
            continue
        out_ids = {r["pid"] for r in gone}
        left = [r for code, r in mine if r["pid"] not in out_ids and priced(r) and len(new.by_key[(team, code)]) == 1]
        before = {r["pid"]: dict(r["rates"]) for r in left}
        passers = [r for r in vacating if r["rates"]["PASSATT"] >= 5.0]
        if shares:
            _share_transfer(vacating, left, SHARE_LAMBDA)
        for stat, spec in STATS.items():
            if shares and not stat.startswith("PASS"):
                continue
            pool = [r for r in (passers if stat.startswith("PASS") else vacating)]
            vacated = sum(r["rates"][stat] for r in pool)
            top = sorted(left, key=lambda r: -before[r["pid"]]["PASSATT" if stat.startswith("PASS") else stat])[:spec["topk"]]
            if vacated <= 0 or not top:
                continue
            if stat.startswith("PASS"):   # one passer: the backup takes the vacated attempts at his own per-attempt rate
                b = before[top[0]["pid"]]
                att = sum(r["rates"]["PASSATT"] for r in passers)
                top[0]["rates"][stat] = att * b[stat] / b["PASSATT"] if b["PASSATT"] > 0 else vacated
                continue
            total = sum(before[r["pid"]][stat] for r in top)
            for r in top:
                r["rates"][stat] += vacated * (before[r["pid"]][stat] / total if total > 0 else 1.0 / len(top))
    for key in new.out:
        new.by_key.pop(key, None)
    return new, report


# ---------------------------------------------------------------- W187.2 the named passer (GG-2214), OFF
NAMED_PASSER_FLAG = "PM_NFL_NAMED_PASSER"
PASS_STATS = tuple(s for s in STATS if s.startswith("PASS"))


def named_passer_on() -> bool:
    return os.environ.get(NAMED_PASSER_FLAG, "").strip().lower() in ("1", "on", "true", "yes")


def passer_changes(roster: "Roster", starters: dict) -> dict:
    """{team: (starter, the man the lines would go to)} where the two differ: a change that started weeks ago has no new date,
    and the season's attempts still point at the old man."""
    out: dict = {}
    for team, name in starters.items():
        mine = [r for (t, _), v in roster.by_key.items() if t == team for r in v
                if r["n"] >= MIN_PRIOR and roster.now_idx - (r["last"][0] * 18 + r["last"][1]) <= MAX_WEEKS_STALE]
        top = max(mine, key=lambda r: r["rates"]["PASSATT"], default=None)
        if top and top["rates"]["PASSATT"] >= 5.0 and _name_key(top["name"]) != _name_key(name):
            out[team] = (name, top["name"])
    return out


def name_passer(roster: "Roster", changes: dict) -> tuple:
    """(new Roster, report). ``changes`` = {nflverse team: (named man, benched man)}. The named man takes the team's passing
    attempts at his own per-attempt rates (the passers' prior when he has under MIN_PRIOR games); the benched man keeps no
    passing line. ``new.named`` = {team: player id}; ``new.no_pass`` = {(team, code)}. ``roster`` is not modified."""
    new = copy.copy(roster)
    new.by_key = {k: [dict(r, rates=dict(r["rates"])) for r in v] for k, v in roster.by_key.items()}
    new.named, new.no_pass = dict(getattr(roster, "named", {})), set(getattr(roster, "no_pass", ()))
    prior = {s: (roster.layer.priors[s].get("QB", roster.layer.priors[s]["_all"])) for s in STATS}
    season = (roster.now_idx - 1) // 18
    now = (season, roster.now_idx - season * 18)
    report: dict = {}
    for team, (name, benched) in changes.items():
        mine = [(c, r) for (t, c), v in new.by_key.items() if t == team for r in v]
        parts = _SUFFIX.sub("", name.strip()).split()
        short = norm_code(parts[0][0] + "".join(parts[1:]))
        if (team, short) in roster.out:
            report[team] = f"{name} is listed out, change not applied"
            continue
        old = [(c, r) for c, r in mine if _name_key(r["name"]) == _name_key(benched)]
        current = [r["rates"]["PASSATT"] for _, r in mine if r["n"] >= MIN_PRIOR and new.now_idx - (r["last"][0] * 18 + r["last"][1]) <= MAX_WEEKS_STALE]
        volume = max([r["rates"]["PASSATT"] for _, r in old] + current, default=0.0)
        hit = sorted(((c, r) for c, r in mine if _name_key(r["name"]) == _name_key(name)), key=lambda z: z[1]["last"])
        if hit:
            rec = hit[-1][1]
        else:
            rec = dict(name=name, pid=f"new:{name}", n=0, last=now, rates=dict(prior))
            if any("usage" in r for _, r in mine):
                rec.update(pos="QB", usage={u: 0.0 for u in USAGE}, missed=0)
            new.by_key.setdefault((team, short), []).append(rec)
        own = rec["n"] >= MIN_PRIOR and rec["rates"]["PASSATT"] >= 1.0
        base = rec["rates"] if own else prior
        volume = volume if volume >= 5.0 else prior["PASSATT"]
        rec["rates"].update({s: volume * base[s] / base["PASSATT"] for s in PASS_STATS})
        rec["n"], rec["last"] = max(rec["n"], MIN_PRIOR), now
        for c, r in old:
            r["rates"].update({s: 0.0 for s in PASS_STATS})
            new.no_pass.add((team, c))
        new.named[team] = rec["pid"]
        report[team] = f"{name} for {benched}" + ("" if own else " (no passing history: the passers' prior)")
    return new, report


class PlayerPricer:
    """Turns a parsed player leg into P(leg | each board support point), or a reason it cannot (the leg then stays unpriced)."""

    def __init__(self, layer: PlayerLayer, roster: Roster):
        self.layer, self.roster, self._c = layer, roster, {}

    def leg_prob(self, leg, board, home: str, away: str, to_nfl) -> tuple:
        key = (id(board), leg.ticker)
        hit = self._c.get(key)
        if hit is None or hit[0] is not board:
            vec, why = self._leg_prob(leg, board, home, away, to_nfl)      # P(YES | point), cached by ticker
            hit = self._c[key] = (board, vec, why)
        vec, why = hit[1], hit[2]
        if vec is not None and not leg.yes:                                # side applied AFTER the cache: YES and NO of one market share it
            vec = 1.0 - vec
        return vec, why

    def _leg_prob(self, leg, board, home, away, to_nfl):
        if not self.layer.enabled(leg.stat):
            return None, f"player_stat_gate_failed_{leg.stat.lower()}"
        pt = parse_player_tail(leg.player, (home, away))
        if pt is None:
            return None, "player_unparseable"
        team, code, _jersey = pt
        if (to_nfl(team), code) in getattr(self.roster, "out", ()):           # W167.3: listed inactive before the price time = zero snaps
            if getattr(self.roster, "out_unpriced", False):                   # W168.4: it settles at a fair price, so no P(YES) is claimed
                return None, "player_listed_out_settles_fair"
            return np.zeros(len(board.t)), None
        if leg.stat.startswith("PASS") and (to_nfl(team), code) in getattr(self.roster, "no_pass", ()):   # W187.2
            return None, "player_not_the_named_passer"
        rec, why = self.roster.lookup(to_nfl(team), code)
        if rec is None:
            return None, why
        hp = (board.t + board.m) / 2.0
        ap = (board.t - board.m) / 2.0
        own, opp = (hp, ap) if team == home else (ap, hp)
        v = player_leg_prob(self.layer, rec, leg.stat, int(leg.lo), own, opp)
        return v, None
