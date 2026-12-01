"""Point-in-time NHL skater and goalie archetype mixtures (W136.2).

Mass-tier classifier, no human label. Same shape as ``nfl_pit_archetype`` / ``nba_pit_archetype``: ``fit`` stores the mean and sd of
each profile feature per position group from TRAINING data only; ``assign`` z-scores a point-in-time profile with those stored
numbers and turns fixed, signed per-archetype scores into a softmax mixture. Scores are fixed combinations of named signals
(written below, not tuned). Two named choices, neither fitted to any outcome: TEMP and RELIAB_K.

Data: the NHL event store only (``exp_output/NHL_EVENTS``: games, events, box_players, rosters; public NHL API, $0). Profile at
date D = regular-season (game_type 2) games in the previous season and the current season with ``game_date_et`` strictly before D.
Season label = the calendar year the season STARTS (2025 = 2025-26), as in the store. ``fit`` refuses any training profile dated
after FIT_CUTOFF (2026-06-30), and the training profile is built from games strictly before its own date, so no fit row uses a
game after the cutoff.

Position groups: F (C / L / R), D, G.

Danger geometry: shot distance to the net the shooter attacks (net at x = +-89, y = 0, rink feet), from the event x / y and
``home_defending_side``. "Danger" = unblocked attempt within DANGER_FT; "perimeter" = beyond PERIM_FT. Rebound = a save followed by
another unblocked attempt by the same team in the same period within 3 s with no stoppage / faceoff / penalty between.

Not derivable from the store (registered gaps, absent from every score): rush vs cycle share (no zone-entry tag), defensive-zone
starts (zone of a faceoff is relative to an owner whose side is not tagged; not built rather than guessed), PP / PK time on ice
(box score has no strength split; ``pp_att_share`` is an attempt-share PROXY), expected-goals model (save % by danger band is used
instead), screens / traffic, goalie glove / blocker side, true goals saved above expected, and seasons before 2025 (the Mac and box
copies hold 2025-26 and 2026-27 only; 2015-2024 are fetchable at $0 and not fetched in this block).
"""
from __future__ import annotations

import datetime as dt
import math
from typing import Mapping

import numpy as np
import pandas as pd

VERSION = "pit-nhl-archetype-w136.2-v1"
FIT_CUTOFF = dt.date(2026, 6, 30)
TEMP = 0.75                      # softmax temperature (named choice)
MIN_W = 0.10                     # weights below this are dropped, rest renormalised
MAX_ARCH = 3
GROUPS = ("F", "D", "G")
POS_GROUP = {"C": "F", "L": "F", "R": "F", "D": "D", "G": "G"}
NET_X = 89.0
DANGER_FT, PERIM_FT = 25.0, 45.0
REBOUND_S = 3
MIN_VOL = {"F": 12000.0, "D": 12000.0, "G": 400.0}        # TOI seconds (skaters) / shots against (goalies) in the window
RELIAB_K = {"F": 30000.0, "D": 30000.0, "G": 800.0}        # named choice: pseudo-volume for the confidence shrink
STARTER_TOI_S = 1800                                       # a goalie appearance of 30+ min counts as a start
ARCHETYPES = {
    "F": {"PIT-NHL-F-SLOT": "Slot / high-danger shooter", "PIT-NHL-F-VOL": "Perimeter volume shooter",
          "PIT-NHL-F-PP": "Power-play weapon (top-unit minutes)", "PIT-NHL-F-PHYS": "Physical / penalty-prone grinder",
          "PIT-NHL-F-DEF": "Defensive-minded forward", "PIT-NHL-F-BAL": "Balanced forward"},
    "D": {"PIT-NHL-D-OFF": "Offensive defenseman (point volume)", "PIT-NHL-D-SHUT": "Shutdown / shot-blocking defenseman",
          "PIT-NHL-D-MIN": "Minutes-eating two-way defenseman", "PIT-NHL-D-BAL": "Balanced defenseman"},
    "G": {"PIT-NHL-G-HD": "High-danger stopper", "PIT-NHL-G-LOW": "Low-danger reliable", "PIT-NHL-G-CTRL": "Rebound controller",
          "PIT-NHL-G-LEAK": "Rebound-prone", "PIT-NHL-G-WORK": "Workhorse starter", "PIT-NHL-G-BAL": "Balanced goalie"},
}
FEATURES = {
    "F": ["toi_pg", "att60", "danger_share", "perim_share", "pp_att_share", "hits60", "blk60", "take60", "give60", "pim60"],
    "D": ["toi_pg", "att60", "danger_share", "perim_share", "pp_att_share", "hits60", "blk60", "take60", "give60", "pim60"],
    "G": ["sv_low", "sv_mid", "sv_high", "reb_rate", "toi_pg", "start_share"],
}
UNBUILT = ("rush_vs_cycle", "defensive_zone_starts", "pp_pk_toi", "expected_goals", "screens_traffic", "seasons_before_2025")
SHOT_TYPES = ("shot-on-goal", "goal", "missed-shot")       # unblocked attempts that carry the shooter's location
BREAKERS = ("stoppage", "faceoff", "penalty", "period-end", "delayed-penalty")


