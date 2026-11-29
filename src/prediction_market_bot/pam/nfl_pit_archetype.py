"""Point-in-time NFL skill-position archetype mixtures: QB, RB, WR, TE (W133.3).

Mass-tier classifier, no human label. Same shape as ``nba_pit_archetype``: ``fit`` stores the mean and sd of each profile
feature per position from TRAINING seasons only (end-of-season profiles, volume floor on the floor); ``assign`` z-scores a
point-in-time profile with those stored numbers and turns fixed, signed per-archetype scores into a softmax mixture. The
score of each archetype is a fixed combination of named signals (written below, not tuned). Two named choices, neither
fitted to any outcome: TEMP (softmax temperature) and RELIAB_K (volume of pseudo-evidence for the confidence shrink).

Profile at date D for a player = regular-season plays in the previous season and the current season strictly before D,
from nflverse play-by-play only (the same columns exist for every season, 2026 included, so fit and use share one
definition). Train profiles are end-of-season profiles as of 1 March of the next year, so no fit row uses a play after
FIT_CUTOFF (2026-06-30); ``fit`` refuses any training profile dated later.

Not derivable from pbp (registered gaps, scored 0 / absent): true pressure (nflverse participation ``was_pressure``
stops at 2025 and is absent for 2026, so pressure is proxied by hit-or-sack), route-level coverage faced, snap share
(blocking role of a TE), formation / motion splits (FTN covers 2022+ only).
"""
from __future__ import annotations

import datetime as dt
import math
from typing import Mapping

import numpy as np
import pandas as pd

VERSION = "pit-nfl-archetype-w133.3-v1"
FIT_CUTOFF = dt.date(2026, 6, 30)
TEMP = 0.75                                   # softmax temperature (named choice)
MIN_W = 0.10                                  # weights below this are dropped, rest renormalised
MAX_ARCH = 3
POSITIONS = ("QB", "RB", "WR", "TE")
MIN_VOL = {"QB": 150, "RB": 60, "WR": 40, "TE": 30}        # dropbacks / touches / targets in the window
RELIAB_K = {"QB": 300.0, "RB": 150.0, "WR": 100.0, "TE": 100.0}   # named choice
ARCHETYPES = {
    "QB": {"PIT-QB-DEEP": "Vertical passer", "PIT-QB-QUICK": "Quick-game distributor", "PIT-QB-MOBILE": "Mobile playmaker",
           "PIT-QB-HOLD": "Hold-and-absorb (pressure-prone)", "PIT-QB-BAL": "Balanced distributor"},
    "RB": {"PIT-RB-WORK": "Workhorse / goal-line back", "PIT-RB-RECV": "Receiving back", "PIT-RB-EXPL": "Explosive runner",
           "PIT-RB-POWER": "Inside power runner"},
    "WR": {"PIT-WR-VERT": "Vertical stretcher", "PIT-WR-YAC": "YAC / short-game weapon", "PIT-WR-VOL": "Volume target earner",
           "PIT-WR-SLOT": "Middle-of-field chain-mover"},
    "TE": {"PIT-TE-SEAM": "Seam stretcher", "PIT-TE-YAC": "YAC tight end", "PIT-TE-VOL": "Volume receiving tight end",
           "PIT-TE-INLINE": "Inline / low-volume tight end"},
}
FEATURES = {
    "QB": ["adot", "deep_rate", "short_rate", "sack_rate", "pressure_proxy", "sack_per_pressure", "scramble_rate", "designed_run_rate"],
    "RB": ["carry_share", "tgt_share", "explosive_rate", "ypc", "inside_rate", "gl_share", "rec_adot"],
    "WR": ["adot", "deep_rate", "short_rate", "tgt_share", "ay_share", "yac_oe", "middle_rate"],
    "TE": ["adot", "deep_rate", "short_rate", "tgt_share", "ay_share", "yac_oe", "middle_rate"],
}
UNBUILT = ("true_pressure", "coverage_faced", "snap_share", "formation_motion")


def _s(x) -> pd.Series:
    return x if isinstance(x, pd.Series) else pd.Series(x)


