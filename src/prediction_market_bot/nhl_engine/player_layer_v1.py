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

Overtime (W175.2): Kalshi counts OT goals and assists and never shootout ones (NHLPLAYERSTAT.pdf). The tie-break goal (``periods["OT"]``) is an OT goal
in a share 1 - ``p_shootout`` of the draws that carry one (the share is measured on earlier seasons) and only then is allocated, with weights
ice share ** ``OT_GAMMA_*`` x the same multiplier: 3-on-3 goes to the top of the lineup far more than regulation does. ``p_shootout`` None = not allocated.

The allocation never changes a team's goals: the sum of a side's skater ``goals`` equals its regulation goals plus its allocated OT goal in every draw
(tested). Keys: ``(side, player_id, stat)`` with stat in goals / assists / points for skaters and saves / started
for goalies; a goalie who did not start has saves = 0 and started = 0 (price conditional on started, ``price_players``).

``add_player_layer`` reads nothing: every player input is supplied by the caller, point-in-time (counts through earlier games, the lineup as known at
``as_of``). ``box_player_layer`` (W174.5, bottom of this file, default OFF behind ``PM_NHL_PLAYER_DRAWS``) is the caller that reads them from the event store.
League rates are REQUIRED (``LeagueRates``), never defaulted: they are measured on earlier seasons by the caller. Applies to regular-season games;
does not apply to in-play, nor to skaters who do not dress (the draws assume everyone listed plays; a late scratch is a new emission).
Independence caveats (flagged, not hidden): saves are independent of the goals drawn given the rates, so a high-goal draw does not carry more saves; a goalie
is never pulled mid-game; assists are not conditioned on who is on ice with the scorer (line mates are not modelled).
"""
from __future__ import annotations

import dataclasses
import hashlib
import os
import re
import unicodedata
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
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

# W175.2: fitted on the 384 overtime goals of 2023-24 + 2024-25, held out on 2025-26's 207 (gain per goal against the regulation weight: scorer +0.112
# [+0.059, +0.163], assisters +0.353 [+0.278, +0.429]). 12_EXPLORATORY/nhl_props_live/fit_ot.py.
OT_GAMMA_GOAL = 3.75
OT_GAMMA_ASSIST = 4.25
OT_ASSIST_SPLIT = (0.078, 0.258, 0.664)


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
    p_shootout: Optional[float] = None   # share of tie-break games settled by a shootout (earlier seasons); None = no OT allocation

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
    prior: Optional[tuple] = None   # W180.5: (shooting_pct, shots_per_min, assists_per_min) to shrink toward instead of the league's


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
    p_sh, p_vol, p_ast = sk.prior or (lg.shooting_pct, lg.shots_per_min, lg.assists_per_min)
    vol = _shrunk(sk.shots, sk.toi_min, lg.m_volume, p_vol) / lg.shots_per_min if lg.m_volume else 1.0
    sh = _shrunk(sk.goals, sk.shots, lg.m_shooting, p_sh) / lg.shooting_pct
    ast = _shrunk(sk.assists, sk.toi_min, lg.m_assist, p_ast) / lg.assists_per_min
    return vol * sh, ast


def _pick(rng, w: np.ndarray) -> np.ndarray:
    """Per row categorical draw from weights (n, K); rows with zero total weight return -1."""
    tot = w.sum(axis=1)
    cs = np.cumsum(w, axis=1)
    u = rng.random(len(w)) * tot
    idx = (cs < u[:, None]).sum(axis=1)
    idx = np.minimum(idx, w.shape[1] - 1)
    return np.where(tot > 0, idx, -1)


def allocate_side(goals: np.ndarray, skaters: Sequence[Skater], lg: LeagueRates, pp_goal_share: float, rng, s_share: float = 0.0,
                  affinity: Optional[tuple] = None) -> dict:
    """{pid: {'goals': (n,), 'assists': (n,)}} for one side. ``goals`` = regulation goals per draw. ``s_share`` > 0: see ``LAYER_VERSIONS``.
    ``affinity`` = (even-strength, power-play) (K, K) multipliers on the assist weights, row = scorer (W180.5, ``player_usage_nhl``)."""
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
        if affinity is not None:
            A = A * np.where(is_pp[:, None], affinity[1][sc], affinity[0][sc])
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


def allocate_ot(ot_goal: np.ndarray, skaters: Sequence[Skater], lg: LeagueRates, rng, affinity: Optional[tuple] = None) -> dict:
    """{pid: {'goals': (n,), 'assists': (n,)}} for one side's overtime goal. ``ot_goal``: (n,) 0/1, the draws in which this side scores in OT."""
    n, K = len(ot_goal), len(skaters)
    mult = np.array([multipliers(s, lg) for s in skaters])
    share = np.array([s.ev_share for s in skaters])
    share = share / share.max()
    g_out, a_out = np.zeros((n, K), dtype=np.int64), np.zeros((n, K), dtype=np.int64)
    rows = np.where(ot_goal > 0)[0]
    if len(rows):
        m = len(rows)
        sc = _pick(rng, np.tile(share ** OT_GAMMA_GOAL * mult[:, 0], (m, 1)))
        g_out[rows, sc] = 1
        A = np.tile(share ** OT_GAMMA_ASSIST * mult[:, 1], (m, 1))
        if affinity is not None:
            A = A * affinity[0][sc]
        A[np.arange(m), sc] = 0.0
        p0, p1, _p2 = OT_ASSIST_SPLIT
        u = rng.random(m)
        n_ast = np.where(u < p0, 0, np.where(u < p0 + p1, 1, 2))
        for need in (1, 2):
            pick = _pick(rng, A)
            ok = (n_ast >= need) & (pick >= 0)
            a_out[rows[ok], pick[ok]] += 1
            A[np.where(ok)[0], pick[ok]] = 0.0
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
                     joint_version: str = DEFAULT_VERSION, affinity: Optional[Mapping[str, tuple]] = None) -> GameDraws:
    """``d`` with ``players`` filled. ``skaters`` / ``goalies``: {'home': [...], 'away': [...]}; ``lam``: the regulation-goal rates {'home': lam_h, 'away': lam_a}
    (``d.inputs_stamp['rates']`` carries them). Team goals, periods and every other field of ``d`` are unchanged."""
    if d.periods is None or "OT" not in d.periods:
        raise ValueError("draws need the periods['OT'] credit to separate regulation goals")
    rng = np.random.default_rng(seed)
    players, stamp = {}, {}
    snap = d.inputs_stamp.get("goalie", {})
    ot_rng = np.random.default_rng([seed, 175])          # its own stream: the regulation allocation and the goalie draws do not move
    went_ot = None
    if league.p_shootout is not None:
        went_ot = ot_rng.random(d.n) >= league.p_shootout
    for side, opp, idx in (("home", "away", 0), ("away", "home", 1)):
        team = np.asarray(d.home if idx == 0 else d.away)
        reg = team - np.asarray(d.periods["OT"][idx])
        ppg = (pp_goal_share or {}).get(side, league.pp_goal_share)
        alloc = allocate_side(reg, skaters[side], league, float(ppg), rng, layer_params(joint_version)["s_share"], (affinity or {}).get(side))
        if went_ot is not None:
            ot = allocate_ot(np.asarray(d.periods["OT"][idx]) * went_ot, skaters[side], league, ot_rng, (affinity or {}).get(side))
            alloc = {pid: {k: a[k] + ot[pid][k] for k in a} for pid, a in alloc.items()}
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
                                 "note": "skater / goalie counts and lineup are caller-supplied, point-in-time; "
                                         + ("OT goal allocated, shootout not" if league.p_shootout is not None else "tie-break goal not allocated")}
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


