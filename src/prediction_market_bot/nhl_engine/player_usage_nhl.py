"""W180.5: tonight's role and who a skater plays with, from the shifts of games already played. SPEC: 12_EXPLORATORY/nhl_player_180/SPEC.md.

Nothing here reads the game being priced. Tonight's lines are not in the store, so a unit is the recent games' unit, weighted toward the latest (half-life 4 games).
  * position: rates are shrunk toward the forwards' or the defence's mean, not one league mean.
  * role: even-strength seconds and share of the team's power-play time, decayed by games ago; normalised over tonight's listed skaters, so an absent
    skater's minutes go to the others in proportion.
  * who with: for a goal by scorer s, a's assist weight is multiplied by (how often a was on the ice with s / how often a is on the ice at all) ** g.
    ``usage`` measures this; ``apply`` does NOT pass it on, because it added nothing on the judged seasons.
"""
from __future__ import annotations

import dataclasses
import json
from pathlib import Path
from typing import Mapping, Optional, Sequence

import numpy as np

WINDOW = 20          # games of history a skater's role and pairs are read from


def one_game(period, start_s, end_s, player_id, team_id, goalies: set) -> Optional[dict]:
    """{team_id: (pids, ev_sec, pp_sec, pair_ev, pair_pp)} of one game's skaters. Power play = more skaters than the other side, both goalies in."""
    t0 = (np.asarray(period) - 1) * 1200 + np.asarray(start_s)
    t1 = (np.asarray(period) - 1) * 1200 + np.asarray(end_s)
    pid, team = np.asarray(player_id), np.asarray(team_id)
    teams = sorted(set(team.tolist()))
    if len(teams) != 2:
        return None
    T = int(t1.max())
    M, ids, G = {}, {}, {}
    for t in teams:
        ids[t] = sorted(set(pid[team == t].tolist()) - goalies)
        col = {p: j for j, p in enumerate(ids[t])}
        m, g = np.zeros((T, len(ids[t])), np.float32), np.zeros(T, bool)
        for k in np.where(team == t)[0]:
            a, b, p = int(t0[k]), int(t1[k]), int(pid[k])
            if p in goalies:
                g[a:b] = True
            else:
                m[a:b, col[p]] = 1
        M[t], G[t] = m, g
    n = {t: M[t].sum(axis=1) for t in teams}
    out = {}
    for t, o in (teams, teams[::-1]):
        pp = (n[t] > n[o]) & G[t] & G[o]
        ev = (n[t] == n[o]) & (n[t] > 0)
        out[int(t)] = (np.array(ids[t], np.int64), M[t][ev].sum(axis=0), M[t][pp].sum(axis=0), M[t][ev].T @ M[t][ev], M[t][pp].T @ M[t][pp])
    return out


def usage(listed: Sequence[int], history: Mapping[int, Sequence[tuple]], games: Mapping[int, dict], *, half_life: float, g: float,
          pair_prior_s: float = 300.0) -> dict:
    """``history``: {pid: [(game_id, team_id), ...]} oldest first, finished games only. ``games``: {game_id: one_game(...)}.
    Returns ev / pp shares over ``listed`` (each sums to 1; pp is None when no power-play time was seen) and the (scorer, assister) multipliers."""
    K = len(listed)
    col = {int(p): j for j, p in enumerate(listed)}
    ev, pp = np.zeros(K), np.zeros(K)
    # per ordered pair (s, a), over s's games in which a also dressed for the same side: seconds together, and what a's overall presence predicts
    tog = {k: np.zeros((K, K)) for k in ("ev", "pp")}
    exp = {k: np.zeros((K, K)) for k in ("ev", "pp")}
    for i, p in enumerate(listed):
        hist = [h for h in history.get(int(p), ()) if h[0] in games and h[1] in games[h[0]]][-WINDOW:]
        we = wp = 0.0
        num_e = num_p = 0.0
        for ago, (gid, team) in enumerate(reversed(hist)):
            pids, ev_s, pp_s, pair_ev, pair_pp = games[gid][team]
            at = {int(q): j for j, q in enumerate(pids)}
            me = at.get(int(p))
            if me is None:
                continue
            w = 0.5 ** (ago / half_life)
            num_e, we = num_e + w * ev_s[me], we + w
            team_pp = float(pp_s.max()) if len(pp_s) else 0.0      # the busiest skater's PP time: the denominator of a unit share
            team_pp = max(team_pp, float(pp_s.sum()) / 5.0)
            if team_pp > 0:
                num_p, wp = num_p + w * pp_s[me], wp + w * team_pp
            idx = np.fromiter((at.get(q, -1) for q in col), np.int64, K)       # each listed skater's column in that game
            mask = (idx >= 0) & (idx != me)
            m = idx[mask]
            for key, sec, pair in (("ev", ev_s, pair_ev), ("pp", pp_s, pair_pp)):
                total = float(sec.sum()) / 5.0
                if total > 0 and sec[me] > 0:
                    tog[key][i, mask] += w * pair[me, m]
                    exp[key][i, mask] += w * sec[me] * np.minimum(sec[m] / total, 1.0)
        ev[i] = num_e / we if we else np.nan
        pp[i] = num_p / wp if wp else 0.0
    ev = np.where(np.isnan(ev), np.nanmin(ev) if np.isfinite(ev).any() else 1.0, ev)
    aff = {k: ((tog[k] + pair_prior_s) / (exp[k] + pair_prior_s)) ** g for k in tog}
    return {"ev": ev / ev.sum(), "pp": pp / pp.sum() if pp.sum() > 0 else None, "aff_ev": aff["ev"], "aff_pp": aff["pp"]}