def window(pbp: pd.DataFrame, as_of: dt.date) -> pd.DataFrame:
    """Regular-season plays in (season-1, season) strictly before ``as_of``; season = the one ``as_of`` falls in."""
    season = as_of.year if as_of >= dt.date(as_of.year, 8, 1) else as_of.year - 1
    d = pd.to_datetime(pbp["game_date"]).dt.date
    m = (pbp["season_type"] == "REG") & pbp["season"].isin([season - 1, season]) & (d < as_of)
    return pbp[m]


def _ratio_share(num: pd.DataFrame, den: pd.DataFrame, key: str, ncol: str, dcol: str) -> pd.Series:
    """sum(player count) / sum(team count over the player's team-seasons), weighted by the team count (ratio of sums)."""
    g = num.groupby([key, "posteam", "season"])[ncol].sum().rename("n").reset_index()
    g = g.merge(den[["posteam", "season", dcol]], on=["posteam", "season"], how="left")
    g = g.groupby(key).agg(n=("n", "sum"), d=(dcol, "sum"))
    return (g["n"] / g["d"].replace(0, np.nan))


def qb_profiles(w: pd.DataFrame, ids: set[str]) -> pd.DataFrame:
    att = w[(w["pass_attempt"] == 1) & w["passer_player_id"].isin(ids)]
    sk = w[(w["sack"] == 1) & w["passer_player_id"].isin(ids)]
    sc = w[(w["qb_scramble"] == 1) & w["rusher_player_id"].isin(ids)]
    dr = w[(w["rush_attempt"] == 1) & (w["qb_scramble"] != 1) & (w["qb_kneel"] != 1) & w["rusher_player_id"].isin(ids)]
    a = att.dropna(subset=["air_yards"]).groupby("passer_player_id")
    hit_only = att[(att["qb_hit"] == 1)].groupby("passer_player_id").size()
    f = pd.DataFrame({"attempts": att.groupby("passer_player_id").size(), "sacks": sk.groupby("passer_player_id").size(),
                      "scrambles": sc.groupby("rusher_player_id").size(), "designed": dr.groupby("rusher_player_id").size(),
                      "adot": a["air_yards"].mean(), "deep_rate": a["air_yards"].apply(lambda s: (s >= 20).mean()),
                      "short_rate": a["air_yards"].apply(lambda s: (s <= 5).mean()), "hit_only": hit_only}).fillna(
        {"sacks": 0, "scrambles": 0, "designed": 0, "hit_only": 0})
    f = f[f["attempts"].notna()]
    f["dropbacks"] = f["attempts"] + f["sacks"] + f["scrambles"]
    f["sack_rate"] = f["sacks"] / f["dropbacks"]
    f["pressure_proxy"] = (f["hit_only"] + f["sacks"]) / f["dropbacks"]
    f["sack_per_pressure"] = f["sacks"] / (f["hit_only"] + f["sacks"]).replace(0, np.nan)
    f["scramble_rate"] = f["scrambles"] / f["dropbacks"]
    f["designed_run_rate"] = f["designed"] / (f["dropbacks"] + f["designed"])
    f["volume"] = f["dropbacks"]
    return f


def _team_denoms(w: pd.DataFrame) -> pd.DataFrame:
    p = w[(w["pass_attempt"] == 1)].groupby(["posteam", "season"]).agg(team_att=("pass_attempt", "size"), team_ay=("air_yards", "sum"))
    r = w[(w["rush_attempt"] == 1) & (w["qb_scramble"] != 1)].groupby(["posteam", "season"]).size().rename("team_car")
    gl = w[(w["rush_attempt"] == 1) & (w["qb_scramble"] != 1) & (w["yardline_100"] <= 5)].groupby(["posteam", "season"]).size().rename("team_gl")
    return p.join(r, how="outer").join(gl, how="outer").fillna(0).reset_index()