def season_of(as_of: dt.date) -> int:
    return as_of.year if as_of >= dt.date(as_of.year, 8, 1) else as_of.year - 1


def _per(n, d, k):
    return k * n / d if d else np.nan


def shot_table(events: pd.DataFrame) -> pd.DataFrame:
    """Unblocked attempts with distance to the attacked net, danger band, power-play flag, and a rebound-follows flag per save."""
    e = events[events["period_type"].isin(["REG", "OT"]) & events["type"].isin(SHOT_TYPES + ("blocked-shot",) + BREAKERS)]
    e = e.sort_values(["game_id", "sort_order"]).copy()
    nxt = e.groupby("game_id")[["type", "owner_team_id", "period", "time_in_period_s"]].shift(-1)
    is_shot = e["type"].isin(SHOT_TYPES)
    e["rebound_next"] = (is_shot & nxt["type"].isin(SHOT_TYPES) & (nxt["owner_team_id"] == e["owner_team_id"])
                         & (nxt["period"] == e["period"]) & ((nxt["time_in_period_s"] - e["time_in_period_s"]).between(0, REBOUND_S)))
    s = e[is_shot].dropna(subset=["x", "y", "shooter_id"]).copy()
    s["shooter_id"] = s["shooter_id"].astype("int64")
    s["goalie_id"] = s["goalie_id"].astype("Int64")
    home_att_x = np.where(s["home_defending_side"] == "right", -NET_X, NET_X)
    att_x = np.where(s["owner_is_home"].astype(bool), home_att_x, -home_att_x)
    s["dist"] = np.hypot(np.abs(s["x"] - att_x), s["y"])
    s["danger"] = (s["dist"] <= DANGER_FT).astype(int)
    s["perim"] = (s["dist"] >= PERIM_FT).astype(int)
    own = np.where(s["owner_is_home"].astype(bool), s["home_skaters"], s["away_skaters"])
    opp = np.where(s["owner_is_home"].astype(bool), s["away_skaters"], s["home_skaters"])
    s["pp"] = (own > opp).astype(int)
    return s


def window(tables: Mapping[str, pd.DataFrame], as_of: dt.date) -> dict[str, pd.DataFrame]:
    """Regular-season games in (season-1, season) with game_date_et strictly before ``as_of``; every table cut to those games."""
    g = tables["games"]
    season = season_of(as_of)
    d = pd.to_datetime(g["game_date_et"]).dt.date
    keep = g[(g["game_type"] == 2) & g["season"].isin([season - 1, season]) & (d < as_of) & g["game_state"].isin(["OFF", "FINAL"])]
    ids = set(keep["game_id"])
    return {"games": keep, "events": tables["events"][tables["events"]["game_id"].isin(ids)],
            "box": tables["box_players"][tables["box_players"]["game_id"].isin(ids)]}