# ------------------------------------------------------------------------------------------------ W174.5: the box inputs (default OFF)
PLAYER_FLAG = "PM_NHL_PLAYER_DRAWS"
LAST_GAMES = 10                  # the expected lineup is read from the team's last 10 finished games (the W161.4 / W164.4 recipe)
MAX_SKATERS, MIN_SKATERS = 18, 12
FINAL_AFTER = timedelta(hours=4)  # a game counts once start + 4 h is at or before as_of
_BOX_COLS = ["game_id", "season", "team_id", "player_id", "group", "toi_s", "goals", "assists", "sog", "pp_goals", "shots_against", "saves", "starter"]


def kalshi_codes(first: str, last: str) -> tuple:
    """Kalshi's player code(s) inside a prop ticker: first initial + surname, letters only ('Ryan', 'Nugent-Hopkins' -> 'RNUGENTHOPKINS'). Kalshi writes
    an accented letter both ways (observed: LAFRENIERE folded, SLAFKOVSK dropped), so a name with one has two codes."""
    def codes(x):
        x = str(x or "")
        folded = unicodedata.normalize("NFKD", x).encode("ascii", "ignore").decode()
        return [re.sub(r"[^A-Z]", "", v.upper()) for v in (folded, x.encode("ascii", "ignore").decode())]
    out = [f[:1] + l for f, l in zip(codes(first), codes(last)) if f and l]
    return tuple(dict.fromkeys(out))