# ------------------------------------------------------------------------------------------------ the layer's inputs (default OFF)
USAGE_FLAG = "PM_NHL_PLAYER_USAGE"
UNASSISTED = 0.064                                     # regulation goals with no assist, fit seasons 2022-23 to 2024-25 (the layer assumed 0.10)
# chosen on 2022-23 to 2024-25 (12_EXPLORATORY/nhl_player_180/RESULT_W180_5.md)
PARAMS = dict(half_life=4.0, g=1.0, m_shooting_x=0.5, m_volume_x=1.0, m_assist_x=1.0)


def league_with_usage(league, params: Optional[dict] = None):
    """``league`` with the measured unassisted share (mean assists per goal unchanged) and the fitted shrink sizes."""
    p = params or PARAMS
    per_goal = league.assist_split[1] + 2 * league.assist_split[2]
    p2 = float(np.clip(per_goal - (1 - UNASSISTED), 0.0, 1 - UNASSISTED))
    return dataclasses.replace(league, assist_split=(UNASSISTED, 1 - UNASSISTED - p2, p2),
                               **{k: getattr(league, k) * p[k + "_x"] for k in ("m_shooting", "m_volume", "m_assist")})


def position_priors(box, season: int) -> dict:
    """{'forwards' | 'defense': (shooting_pct, shots_per_min, assists_per_min)} from the seasons before ``season``. A defenceman shoots about half as
    well as a forward; one league-wide prior overrates every defenceman's goals and underrates every forward's."""
    b = box[box["season"] < season]
    out = {}
    for group, g in b[b["group"] != "goalies"].groupby("group"):
        goals, shots, minutes = float(g["goals"].sum()), float(g["sog"].sum()), float(g["toi_s"].sum()) / 60.0
        if goals and shots and minutes:
            out[group] = (goals / shots, shots / minutes, float(g["assists"].sum()) / minutes)
    return out


def skaters_with_usage(skaters, u: dict, priors: Optional[Mapping[int, tuple]] = None) -> list:
    """``priors``: {pid: the prior of that skater's position}."""
    return [dataclasses.replace(s, ev_share=float(u["ev"][i]), pp_share=float(u["pp"][i]) if u["pp"] is not None else s.pp_share,
                                prior=(priors or {}).get(int(s.pid))) for i, s in enumerate(skaters)]


# ------------------------------------------------------------------------------------------------ young players (W181.3)
MODEL_ID = "nhl_engine_player_layer_usage_v2"           # role (W180.5) plus a draft prior for young players with little history
NEW_GAMES, NEW_AGE = 40, 25
BIO = Path(__file__).with_name("young_skaters.json")    # {player id: [birth date, draft band]}, public NHL API 2026-12-25, born after mid 1999
# (shooting_pct, shots_per_min, assists_per_min) of each group's first NEW_GAMES games, seasons before 2025-26 (12_EXPLORATORY/nhl_181/players.py)
NEW_PRIORS = {("defense", "top10"): (0.0564, 0.07305, 0.01632), ("defense", "round1"): (0.0696, 0.0555, 0.0124),
              ("defense", "rounds23"): (0.05211, 0.06269, 0.01159), ("defense", "later"): (0.04775, 0.06098, 0.00922),
              ("forwards", "top10"): (0.10672, 0.12235, 0.01959), ("forwards", "round1"): (0.09618, 0.10698, 0.0138),
              ("forwards", "rounds23"): (0.11845, 0.09814, 0.01334), ("forwards", "later"): (0.10294, 0.09846, 0.012)}


