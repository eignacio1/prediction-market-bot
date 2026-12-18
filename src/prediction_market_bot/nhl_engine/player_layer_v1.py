"""NHL engine skater / goalie layer on the goal draws (W160.4-A): fills ``GameDraws.players`` on the SAME draw index as ``home`` / ``away``.

What it does, per draw and per side:
  * every REGULATION goal is a power-play goal with probability ``pp_goal_share`` (the engine's own PP share of expected goals, ``pp_share_from_row``),
    else an even-strength goal; the scorer is drawn from the skaters with weight  unit_share x shot-volume multiplier x shooting% multiplier, where
    unit_share is the skater's share of EV ice time (or of PP time on a PP goal), and both multipliers are shrunk to the league
    ((x + m * league) / (n + m), relative to the league). Players with no history get exactly the league multiplier.
  * up to two assisters per goal: the number of assists is drawn from the league split (p0, p1, p2); each assister is drawn without replacement
    from the other skaters by unit_share x an assist-rate multiplier (shrunk the same way).
  * the goalie: which goalie starts is drawn per draw (the snapshot's named starter, confirmed -> 1, unconfirmed -> ``p_unconfirmed_starts``, none named
    -> the roster's ``start_weight``); his saves are Poisson with mean  lam_opp * sv / (1 - sv)  (goals mean = shots x (1 - sv)), sv shrunk to the league.

The allocation never changes a team's goals: the sum of a side's skater ``goals`` equals its regulation goals in every draw (tested). The tie-break goal
(``periods["OT"]``, an OT goal or a shootout winner) is NOT allocated to a scorer: the draw cannot tell the two apart and Kalshi's player-goal rule for
them is not read (Not verified, see the PREREG). Keys: ``(side, player_id, stat)`` with stat in goals / assists / points for skaters and saves / started
for goalies; a goalie who did not start has saves = 0 and started = 0 (price conditional on started, ``price_players``).

All player inputs are supplied by the caller, point-in-time (counts through earlier games, the lineup as known at ``as_of``); nothing is read here.
League rates are REQUIRED (``LeagueRates``), never defaulted: they are measured on earlier seasons by the caller. Applies to regular-season games;
does not apply to in-play, nor to skaters who do not dress (the draws assume everyone listed plays; a late scratch is a new emission).
Independence caveats (flagged, not hidden): saves are independent of the goals drawn given the rates, so a high-goal draw does not carry more saves; a goalie
is never pulled mid-game; assists are not conditioned on who is on ice with the scorer (line mates are not modelled).
"""
from __future__ import annotations

import dataclasses
from dataclasses import dataclass
from typing import Mapping, Optional, Sequence

import numpy as np

from .board_draws_v1 import GameDraws
from .inputs import expected_xg

MODEL_ID = "nhl_engine_player_layer_v1"

# W161.4 versioned dependence corrections. ``s_share`` = sd of a per-draw, per-skater log-normal (mean one) on the scoring / assist weights: who scores a
# given goal varies from night to night (line deployment, power-play time, a hot night) beyond the history-based share, which LOWERS a skater's correlation with his
# team's goals without touching the team's goals (the allocation still sums to them). 0 = the base layer, bit-identical (no random number is consumed).
# NO correction id is published: s_share = 0.8 (fitted on 2025-26 games before 2026-01-20) closed the skater gaps held out but worsened skater-leg marginal Brier by +0.0010
# [+0.0006, +0.0014] (n = 8,624 legs, 539 games). Hypothesis closed (H-W161.4-NHL-SHARE, parked for R&D); the knob stays so a later fit can register an id. Report: 12_EXPLORATORY/joint_structure/RESULT_W161_4.md.
LAYER_VERSIONS: dict = {"base": {"s_share": 0.0}}
DEFAULT_VERSION = "base"


def layer_params(version: str = DEFAULT_VERSION) -> dict:
    if version not in LAYER_VERSIONS:
        raise KeyError(f"unknown joint_version {version!r}; known: {sorted(LAYER_VERSIONS)}")
    return LAYER_VERSIONS[version]