def read_store(root, seasons, as_of: datetime):
    """(box rows of games finished by ``as_of``, with ``start``; {player_id: (first, last)} from those games' rosters). Column-pruned."""
    import pandas as pd
    root = Path(root)
    gl, bx, ro = [], [], []
    for s in seasons:
        g, b, r = (root / f"{k}_{s}.parquet" for k in ("games", "box_players", "rosters"))
        if not (g.exists() and b.exists() and r.exists()):
            continue
        gl.append(pd.read_parquet(g, columns=["game_id", "start_time_utc", "game_state"]))  # ledger-read-ok: one season's games table
        bx.append(pd.read_parquet(b, columns=_BOX_COLS))                                   # ledger-read-ok: one season, 13 columns
        ro.append(pd.read_parquet(r, columns=["game_id", "player_id", "first", "last"]))   # ledger-read-ok: one season's names
    if not gl:
        raise FileNotFoundError(f"no games/box_players/rosters parquet for {list(seasons)} under {root}")
    g = pd.concat(gl, ignore_index=True)
    g = g[g["game_state"].isin(["OFF", "FINAL"])]
    start = pd.to_datetime(g["start_time_utc"], utc=True)
    g = g.assign(start=start)[start + FINAL_AFTER <= pd.Timestamp(as_of)]
    start_of = dict(zip(g["game_id"].astype("int64"), g["start"]))
    box = pd.concat(bx, ignore_index=True)
    box = box.assign(start=box["game_id"].astype("int64").map(start_of)).dropna(subset=["start"])
    ros = pd.concat(ro, ignore_index=True)
    ros = ros.assign(start=ros["game_id"].astype("int64").map(start_of)).dropna(subset=["start"]).sort_values("start")
    ros = ros.drop_duplicates("player_id", keep="last")
    return box, {int(p): (f, l) for p, f, l in zip(ros["player_id"], ros["first"], ros["last"])}


def league_rates(box, season: int) -> LeagueRates:
    """League rates from the seasons BEFORE ``season`` in the store (the box keeps one)."""
    b = box[box["season"] < season]
    sk, gl = b[b["group"] != "goalies"], b[b["group"] == "goalies"]
    goals, shots, minutes = float(sk["goals"].sum()), float(sk["sog"].sum()), float(sk["toi_s"].sum()) / 60.0
    if not (goals and shots and minutes and float(gl["shots_against"].sum())):
        raise LookupError(f"no_prior_season_rates:{season}")
    p0 = 0.10                                                   # share of unassisted goals (the W164.4 split)
    p2 = float(np.clip(float(sk["assists"].sum()) / goals - (1 - p0), 0.0, 1 - p0))
    return LeagueRates(shooting_pct=goals / shots, shots_per_min=shots / minutes, assists_per_min=float(sk["assists"].sum()) / minutes,
                       assist_split=(p0, 1 - p0 - p2, p2), save_pct=float(gl["saves"].sum()) / float(gl["shots_against"].sum()),
                       p_unconfirmed_starts=0.8, pp_goal_share=float(sk["pp_goals"].sum()) / goals)