def new_player_priors(box, season: int, group: Mapping[int, str]) -> dict:
    """{pid: prior} of skaters 25 or under with under 40 games in this season and the one before, aged at the store's latest game. A player with no
    birth date on file keeps the position prior."""
    held = box[box["season"] >= season - 1].groupby("player_id").size().to_dict()
    today = np.datetime64(box["start"].max().strftime("%Y-%m-%d"))
    out = {}
    for pid, (born, draft) in json.loads(BIO.read_text()).items():
        p = int(pid)
        if p in group and held.get(p, 0) < NEW_GAMES and (today - np.datetime64(born)) / np.timedelta64(365, "D") <= NEW_AGE:
            prior = NEW_PRIORS.get((group[p], draft))
            if prior:
                out[p] = prior
    return out


def read_games(root, seasons, game_ids, goalies: set) -> dict:
    """``one_game`` of each id that has shifts in the store."""
    import pyarrow as pa
    import pyarrow.compute as pc
    import pyarrow.parquet as pq
    want, out = sorted(int(x) for x in game_ids), {}
    for s in seasons:
        f = Path(root) / f"shifts_{s}.parquet"
        if not f.exists():
            continue
        ids, keep = pa.array(want), []          # a batch at a time: read whole, the season's shifts cost ~90 MB of the server's 300
        for b in pq.ParquetFile(f).iter_batches(batch_size=65536, columns=["game_id", "player_id", "team_id", "period", "start_s", "end_s"]):
            keep.append(b.filter(pc.is_in(b.column("game_id"), value_set=ids.cast(b.column("game_id").type))))
        if not keep:
            continue
        sh = pa.Table.from_batches(keep).to_pandas()
        sh = sh.dropna().drop_duplicates(["game_id", "player_id", "period", "start_s"])
        sh = sh[(sh.end_s > sh.start_s) & (sh.period <= 11)]
        for gid, g in sh.groupby("game_id", sort=False):
            r = one_game(g.period, g.start_s, g.end_s, g.player_id, g.team_id, goalies)
            if r is not None:
                out[int(gid)] = r
    return out


def apply(root, seasons, box, sides: Mapping[str, tuple], league, season: int) -> tuple:
    """(sides, league, affinity=None, stamp) for ``player_layer_v1.box_player_layer``. Linemate affinity is not passed on: it did not help on the judged seasons
    (RESULT_W180_5.md). ``box``: its point-in-time box rows. ``sides``: its
    {side: (skaters, goalies, counts)}. No shifts for a side's recent games raises LookupError: the producer keeps the team draws and says why."""
    skate = box[box["group"] != "goalies"].sort_values("start", kind="stable")
    goalies = set(box.loc[box["group"] == "goalies", "player_id"].astype(int))
    history = {}
    for side, (sk, _g, _c) in sides.items():
        pids = [int(s.pid) for s in sk]
        mine = skate[skate["player_id"].isin(pids)].groupby("player_id").tail(WINDOW)
        history[side] = {int(p): list(zip(g.game_id.astype(int), g.team_id.astype(int))) for p, g in mine.groupby("player_id")}
    games = read_games(root, seasons, {gid for h in history.values() for v in h.values() for gid, _t in v}, goalies)
    by_group = position_priors(box, season)
    group = dict(zip(skate.player_id.astype(int), skate["group"]))          # latest last
    priors = {p: by_group[g] for p, g in group.items() if g in by_group}
    young = new_player_priors(box, season, group)
    priors.update(young)
    out, stamp = {}, {}
    for side, (sk, gl, counts) in sides.items():
        have = sum(gid in games for v in history[side].values() for gid, _t in v)
        total = sum(len(v) for v in history[side].values())
        if not total or have < 0.5 * total:
            raise LookupError(f"usage_shifts_missing:{side}:{have}_of_{total}")
        u = usage([int(s.pid) for s in sk], history[side], games, half_life=PARAMS["half_life"], g=PARAMS["g"])
        out[side] = (skaters_with_usage(sk, u, priors), gl, counts)
        stamp[side] = {"player_games_with_shifts": have, "of": total, "pp_from_shifts": u["pp"] is not None,
                       "new_player_priors": sum(int(x.pid) in young for x in sk)}
    return out, league_with_usage(league), None, {"model_id": MODEL_ID, "params": dict(PARAMS), "unit_rule": "recent games' unit", "linemates": False, "sides": stamp}