@dataclass(frozen=True)
class LeagueRates:
    """Measured by the caller on earlier seasons (point-in-time). Per skater unless stated."""
    shooting_pct: float          # goals / shots on goal
    shots_per_min: float         # shots on goal per skater minute on ice
    assists_per_min: float       # assists per skater minute on ice
    assist_split: tuple          # (p0, p1, p2): probability a goal carries 0 / 1 / 2 assists
    save_pct: float              # league goalie save pct
    p_unconfirmed_starts: float  # P(the named starter starts | unconfirmed)
    pp_goal_share: float         # league share of regulation goals scored on the power play
    m_shooting: float = 300.0    # prior weight, in shots
    m_volume: float = 600.0      # prior weight, in minutes
    m_assist: float = 600.0      # prior weight, in minutes
    m_save: float = 1000.0       # prior weight, in shots against

    def __post_init__(self):
        s = tuple(self.assist_split)
        if len(s) != 3 or min(s) < 0 or not np.isclose(sum(s), 1.0):
            raise ValueError("assist_split: (p0, p1, p2) non-negative, summing to 1")
        if not 0 < self.save_pct < 1 or not 0 < self.shooting_pct < 1:
            raise ValueError("save_pct and shooting_pct must be in (0, 1)")


@dataclass(frozen=True)
class Skater:
    pid: str
    ev_share: float              # share of the team's even-strength skater time in the expected lineup (weights; need not sum to 1)
    pp_share: float = 0.0        # share of the team's PP time (0 when not on a PP unit)
    goals: float = 0.0           # through earlier games only
    shots: float = 0.0
    assists: float = 0.0
    toi_min: float = 0.0


@dataclass(frozen=True)
class Goalie:
    pid: str
    name: str                    # as the snapshot spells it (matched with nhl_depth.norm_name)
    saves: float = 0.0           # through earlier games only
    shots_against: float = 0.0
    start_weight: float = 0.0    # used only when the snapshot names no starter: relative share of recent starts


def pp_share_from_row(row, side: str) -> float:
    """The engine's own power-play share of expected goals for ``side`` ('h'/'a'), the split ``inputs.expected_xg`` sums. Row: one game_features row."""
    o = "a" if side == "h" else "h"
    e5 = row["sec5_h"] / 3600.0 * row[f"f5_{side}"] * row[f"a5_{o}"] / max(row["lg_f5_h"], 1e-9)
    ppt = 0.5 * (row[f"ppt_{side}"] + row[f"sht_{o}"])
    epp = ppt / 3600.0 * row[f"pp_{side}"] * row[f"pk_{o}"] / max(row["lg_pp_h"], 1e-9)
    assert abs((e5 + epp) - expected_xg(row, side)) < 1e-9
    return float(epp / (e5 + epp))


def _shrunk(num: float, den: float, m: float, league: float) -> float:
    return (num + m * league) / (den + m)


def multipliers(sk: Skater, lg: LeagueRates) -> tuple:
    """(scoring multiplier, assist multiplier), each relative to the league (1.0 for a player with no history)."""
    vol = _shrunk(sk.shots, sk.toi_min, lg.m_volume, lg.shots_per_min) / lg.shots_per_min if lg.m_volume else 1.0
    sh = _shrunk(sk.goals, sk.shots, lg.m_shooting, lg.shooting_pct) / lg.shooting_pct
    ast = _shrunk(sk.assists, sk.toi_min, lg.m_assist, lg.assists_per_min) / lg.assists_per_min
    return vol * sh, ast


def _pick(rng, w: np.ndarray) -> np.ndarray:
    """Per row categorical draw from weights (n, K); rows with zero total weight return -1."""
    tot = w.sum(axis=1)
    cs = np.cumsum(w, axis=1)
    u = rng.random(len(w)) * tot
    idx = (cs < u[:, None]).sum(axis=1)
    idx = np.minimum(idx, w.shape[1] - 1)
    return np.where(tot > 0, idx, -1)