def rb_profiles(w: pd.DataFrame, ids: set[str]) -> pd.DataFrame:
    den = _team_denoms(w)
    car = w[(w["rush_attempt"] == 1) & (w["qb_scramble"] != 1) & w["rusher_player_id"].isin(ids)].copy()
    tg = w[(w["pass_attempt"] == 1) & w["receiver_player_id"].isin(ids)].copy()
    car["one"], tg["one"] = 1, 1
    car["gl"] = (car["yardline_100"] <= 5).astype(int)
    f = pd.DataFrame({"carries": car.groupby("rusher_player_id").size(), "targets": tg.groupby("receiver_player_id").size()}).fillna(0)
    c = car.groupby("rusher_player_id")
    f["explosive_rate"] = c["yards_gained"].apply(lambda s: (s >= 10).mean())
    f["ypc"] = c["yards_gained"].mean()
    f["inside_rate"] = car.dropna(subset=["run_location"]).groupby("rusher_player_id")["run_location"].apply(lambda s: (s == "middle").mean())
    f["rec_adot"] = tg.dropna(subset=["air_yards"]).groupby("receiver_player_id")["air_yards"].mean()
    f["carry_share"] = _ratio_share(car.rename(columns={"rusher_player_id": "pid"}), den, "pid", "one", "team_car").reindex(f.index)
    f["gl_share"] = _ratio_share(car.rename(columns={"rusher_player_id": "pid"}), den, "pid", "gl", "team_gl").reindex(f.index)
    f["tgt_share"] = _ratio_share(tg.rename(columns={"receiver_player_id": "pid"}), den, "pid", "one", "team_att").reindex(f.index)
    f["volume"] = f["carries"] + f["targets"]
    return f


def rec_profiles(w: pd.DataFrame, ids: set[str]) -> pd.DataFrame:
    den = _team_denoms(w)
    tg = w[(w["pass_attempt"] == 1) & w["receiver_player_id"].isin(ids)].copy()
    tg["one"] = 1
    tg["ay"] = tg["air_yards"].fillna(0.0)
    g = tg.dropna(subset=["air_yards"]).groupby("receiver_player_id")
    f = pd.DataFrame({"targets": tg.groupby("receiver_player_id").size(), "adot": g["air_yards"].mean(),
                      "deep_rate": g["air_yards"].apply(lambda s: (s >= 20).mean()),
                      "short_rate": g["air_yards"].apply(lambda s: (s <= 5).mean())})
    rc = tg[(tg["complete_pass"] == 1) & tg["xyac_mean_yardage"].notna() & tg["yards_after_catch"].notna()]
    f["yac_oe"] = (rc["yards_after_catch"] - rc["xyac_mean_yardage"]).groupby(rc["receiver_player_id"]).mean()
    loc = tg.dropna(subset=["pass_location"]).groupby("receiver_player_id")["pass_location"]
    f["middle_rate"] = loc.apply(lambda s: (s == "middle").mean())
    pt = tg.rename(columns={"receiver_player_id": "pid"})
    f["tgt_share"] = _ratio_share(pt, den, "pid", "one", "team_att").reindex(f.index)
    f["ay_share"] = _ratio_share(pt, den, "pid", "ay", "team_ay").reindex(f.index)
    f["volume"] = f["targets"]
    return f


def profiles_as_of(pbp: pd.DataFrame, as_of: dt.date, pos_map: Mapping[str, str]) -> dict[str, pd.DataFrame]:
    """One profile table per position (index = gsis id) from plays strictly before ``as_of``; volume floor applied."""
    w = window(pbp, as_of)
    out = {}
    for pos in POSITIONS:
        ids = {k for k, v in pos_map.items() if v == pos}
        f = {"QB": qb_profiles, "RB": rb_profiles, "WR": rec_profiles, "TE": rec_profiles}[pos](w, ids)
        f = f[f["volume"] >= MIN_VOL[pos]].copy()
        f["data_through"] = pd.to_datetime(w["game_date"]).dt.date.max() if len(w) else None
        out[pos] = f
    return out