def skater_profiles(w: Mapping[str, pd.DataFrame], shots: pd.DataFrame, group: str) -> pd.DataFrame:
    box = w["box"]
    box = box[box["group"].isin(["forwards", "defense"]) & (box["toi_s"] > 0)]
    pos = box.groupby("player_id")["position"].agg(lambda s: s.mode().iat[0])
    ev = w["events"]
    f = box.groupby("player_id").agg(toi=("toi_s", "sum"), gp=("game_id", "nunique"), hits=("hits", "sum"), blk=("blocked", "sum"),
                                     take=("takeaways", "sum"), give=("giveaways", "sum"), pim=("pim", "sum"))
    f["group"] = pos.map(POS_GROUP)
    f = f[f["group"] == group].copy()
    blocked_att = ev[ev["type"] == "blocked-shot"].dropna(subset=["shooter_id"]).astype({"shooter_id": "int64"}).groupby("shooter_id").size()
    sh = shots[shots["game_id"].isin(set(w["games"]["game_id"]))]
    g = sh.groupby("shooter_id").agg(unb=("dist", "size"), danger=("danger", "sum"), perim=("perim", "sum"), pp=("pp", "sum"))
    f = f.join(g).join(blocked_att.rename("blocked_att")).fillna({"unb": 0, "danger": 0, "perim": 0, "pp": 0, "blocked_att": 0})
    f["att60"] = 3600 * (f["unb"] + f["blocked_att"]) / f["toi"]
    f["danger_share"] = f["danger"] / f["unb"].replace(0, np.nan)
    f["perim_share"] = f["perim"] / f["unb"].replace(0, np.nan)
    f["pp_att_share"] = f["pp"] / f["unb"].replace(0, np.nan)
    for k, c in (("hits60", "hits"), ("blk60", "blk"), ("take60", "take"), ("give60", "give"), ("pim60", "pim")):
        f[k] = 3600 * f[c] / f["toi"]
    f["toi_pg"] = f["toi"] / f["gp"] / 60.0
    f["volume"] = f["toi"]
    return f[f["volume"] >= MIN_VOL[group]]


def goalie_profiles(w: Mapping[str, pd.DataFrame], shots: pd.DataFrame) -> pd.DataFrame:
    box = w["box"]
    gb = box[(box["group"] == "goalies") & (box["toi_s"] > 0)]
    team_games = w["box"].groupby("team_id")["game_id"].nunique()
    sh = shots[shots["type"].isin(["shot-on-goal", "goal"]) & shots["goalie_id"].notna() & shots["game_id"].isin(set(w["games"]["game_id"]))].copy()
    sh["goal"] = (sh["type"] == "goal").astype(int)
    sh["band"] = np.where(sh["danger"] == 1, "high", np.where(sh["perim"] == 1, "low", "mid"))
    # a rebound counts against the goalie who made the save, so it is read off saves only
    saves = sh[sh["goal"] == 0]
    f = gb.groupby("player_id").agg(toi=("toi_s", "sum"), gp=("game_id", "nunique"), team=("team_id", "last"),
                                    starts=("toi_s", lambda s: int((s >= STARTER_TOI_S).sum())), sa=("shots_against", "sum"))
    for band in ("low", "mid", "high"):
        b = sh[sh["band"] == band].groupby("goalie_id").agg(n=("goal", "size"), ga=("goal", "sum"))
        f[f"sv_{band}"] = (1 - b["ga"] / b["n"]).reindex(f.index)
    f["reb_rate"] = saves.groupby("goalie_id")["rebound_next"].mean().reindex(f.index)
    f["toi_pg"] = f["toi"] / f["gp"] / 60.0
    f["start_share"] = f["starts"] / f["team"].map(team_games)
    f["volume"] = f["sa"]
    return f[f["volume"] >= MIN_VOL["G"]]


def profiles_as_of(tables: Mapping[str, pd.DataFrame], as_of: dt.date, shots: pd.DataFrame | None = None) -> dict[str, pd.DataFrame]:
    """One profile table per group (index = NHL player id) from games strictly before ``as_of``; volume floor applied.
    ``shots`` = shot_table() of the full store, passed in to avoid recomputing per snapshot; it is cut to the window's games."""
    w = window(tables, as_of)
    shots = shot_table(w["events"]) if shots is None else shots
    out = {}
    for grp in GROUPS:
        f = goalie_profiles(w, shots) if grp == "G" else skater_profiles(w, shots, grp)
        f["data_through"] = pd.to_datetime(w["games"]["game_date_et"]).dt.date.max() if len(w["games"]) else None
        out[grp] = f
    return out