def allocate_side(goals: np.ndarray, skaters: Sequence[Skater], lg: LeagueRates, pp_goal_share: float, rng, s_share: float = 0.0) -> dict:
    """{pid: {'goals': (n,), 'assists': (n,)}} for one side. ``goals`` = regulation goals per draw. ``s_share`` > 0: see ``LAYER_VERSIONS``."""
    n, K = len(goals), len(skaters)
    if K < 3:
        raise ValueError("a side needs at least 3 skaters to carry two assists")
    mult = np.array([multipliers(s, lg) for s in skaters])
    w_ev = np.array([s.ev_share for s in skaters]) * mult[:, 0]
    w_pp = np.array([s.pp_share for s in skaters]) * mult[:, 0]
    a_ev = np.array([s.ev_share for s in skaters]) * mult[:, 1]
    a_pp = np.array([s.pp_share for s in skaters]) * mult[:, 1]
    if w_ev.sum() <= 0 or (pp_goal_share > 0 and w_pp.sum() <= 0):
        raise ValueError("no skater has positive weight")
    g_out = np.zeros((n, K), dtype=np.int64)
    a_out = np.zeros((n, K), dtype=np.int64)
    if s_share > 0:                                   # per-draw nightly share noise (mean one); drawn BEFORE the goal loop so s_share = 0 changes no stream
        ns = np.exp(s_share * rng.standard_normal((n, K)) - 0.5 * s_share ** 2)
        na = np.exp(s_share * rng.standard_normal((n, K)) - 0.5 * s_share ** 2)
    else:
        ns = na = None
    p0, p1, p2 = lg.assist_split
    for j in range(int(goals.max()) if n else 0):
        live = goals > j
        if not live.any():
            break
        is_pp = (rng.random(n) < pp_goal_share) & live
        W = np.where(is_pp[:, None], w_pp[None, :], w_ev[None, :]) * live[:, None]
        if ns is not None:
            W = W * ns
        sc = _pick(rng, W)
        rows = np.where(live)[0]
        g_out[rows, sc[rows]] += 1
        u = rng.random(n)
        n_ast = np.where(u < p0, 0, np.where(u < p0 + p1, 1, 2)) * live
        A = np.where(is_pp[:, None], a_pp[None, :], a_ev[None, :]) * live[:, None]
        if na is not None:
            A = A * na
        A[np.arange(n)[live], sc[live]] = 0.0
        first = _pick(rng, A)
        ok1 = (n_ast >= 1) & (first >= 0)
        a_out[np.where(ok1)[0], first[ok1]] += 1
        A2 = A.copy()
        A2[np.where(ok1)[0], first[ok1]] = 0.0
        second = _pick(rng, A2)
        ok2 = (n_ast >= 2) & ok1 & (second >= 0)
        a_out[np.where(ok2)[0], second[ok2]] += 1
    return {s.pid: {"goals": g_out[:, i], "assists": a_out[:, i]} for i, s in enumerate(skaters)}


def goalie_draws(lam_opp: float, goalies: Sequence[Goalie], snap_side: Optional[dict], lg: LeagueRates, n: int, rng) -> dict:
    """{pid: {'started': (n,), 'saves': (n,)}}; one goalie starts per draw."""
    from prediction_market_bot.decision_trees.filters.nhl_depth import norm_name
    if not goalies:
        raise ValueError("no goalies")
    named = [g for g in goalies if snap_side and norm_name(g.name) == norm_name(snap_side.get("name"))]
    if named:
        p_named = 1.0 if snap_side["confirmed"] else lg.p_unconfirmed_starts
        rest = [g for g in goalies if g is not named[0]]
        rw = np.array([g.start_weight for g in rest], float)
        w = {named[0].pid: p_named}
        for g, x in zip(rest, rw / rw.sum() * (1 - p_named) if rest and rw.sum() > 0 else []):
            w[g.pid] = x
        if rest and rw.sum() <= 0:
            for g in rest:
                w[g.pid] = (1 - p_named) / len(rest)
        src = "snapshot_confirmed" if snap_side["confirmed"] else "snapshot_expected_unconfirmed"
    else:
        sw = np.array([g.start_weight for g in goalies], float)
        sw = sw / sw.sum() if sw.sum() > 0 else np.full(len(goalies), 1 / len(goalies))
        w = {g.pid: x for g, x in zip(goalies, sw)}
        src = "roster_start_weight_no_named_starter"
    pids = [g.pid for g in goalies]
    p = np.array([w.get(pid, 0.0) for pid in pids], float)
    p = p / p.sum()
    who = rng.choice(len(pids), size=n, p=p)
    out = {}
    for i, g in enumerate(goalies):
        sv = _shrunk(g.saves, g.shots_against, lg.m_save, lg.save_pct)
        mean = lam_opp * sv / (1.0 - sv)
        s = rng.poisson(mean, size=n)
        started = (who == i).astype(np.int64)
        out[g.pid] = {"started": started, "saves": s * started}
    return out, src