def fit(train: Mapping[str, list[tuple[dt.date, pd.DataFrame]]]) -> dict:
    """train[pos] = list of (as_of_date, profile table). Stores mu / sd per position. Refuses any date after FIT_CUTOFF."""
    params: dict = {"version": VERSION, "fit_cutoff": FIT_CUTOFF.isoformat(), "pos": {}}
    dates = []
    for pos, tabs in train.items():
        for d, _ in tabs:
            if d > FIT_CUTOFF:
                raise ValueError(f"fit row dated {d} is after the fit cutoff {FIT_CUTOFF}")
            dates.append(d)
        t = pd.concat([x for _, x in tabs])
        feats = FEATURES[pos]
        params["pos"][pos] = {"mu": t[feats].mean().to_dict(), "sd": t[feats].std(ddof=0).replace(0, 1.0).to_dict(), "n_train": int(len(t))}
    params["fit_as_of_max"] = max(dates).isoformat() if dates else None
    return params


def scores(pos: str, f: pd.DataFrame, params: Mapping) -> pd.DataFrame:
    p = params["pos"][pos]
    mu, sd = pd.Series(p["mu"]), pd.Series(p["sd"])
    feats = FEATURES[pos]
    z = ((f[feats] - mu) / sd).fillna(0.0)          # a missing signal contributes nothing (neither for nor against)
    s = pd.DataFrame(index=f.index)
    if pos == "QB":
        s["PIT-QB-DEEP"] = z.adot + z.deep_rate - 0.5 * z.short_rate
        s["PIT-QB-QUICK"] = z.short_rate - 0.7 * z.adot - 0.5 * z.sack_rate
        s["PIT-QB-MOBILE"] = z.scramble_rate + z.designed_run_rate
        s["PIT-QB-HOLD"] = z.sack_rate + 0.6 * z.pressure_proxy + 0.4 * z.sack_per_pressure
        s["PIT-QB-BAL"] = -z.abs().mean(axis=1) * 2.0
    elif pos == "RB":
        s["PIT-RB-WORK"] = z.carry_share + 0.8 * z.gl_share
        s["PIT-RB-RECV"] = 1.2 * z.tgt_share - 0.5 * z.carry_share - 0.3 * z.inside_rate
        s["PIT-RB-EXPL"] = z.explosive_rate + 0.7 * z.ypc
        s["PIT-RB-POWER"] = z.inside_rate + 0.8 * z.gl_share - 0.6 * z.explosive_rate
    else:
        k = pos
        s[f"PIT-{k}-{'VERT' if k == 'WR' else 'SEAM'}"] = z.adot + z.deep_rate - 0.5 * z.short_rate
        s[f"PIT-{k}-YAC"] = z.yac_oe + 0.6 * z.short_rate - 0.3 * z.adot
        s[f"PIT-{k}-VOL"] = z.tgt_share + 0.8 * z.ay_share
        s["PIT-WR-SLOT" if k == "WR" else "PIT-TE-INLINE"] = (z.middle_rate - 0.5 * z.adot if k == "WR"
                                                              else -z.tgt_share - 0.5 * z.adot - 0.3 * z.ay_share)
    return s


def assign(pos: str, f: pd.DataFrame, params: Mapping) -> pd.DataFrame:
    """One row per player: weights (dict, sums to 1 over <= MAX_ARCH archetypes), confidence, top."""
    s = scores(pos, f, params)
    e = np.exp(s.sub(s.max(axis=1), axis=0) / TEMP)
    w = e.div(e.sum(axis=1), axis=0)
    k, rows = w.shape[1], []
    for pid, r in w.iterrows():
        top = r.sort_values(ascending=False).head(MAX_ARCH)
        top = top[top >= MIN_W] if (top >= MIN_W).any() else top.head(1)
        top = top / top.sum()
        h = -(r * np.log(r.clip(lower=1e-12))).sum() / math.log(k)
        vol = float(f.loc[pid, "volume"])
        wd = {a: round(float(v), 4) for a, v in top.items()}
        last = list(wd)[-1]
        wd[last] = round(1.0 - sum(v for a, v in wd.items() if a != last), 4)
        rows.append({"pid": pid, "weights": wd, "confidence": round(float((1 - h) * vol / (vol + RELIAB_K[pos])), 4),
                     "top": top.index[0], "volume": vol})
    return pd.DataFrame(rows).set_index("pid")