def fit(train: Mapping[str, list[tuple[dt.date, pd.DataFrame]]]) -> dict:
    """train[group] = list of (as_of_date, profile table). Stores mu / sd per group. Refuses any date after FIT_CUTOFF."""
    params: dict = {"version": VERSION, "fit_cutoff": FIT_CUTOFF.isoformat(), "pos": {}}
    dates = []
    for grp, tabs in train.items():
        for d, _ in tabs:
            if d > FIT_CUTOFF:
                raise ValueError(f"fit row dated {d} is after the fit cutoff {FIT_CUTOFF}")
            dates.append(d)
        t = pd.concat([x for _, x in tabs])
        feats = FEATURES[grp]
        params["pos"][grp] = {"mu": t[feats].mean().to_dict(), "sd": t[feats].std(ddof=0).replace(0, 1.0).to_dict(), "n_train": int(len(t))}
    params["fit_as_of_max"] = max(dates).isoformat() if dates else None
    return params


def scores(grp: str, f: pd.DataFrame, params: Mapping) -> pd.DataFrame:
    p = params["pos"][grp]
    mu, sd = pd.Series(p["mu"]), pd.Series(p["sd"])
    z = ((f[FEATURES[grp]] - mu) / sd).fillna(0.0)          # a missing signal contributes nothing (neither for nor against)
    s = pd.DataFrame(index=f.index)
    if grp == "F":
        s["PIT-NHL-F-SLOT"] = z.danger_share + 0.5 * z.att60 - 0.5 * z.perim_share
        s["PIT-NHL-F-VOL"] = z.att60 + z.perim_share - 0.5 * z.danger_share
        s["PIT-NHL-F-PP"] = z.pp_att_share + 0.5 * z.toi_pg
        s["PIT-NHL-F-PHYS"] = z.hits60 + 0.6 * z.pim60 + 0.4 * z.blk60 - 0.4 * z.att60
        s["PIT-NHL-F-DEF"] = z.blk60 + 0.6 * z.take60 - 0.4 * z.give60 - 0.5 * z.att60
        s["PIT-NHL-F-BAL"] = -z.abs().mean(axis=1) * 2.0
    elif grp == "D":
        s["PIT-NHL-D-OFF"] = z.att60 + z.perim_share + 0.6 * z.pp_att_share
        s["PIT-NHL-D-SHUT"] = z.blk60 + 0.6 * z.hits60 - 0.5 * z.att60
        s["PIT-NHL-D-MIN"] = z.toi_pg + 0.4 * z.take60 - 0.4 * z.give60
        s["PIT-NHL-D-BAL"] = -z.abs().mean(axis=1) * 2.0
    else:
        s["PIT-NHL-G-HD"] = z.sv_high + 0.4 * z.sv_mid
        s["PIT-NHL-G-LOW"] = z.sv_low + 0.4 * z.sv_mid
        s["PIT-NHL-G-CTRL"] = -z.reb_rate
        s["PIT-NHL-G-LEAK"] = z.reb_rate
        s["PIT-NHL-G-WORK"] = z.toi_pg + z.start_share
        s["PIT-NHL-G-BAL"] = -z.abs().mean(axis=1) * 2.0
    return s


def assign(grp: str, f: pd.DataFrame, params: Mapping) -> pd.DataFrame:
    """One row per player: weights (dict, sums to 1 over <= MAX_ARCH archetypes), confidence, top."""
    s = scores(grp, f, params)
    e = np.exp(s.sub(s.max(axis=1), axis=0) / TEMP)
    w = e.div(e.sum(axis=1), axis=0)
    k, rows = w.shape[1], []
    for pid, r in w.iterrows():
        top = r.sort_values(ascending=False, kind="stable").head(MAX_ARCH)
        top = top[top >= MIN_W] if (top >= MIN_W).any() else top.head(1)
        top = top / top.sum()
        h = -(r * np.log(r.clip(lower=1e-12))).sum() / math.log(k)
        vol = float(f.loc[pid, "volume"])
        wd = {a: round(float(v), 4) for a, v in top.items()}
        last = list(wd)[-1]
        wd[last] = round(1.0 - sum(v for a, v in wd.items() if a != last), 4)
        rows.append({"pid": pid, "weights": wd, "confidence": round(float((1 - h) * vol / (vol + RELIAB_K[grp])), 4),
                     "top": top.index[0], "volume": vol})
    return pd.DataFrame(rows).set_index("pid")