def add_player_layer(d: GameDraws, *, skaters: Mapping[str, Sequence[Skater]], goalies: Mapping[str, Sequence[Goalie]], league: LeagueRates,
                     lam: Mapping[str, float], pp_goal_share: Optional[Mapping[str, float]] = None, seed: int = 0,
                     joint_version: str = DEFAULT_VERSION) -> GameDraws:
    """``d`` with ``players`` filled. ``skaters`` / ``goalies``: {'home': [...], 'away': [...]}; ``lam``: the regulation-goal rates {'home': lam_h, 'away': lam_a}
    (``d.inputs_stamp['rates']`` carries them). Team goals, periods and every other field of ``d`` are unchanged."""
    if d.periods is None or "OT" not in d.periods:
        raise ValueError("draws need the periods['OT'] credit to separate regulation goals")
    rng = np.random.default_rng(seed)
    players, stamp = {}, {}
    snap = d.inputs_stamp.get("goalie", {})
    for side, opp, idx in (("home", "away", 0), ("away", "home", 1)):
        team = np.asarray(d.home if idx == 0 else d.away)
        reg = team - np.asarray(d.periods["OT"][idx])
        ppg = (pp_goal_share or {}).get(side, league.pp_goal_share)
        alloc = allocate_side(reg, skaters[side], league, float(ppg), rng, layer_params(joint_version)["s_share"])
        for pid, a in alloc.items():
            players[(side, pid, "goals")] = a["goals"]
            players[(side, pid, "assists")] = a["assists"]
            players[(side, pid, "points")] = a["goals"] + a["assists"]
        gd, src = goalie_draws(float(lam[opp]), goalies[side], snap.get(side), league, d.n, rng)
        for pid, a in gd.items():
            players[(side, pid, "started")] = a["started"]
            players[(side, pid, "saves")] = a["saves"]
        stamp[side] = {"skaters": len(skaters[side]), "goalies": len(goalies[side]), "pp_goal_share": float(ppg), "goalie_start_source": src}
    new_stamp = dict(d.inputs_stamp)
    new_stamp["player_layer"] = {"source": MODEL_ID, "league": dataclasses.asdict(league), "sides": stamp,
                                 "note": "skater / goalie counts and lineup are caller-supplied, point-in-time; tie-break goal not allocated"}
    if joint_version != DEFAULT_VERSION:
        new_stamp["player_layer"]["joint_version"] = joint_version
    return dataclasses.replace(d, players=players, inputs_stamp=new_stamp)


def price_players(d: GameDraws, specs: Sequence[tuple]) -> dict:
    """``specs`` = [(side, pid, stat, n_plus)]; P(count >= n_plus). Goalie saves are conditional on the goalie starting (a non-starter's market is not priced).
    Returns {(side, pid, stat, n_plus): p}."""
    out = {}
    for side, pid, stat, k in specs:
        x = np.asarray(d.players[(side, pid, stat)])
        if stat == "saves":
            st = np.asarray(d.players[(side, pid, "started")]) == 1
            out[(side, pid, stat, k)] = float(np.mean(x[st] >= k)) if st.any() else float("nan")
        else:
            out[(side, pid, stat, k)] = float(np.mean(x >= k))
    return out