def shootout_share(root, seasons, season: int) -> Optional[float]:
    """Share of regular-season games tied after 60 minutes that went to a shootout, over the store's seasons BEFORE ``season``. None: not in the store."""
    import pandas as pd
    so = ot = 0
    for s in seasons:
        f = Path(root) / f"games_{s}.parquet"
        if s >= season or not f.exists():
            continue
        try:
            g = pd.read_parquet(f, columns=["game_type", "last_period_type"])  # ledger-read-ok: one season's games table
        except (ValueError, KeyError):
            continue
        g = g[g["game_type"] == 2]
        so, ot = so + int((g["last_period_type"] == "SO").sum()), ot + int((g["last_period_type"] == "OT").sum())
    return so / (so + ot) if so + ot else None


def team_inputs(box, names: Mapping, team_id: int) -> tuple:
    """(skaters, goalies, counts) of one team from its last ``LAST_GAMES`` finished games. Counts are through every finished game in the store.
    A skater is listed if they dressed in the team's latest game and have not dressed for another team since (W175.2: on 2025-26 this lists 93.9% skaters who
    play, against 85.9% for "3+ of the last 10"; 12_EXPLORATORY/nhl_props_live/lineup_rule.py). Anyone else is not in the draws: counted, never invented."""
    team = box[box["team_id"] == team_id]
    order = team.drop_duplicates("game_id").sort_values("start")["game_id"].tolist()[-LAST_GAMES:]
    recent = team[team["game_id"].isin(order)]
    rsk, rgl = recent[recent["group"] != "goalies"], recent[recent["group"] == "goalies"]
    agg = rsk.groupby("player_id")["toi_s"].agg(["size", "mean"])
    seen = len(agg)
    mine = box[box["player_id"].isin(rsk["player_id"].unique())]
    latest = mine.sort_values("start", kind="stable").drop_duplicates("player_id", keep="last").set_index("player_id")["team_id"]
    dressed = [p for p in rsk.loc[rsk["game_id"].isin(order[-1:]), "player_id"] if latest[p] == team_id]
    agg = agg[agg.index.isin(dressed)].sort_values("mean", ascending=False).head(MAX_SKATERS)
    if len(agg) < MIN_SKATERS or rgl.empty:
        raise LookupError(f"lineup_too_thin:{team_id}:{len(agg)}_skaters")
    tot = box[box["player_id"].isin(recent["player_id"].unique())].groupby("player_id")[["goals", "sog", "assists", "toi_s", "saves", "shots_against"]].sum()
    ppw = agg["mean"] ** 2 * (agg["mean"].rank(ascending=False, method="first") <= 12)
    ppw, evw = ppw / ppw.sum(), agg["mean"] / agg["mean"].sum()
    skaters = [Skater(str(int(p)), float(evw[p]), float(ppw[p]), float(tot.loc[p, "goals"]), float(tot.loc[p, "sog"]), float(tot.loc[p, "assists"]),
                      float(tot.loc[p, "toi_s"]) / 60.0) for p in agg.index]
    goalies = []
    for p, gg in rgl.groupby("player_id"):
        first, last = names.get(int(p), ("", ""))
        goalies.append(Goalie(str(int(p)), f"{first} {last}".strip(), float(tot.loc[p, "saves"]), float(tot.loc[p, "shots_against"]),
                              float((gg["starter"] == True).sum())))  # noqa: E712
    return skaters, goalies, {"skaters_seen": int(seen), "skaters_listed": len(skaters)}


def key_by_code(players: dict, names: Mapping) -> tuple:
    """(players re-keyed (side, Kalshi code, stat), {side: players with no code of their own}). A code two players of one side share is dropped for both."""
    codes_of = {(side, pid): kalshi_codes(*names.get(int(pid), ("", ""))) for side, pid, _stat in players}
    shared = {side: [c for (s, _p), cs in codes_of.items() if s == side for c in cs] for side in ("home", "away")}
    keys = {(s, p): [c for c in cs if shared[s].count(c) == 1] for (s, p), cs in codes_of.items()}
    out = {(s, c, stat): v for (s, p, stat), v in players.items() for c in keys[(s, p)]}
    return out, {side: sum(1 for (s, _p), cs in keys.items() if s == side and not cs) for side in shared}


def box_player_layer(store_root, seasons, *, season: int, team_ids: Mapping[str, int], row, as_of: datetime, env: Optional[Mapping] = None):
    """The ``player_layer`` callable ``board_draws.producers.produce_nhl`` applies, or None when ``PM_NHL_PLAYER_DRAWS`` is not "1" (draws unchanged).

    Output keys are Kalshi's (side, player code, stat) with stat goals / assists / points / saves. ``saves`` is the goalie's count GIVEN that he plays
    (Kalshi resolves a goalie who never enters at a fair price, and ``board_draws.price`` does not condition on ``started``), so it is drawn for every
    draw. Each prop is priced ALONE: the team draws' home / away goal correlation has the wrong sign (GG-2155), so no combination of these is to be read.
    A missing input keeps the team draws and stamps the reason; it never drops the game."""
    if (env if env is not None else os.environ).get(PLAYER_FLAG, "0") != "1":
        return None
    as_of = as_of if as_of.tzinfo else as_of.replace(tzinfo=timezone.utc)

    from prediction_market_bot.nhl_engine import player_usage_nhl

    def layer(d: GameDraws, joint_version: str = DEFAULT_VERSION) -> GameDraws:
        layer_params(joint_version)                             # unknown id: KeyError, the producer's counted skip
        try:
            box, names = read_store(store_root, seasons, as_of)
            league = dataclasses.replace(league_rates(box, season), p_shootout=shootout_share(store_root, seasons, season))
            sides = {s: team_inputs(box, names, int(t)) for s, t in team_ids.items()}
            affinity = usage_stamp = None
            if (env if env is not None else os.environ).get(player_usage_nhl.USAGE_FLAG, "0") == "1":      # W180.5: position and role
                sides, league, affinity, usage_stamp = player_usage_nhl.apply(store_root, seasons, box, sides, league, season)
            seed = int(hashlib.sha256(f"nhl_players|{d.game_id}|{as_of.isoformat()}".encode()).hexdigest()[:8], 16)
            rates = d.inputs_stamp["rates"]
            lam = {"home": float(rates["lam_h"]), "away": float(rates["lam_a"])}
            r = row.iloc[0] if hasattr(row, "iloc") else row
            out = add_player_layer(d, skaters={s: v[0] for s, v in sides.items()}, goalies={s: v[1] for s, v in sides.items()}, league=league, lam=lam,
                                   pp_goal_share={"home": pp_share_from_row(r, "h"), "away": pp_share_from_row(r, "a")}, seed=seed,
                                   joint_version=joint_version, affinity=affinity)
        except (FileNotFoundError, LookupError, ValueError) as e:
            stamp = dict(d.inputs_stamp)
            stamp["player_layer"] = {"source": MODEL_ID, "skipped": f"{type(e).__name__}: {e}"[:200]}
            return dataclasses.replace(d, inputs_stamp=stamp)
        rng = np.random.default_rng(seed + 1)
        players = {k: v for k, v in out.players.items() if k[2] in ("goals", "assists", "points")}
        for side, opp in (("home", "away"), ("away", "home")):
            for g in sides[side][1]:
                sv = _shrunk(g.saves, g.shots_against, league.m_save, league.save_pct)
                players[(side, g.pid, "saves")] = rng.poisson(lam[opp] * sv / (1.0 - sv), size=d.n)
        players, unkeyed = key_by_code(players, names)
        stamp = dict(out.inputs_stamp)
        through = box["start"].max()
        stamp["player_layer"] = dict(stamp["player_layer"], timestamp=through.strftime("%Y-%m-%dT%H:%M:%SZ"), priced="each prop alone (GG-2155)",
                                     lineup={s: v[2] for s, v in sides.items()}, players_without_a_unique_code=unkeyed)
        if usage_stamp is not None:
            stamp["player_layer"].update(source=usage_stamp["model_id"], usage=usage_stamp)
        return dataclasses.replace(out, players=players, inputs_stamp=stamp)

    return layer
