"""W177.6 runner. ``fit`` learns the borrowing on 2022-23..2024-25 and freezes it (FIT.json); ``question`` answers Earl's
sentence; ``judge`` scores 2025-26 once with the frozen fit; ``table`` writes the dated table the box loads.
Store: an NBA event store directory with pbp/player_box/schedule parquet (``--store``). Writes go through the fence."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE.parent))

sys.path.insert(0, str(HERE.parent / "nba_availability"))
import run_w93_1 as W  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_availability as A  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_point_in_time import tip_table  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name  # noqa: E402
from prediction_market_bot.nba_engine import shot_matchup as SM  # noqa: E402
from prediction_market_bot.nba_engine.player_means import c2_means  # noqa: E402
from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2  # noqa: E402
from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F  # noqa: E402
from prediction_market_bot.quant.variance import clustered_mean  # noqa: E402

FIT_SEASONS, JUDGE = (2023, 2024, 2025), 2026
LEAD_MIN = 240.0
TYPES = {"regular-season", "playoffs", "play-in", "nba-cup"}
KS = (25, 50, 100, 200, 400, 800, 1600, 3200, 6400)
Z = list(SM.ZONES)
LINES = {"points": (10, 15, 20, 25), "threes": (2, 3, 4), "rebounds": (4, 6, 8, 10)}


def load(store: Path):
    def read(src, cols):
        return pd.concat([pd.read_parquet(store / src / f"{src}_{s}.parquet", columns=cols).assign(season=s)
                          for s in FIT_SEASONS + (JUDGE,)], ignore_index=True)

    sch = read("schedule", ["game_id", "season_type", "game_date", "home_team_id", "home_team_abbreviation",
                            "away_team_id", "away_team_abbreviation"])
    sch = sch[sch.season_type.isin(TYPES)].drop_duplicates("game_id")
    sch["date"] = sch.game_date.astype(str).str[:10]
    box = read("player_box", ["game_id", "team_id", "person_id", "name_i", "first_name", "family_name", "position",
                              "minutes", "points", "rebounds_total", "assists", "three_pointers_made",
                              "three_pointers_attempted", "field_goals_attempted"])
    box = box.merge(sch[["game_id", "date"]], on="game_id")
    m = box.minutes.fillna("").astype(str).str.extract(r"^(\d+):(\d+)").astype(float)
    box["min"] = (m[0] + m[1] / 60).fillna(0.0)
    box = box[box["min"] > 0].copy()
    box["name"] = (box.first_name + " " + box.family_name).str.strip()
    pbp = read("pbp", ["game_id", "order_index", "period", "seconds_remaining", "team_id", "person_id", "is_field_goal",
                       "shot_value", "shot_distance", "x_legacy", "shot_result", "score_home", "score_away"])
    pbp = pbp[pbp.game_id.isin(set(sch.game_id))].sort_values(["game_id", "order_index"], kind="stable")
    for c in ("score_home", "score_away"):
        pbp[c] = pd.to_numeric(pbp[c], errors="coerce")
        pbp[c] = pbp.groupby("game_id")[c].ffill().fillna(0)
        pbp[c + "_pre"] = pbp.groupby("game_id")[c].shift(1).fillna(0)
    s = pbp[(pbp.is_field_goal == 1) & pbp.shot_value.isin([2, 3])].copy()
    d, v, x = s.shot_distance.to_numpy(float), s.shot_value.to_numpy(int), np.abs(s.x_legacy.to_numpy(float))
    s["zone"] = np.select([(v == 3) & (x >= 220), v == 3, d <= 4, d <= 8], ["corner3", "above_break3", "rim", "paint"], "midrange")
    s["make"] = (s.shot_result.astype(str).str.lower() == "made").astype(float)
    s["margin"] = (s.score_home_pre - s.score_away_pre).abs()
    s = s.merge(sch[["game_id", "date", "home_team_id", "away_team_id"]], on="game_id")
    s["road"] = s.team_id == s.away_team_id
    s["opp_id"] = np.where(s.team_id == s.home_team_id, s.away_team_id, s.home_team_id)
    codes = dict(zip(sch.home_team_id, sch.home_team_abbreviation))
    # role: the listed position a player started at most often, over seasons before the one it is used in (PIT below)
    return s.reset_index(drop=True), box.reset_index(drop=True), sch, codes


_ROLES: dict = {}


def roles(box: pd.DataFrame, before: str) -> dict:
    """Most frequent listed position (ties: alphabetical, as ``Series.mode`` orders them). Cached per cutoff."""
    key = (id(box), before)
    if key not in _ROLES:
        d = box[(box.date < before) & box.position.isin(SM.ROLES)]
        c = d.groupby(["person_id", "position"]).size().reset_index(name="c")
        c = c.sort_values(["person_id", "c", "position"], ascending=[True, False, True]).drop_duplicates("person_id")
        _ROLES[key] = dict(zip(c.person_id, c.position))
    return _ROLES[key]


def rows_of(f: pd.DataFrame) -> dict:
    """Index -> float row, so per-player reads are dictionary reads."""
    return dict(zip(f.index.tolist(), f.to_numpy(float)))


def counts(shots: pd.DataFrame, keys) -> tuple:
    g = shots.groupby(list(keys) + ["zone"]).make.agg(["size", "sum"])
    n = g["size"].unstack(fill_value=0).reindex(columns=Z, fill_value=0)
    m = g["sum"].unstack(fill_value=0).reindex(columns=Z, fill_value=0)
    return n, m


class Prior:
    """Player estimates from the shots given: league -> type x role -> player, per zone (make) and per 2s / 3s (mix)."""

    def __init__(self, shots: pd.DataFrame, role_of: dict, k: dict):
        self.k, self.role_of = k, role_of
        self.n, self.m = counts(shots, ["person_id"])
        self.type_of = {p: SM.diet_type(r) for p, r in self.n.to_dict("index").items()}
        self.league_make = (self.m.sum() / self.n.sum()).to_numpy()
        key = pd.Series({p: self.type_of[p] + "|" + role_of.get(p, "F") for p in self.n.index})
        self.tn, self.tm = self.n.groupby(key).sum(), self.m.groupby(key).sum()
        self.rn = self.n.groupby(pd.Series({p: role_of.get(p, "F") for p in self.n.index})).sum()
        tot = self.n.sum().to_numpy(float)
        self.league_mix = self._mix(tot)
        self.tot = tot
        self.nd, self.md, self.tnd, self.tmd, self.rnd = (rows_of(f) for f in (self.n, self.m, self.tn, self.tm, self.rn))

    @staticmethod
    def _mix(c):
        c = np.asarray(c, float)
        return np.concatenate([c[:3] / max(c[:3].sum(), 1e-9), c[3:] / max(c[3:].sum(), 1e-9)])

    def get(self, pid, role=None) -> dict:
        role = role or self.role_of.get(pid, "F")
        t = self.type_of.get(pid, "unknown")
        key = t + "|" + role
        rn = self.rnd.get(role, self.tot)
        role_mix = self._mix(rn)
        if t != "unknown" and key in self.tnd:
            tn, tm = self.tnd[key], self.tmd[key]
            make_t = SM.shrink(tm, tn, self.league_make, self.k["type_make"])
            mix_t = self._shrink_mix(tn, role_mix, self.k["type_mix"])
        else:
            make_t, mix_t = self.league_make, role_mix
        if pid in self.nd:
            n, m = self.nd[pid], self.md[pid]
        else:
            n, m = np.zeros(5), np.zeros(5)
        return {"role": role, "type": t, "make": SM.shrink(m, n, make_t, self.k["make"]),
                "mix": self._shrink_mix(n, mix_t, self.k["mix"]), "n": n, "make_type": make_t, "mix_type": mix_t}

    @staticmethod
    def _shrink_mix(n, parent, k):
        out = np.empty(5)
        for sl in (slice(0, 3), slice(3, 5)):
            out[sl] = SM.shrink(n[sl], n[sl].sum(), parent[sl], k)
        return out / np.concatenate([[out[:3].sum()] * 3, [out[3:].sum()] * 2])


class Defence:
    """Make rate allowed and share of shots allowed by zone and shooter role, shrunk to the league."""

    def __init__(self, shots: pd.DataFrame, role_of: dict, k: dict):
        role = shots.person_id.map(role_of).fillna("F")
        s = shots.assign(role=role)
        self.n, self.m = counts(s, ["opp_id", "role"])
        ln, lm = counts(s, ["role"])
        self.lmake, self.lmix = {}, {}
        for r in ln.index:
            self.lmake[r] = (lm.loc[r] / ln.loc[r].clip(lower=1)).to_numpy()
            self.lmix[r] = Prior._mix(ln.loc[r].to_numpy(float))
        self.k = k
        self.nd, self.md = rows_of(self.n), rows_of(self.m)

    def entry(self, team_id) -> dict:
        out = {"make": {z: {} for z in Z}, "freq": {z: {} for z in Z}}
        for r in SM.ROLES:
            n = self.nd.get((team_id, r), np.zeros(5))
            m = self.md.get((team_id, r), np.zeros(5))
            lm, lx = self.lmake.get(r, np.zeros(5)), self.lmix.get(r, np.full(5, 0.4))
            diff = SM.shrink(m, n, lm, self.k["def_make"]) - lm
            freq = Prior._shrink_mix(n, lx, self.k["def_mix"]) / np.clip(lx, 1e-9, None)
            for i, z in enumerate(Z):
                out["make"][z][r], out["freq"][z][r] = float(diff[i]), float(freq[i])
        return out


def cuts(season_dates) -> list:
    """Monthly cutoffs inside the fit seasons: estimate from before, predict the next 30 days."""
    out = []
    for y in (2024, 2025):
        for m in ("11", "12", "01", "02", "03"):
            out.append(f"{y - 1 if m in ('11', '12') else y}-{m}-01")
    return out


def plus_days(d: str, n: int) -> str:
    return str((pd.Timestamp(d) + pd.Timedelta(days=n)).date())


def ll_bin(m, n, p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return float((m * np.log(p) + (n - m) * np.log(1 - p)).sum())


def fit_k(shots, box) -> dict:
    """Prior strengths by held-out likelihood, coordinate by coordinate (type first, then player, then defence)."""
    fit = shots[shots.season.isin(FIT_SEASONS)]
    folds = []
    for c in cuts(None):
        past = fit[(fit.date < c) & (fit.date >= plus_days(c, -730))]
        nxt = fit[(fit.date >= c) & (fit.date < plus_days(c, 30))]
        folds.append((past, nxt, roles(box, c)))
    k = {"make": 200, "mix": 50, "type_make": 200, "type_mix": 200, "def_make": 800, "def_mix": 800}

    def score(name, val):
        kk, total = dict(k, **{name: val}), 0.0
        for past, nxt, ro in folds:
            n, m = counts(nxt, ["person_id"])
            if name.startswith("def"):
                de = Defence(past, ro, kk)
                nn, nm = counts(nxt.assign(role=nxt.person_id.map(ro).fillna("F")), ["opp_id", "role"])
                ent = {t: de.entry(t) for t in {i[0] for i in nn.index}}
                for (t, r), row in nn.iterrows():
                    cnt = row.to_numpy(float)
                    if name == "def_make":
                        p = de.lmake[r] + np.array([ent[t]["make"][z][r] for z in Z])
                        total += ll_bin(nm.loc[(t, r)].to_numpy(float), cnt, p)
                    else:
                        p = de.lmix[r] * np.array([ent[t]["freq"][z][r] for z in Z])
                        p = Prior._mix(p)
                        total += float((cnt * np.log(np.clip(p, 1e-6, 1))).sum())
                continue
            pr = Prior(past, ro, kk)
            made = rows_of(m)
            for pid, cnt in rows_of(n).items():
                if pid not in pr.nd:
                    continue
                e = pr.get(pid)
                if name.endswith("make"):
                    total += ll_bin(made[pid], cnt, e["make"])
                else:
                    total += float((cnt * np.log(np.clip(e["mix"], 1e-6, 1))).sum())
        return total

    chosen = {}
    for name in ("type_make", "type_mix", "make", "mix", "def_make", "def_mix"):
        scores = {v: score(name, v) for v in KS}
        k[name] = max(scores, key=scores.get)
        chosen[name] = {"k": k[name], "loglik_by_k": {str(v): round(s, 1) for v, s in scores.items()}}
        print(name, k[name], flush=True)
    return {"k": k, "detail": chosen}


# ------------------------------------------------------------------ situations and the question

def add_situations(shots, box, sch) -> pd.DataFrame:
    """primary_out: the team's top-minutes guard over its earlier games this season (5+ of them) did not play tonight.
    zoneish: PROXY for 'plays zone' (no scheme label in the store): the opponent allowed a rim share in the lowest third of
    the league over its games before this date this season (15+ games)."""
    ro = roles(box, "9999")
    hist = collections.defaultdict(lambda: collections.defaultdict(list))
    out_flag, primary = {}, {}
    for (season, date, gid, team), g in box.groupby(["season", "date", "game_id", "team_id"], sort=True):
        played = set(g.person_id)
        cands = [(np.mean(v), p) for p, v in hist[(season, team)].items() if len(v) >= 5 and ro.get(p) == "G"]
        if cands:
            p = max(cands)[1]
            out_flag[(gid, team)], primary[(gid, team)] = p not in played, p
        for p, mn in zip(g.person_id, g["min"]):
            hist[(season, team)][p].append(mn)
    rim = shots.assign(rim=(shots.zone == "rim").astype(float)).groupby(["season", "date", "opp_id"]).rim.agg(["sum", "size"])
    zoneish = set()
    for season, g in rim.groupby(level=0):
        cum = collections.defaultdict(lambda: [0.0, 0.0, 0])
        for date, day in g.groupby(level=1):
            rates = {t: c[0] / c[1] for t, c in cum.items() if c[2] >= 15}
            if len(rates) >= 20:
                cut = np.quantile(list(rates.values()), 1 / 3)
                zoneish |= {(season, date, t) for t, r in rates.items() if r <= cut}
            for (_, _, t), row in day.iterrows():
                cum[t][0] += row["sum"]; cum[t][1] += row["size"]; cum[t][2] += 1
    shots = shots.copy()
    shots["primary_out"] = [out_flag.get((g, t), False) and primary.get((g, t)) != p
                            for g, t, p in zip(shots.game_id, shots.team_id, shots.person_id)]
    shots["zoneish"] = [(s, d, o) in zoneish for s, d, o in zip(shots.season, shots.date, shots.opp_id)]
    shots["late"] = (shots.period >= 4) & shots.seconds_remaining.between(120, 240)
    shots["close"] = shots.margin <= 5
    return shots


CONDS = [("on the road", "road"), ("2-4 minutes left, Q4 or OT", "late"), ("margin 5 or less", "close"),
         ("primary guard out", "primary_out"), ("vs a zone-like defence (proxy)", "zoneish")]


def condition_effects(mid: pd.DataFrame) -> list:
    """League-wide change in mid-range make rate as each condition is added to the ones before it."""
    out, mask = [], np.ones(len(mid), bool)
    base = mid.make.mean()
    for _, col in CONDS:
        mask = mask & mid[col].to_numpy(bool)
        r = float(mid.make[mask].mean())
        out.append(r - base)
        base = r
    return out


def fit_k_situation(shots, k) -> dict:
    """One prior strength for 'this player in this situation', on the fit seasons: earlier shots predict the next 30 days."""
    fit = shots[shots.season.isin(FIT_SEASONS) & (shots.zone == "midrange")]
    scores = {v: 0.0 for v in KS}
    for c in cuts(None):
        past, nxt = fit[fit.date < c], fit[(fit.date >= c) & (fit.date < plus_days(c, 30))]
        lg = past.make.mean()
        pl = past.groupby("person_id").make.agg(["sum", "size"])
        pe = (pl["sum"] + k["make"] * lg) / (pl["size"] + k["make"])
        for col in ("road", "late", "close", "primary_out", "zoneish"):
            eff = past.make[past[col]].mean() - lg
            own = past[past[col]].groupby("person_id").make.agg(["sum", "size"]).reindex(pl.index, fill_value=0)
            f = nxt[nxt[col]].groupby("person_id").make.agg(["sum", "size"])
            idx = f.index.intersection(pl.index)
            for v in KS:
                p = (own.loc[idx, "sum"] + v * (pe.loc[idx] + eff).clip(1e-3, 1 - 1e-3)) / (own.loc[idx, "size"] + v)
                scores[v] += ll_bin(f.loc[idx, "sum"].to_numpy(), f.loc[idx, "size"].to_numpy(), p.to_numpy())
    best = max(scores, key=scores.get)
    return {"k": best, "loglik_by_k": {str(v): round(s, 1) for v, s in scores.items()}}


def question(shots, box, k, k_sit, names) -> dict:
    mid = shots[shots.zone == "midrange"]
    ro = roles(box, "9999")
    diet = counts(shots[shots.season.isin((JUDGE - 1, JUDGE))], ["person_id"])[0]
    types = {p: SM.diet_type(r) for p, r in diet.to_dict("index").items()}
    active = mid[mid.season == JUDGE].groupby("person_id").size()
    who = [p for p in active.index if active[p] >= 100 and types.get(p) == "midrange"]
    lg_m, lg_n = float(mid.make.sum()), len(mid)
    effects = condition_effects(mid)
    exact = np.ones(len(mid), bool)
    for _, col in CONDS:
        exact &= mid[col].to_numpy(bool)
    by_type = {}
    rows = []
    for p in who:
        key = ro.get(p, "F")
        if key not in by_type:
            peers = mid[mid.person_id.isin([q for q in types if types[q] == "midrange" and ro.get(q, "F") == key])]
            by_type[key] = (float(peers.make.sum()), len(peers))
        mine = mid[mid.person_id == p]
        levels = [("league mid-range", lg_m, lg_n, 0.0), ("mid-range shooters, same position", *by_type[key], 0.0),
                  ("this player, all mid-range", float(mine.make.sum()), len(mine), 0.0)]
        mask = np.ones(len(mine), bool)
        for (label, col), eff in zip(CONDS, effects):
            mask = mask & mine[col].to_numpy(bool)
            levels.append(("+ " + label, float(mine.make[mask].sum()), int(mask.sum()), eff))
        # type and player levels carry their own prior strengths; the situation levels share the fitted one
        r = SM.ladder(levels[:3], k["make"], k_top=k["type_make"])
        cur = (r["value"], dict(r["parts"]), r["lo"], r["hi"])
        n_eff = len(mine) + k["make"]
        for label, made, n, eff in levels[3:]:
            parent = min(max(cur[0] + eff, 1e-3), 1 - 1e-3)
            own = n / (n + k_sit)
            val = float(SM.shrink(made, n, parent, k_sit))
            parts = {a: b * (1 - own) for a, b in cur[1].items()}
            parts[label] = own
            n_eff = n + k_sit
            cur = (val, parts, None, None)
        draws = np.random.default_rng(0).beta(cur[0] * n_eff, (1 - cur[0]) * n_eff, 20000)
        lo, hi = np.quantile(draws, [0.1, 0.9])
        own_n = int(levels[-1][2])
        wide = {"this player, all mid-range": cur[1].get("this player, all mid-range", 0.0),
                "same type and position": cur[1].get("mid-range shooters, same position", 0.0),
                "league": cur[1].get("league mid-range", 0.0),
                "situation (this player)": sum(v for a, v in cur[1].items() if a.startswith("+ "))}
        rows.append({"player": names.get(p, str(p)), "position": key, "value": cur[0], "lo": float(lo), "hi": float(hi),
                     "exact_attempts": own_n, "exact_made": int(levels[-1][1]), "all_midrange_attempts": len(mine),
                     "from": {a: round(float(v), 3) for a, v in wide.items()}})
    rows.sort(key=lambda r: -r["value"])
    return {"question": "mid-range make rate: road, 2-4 minutes left, margin <=5, primary guard out, zone-like defence",
            "players": len(rows), "league_midrange": lg_m / lg_n,
            "league_effect_as_conditions_add": {c[0]: round(e, 4) for c, e in zip(CONDS, effects)},
            "exact_league_attempts": int(exact.sum()), "ranking": rows}


# ------------------------------------------------------------------ player-games, today's means and the adjustment

def pretip_outs(store: Path) -> dict:
    """{game_id: names listed Out on the last injury report at least ``R.LEAD_MIN`` before tip} (EXP-047-C2's rule).
    A game with no usable report is absent, which means nobody Out, as on the box."""
    rd = lambda k_: pd.concat([pd.read_parquet(f) for f in sorted((store / k_).glob("*.parquet"))], ignore_index=True)
    sched = rd("schedule")
    sched["game_id"] = sched.game_id.astype(str)
    tips = tip_table(sched, rd("espn_schedule"))
    if "game_id" in tips.columns:
        tips = tips.drop_duplicates("game_id").set_index("game_id")
    inj, out = W.load_inj(), {}
    for gid, tip in tips.tip_earliest.items():
        day = tip.tz_convert(A.ET).date()
        ts, rep = A.last_report_before_tip(inj.get(day, {}), day, tip.to_pydatetime(), LEAD_MIN)
        if ts is not None:
            out[str(gid)] = frozenset(n for n, st in rep.items() if st == "Out")
    return out


def listed_out(name: str, outs, rotation_names) -> bool:
    """Exact normalised name, or the start of it when only one rotation name starts that way: the study's report
    parser drops some surnames."""
    n = norm_name(name)
    if n in outs:
        return True
    toks = n.split()
    for size in range(1, len(toks)):
        head = toks[:size]
        if " ".join(head) in outs and sum(norm_name(x).split()[:size] == head for x in rotation_names) == 1:
            return True
    return False


def player_games(box, shots, sch, codes, k, season: int, outs: dict) -> list:
    """One record per team-game: today's means (C2 rule over prior games this season), attempts, both deltas."""
    ro_prev = roles(box, f"{season - 1}-09-01")
    prev = shots[shots.season == season - 1]
    pr_box = Prior(prev, ro_prev, k)
    de_box = Defence(prev, ro_prev, k)
    ent_box = {t: de_box.entry(t) for t in codes}
    reb_prev = rebound_factor(box, sch, season - 1, k_games=20)
    cur = box[box.season == season].sort_values(["date", "game_id"])
    hist = collections.defaultdict(lambda: collections.defaultdict(list))
    home = dict(zip(sch.game_id, sch.home_team_id))
    away = dict(zip(sch.game_id, sch.away_team_id))
    recs = []
    last_name = box.drop_duplicates("person_id", keep="last").set_index("person_id").name.to_dict()
    print("player games", season, flush=True)
    scored, allowed = collections.defaultdict(list), collections.defaultdict(list)
    for date, day in cur.groupby("date", sort=True):
        past = shots[(shots.season.isin((season - 1, season))) & (shots.date < date)]
        ro = roles(box, date)
        pr_full = Prior(past, ro, k)
        de_full = Defence(past, ro, k)
        ent_full = {}
        for (gid, team), g in day.groupby(["game_id", "team_id"], sort=True):
            h = hist[team]
            ros = [(np.mean([r["min"] for r in v]), p) for p, v in h.items()
                   if len(v) >= 4 and np.mean([r["min"] for r in v]) >= 10]
            ros = [p for _, p in sorted(ros, key=lambda x: (-x[0], x[1]))[:10]]
            actual = {r.person_id: r for r in g.itertuples()}
            if ros:
                opp = away[gid] if home[gid] == team else home[gid]
                mean = lambda p, c: float(np.mean([r[c] for r in h[p]]))
                base = {s: [mean(p, s) for p in ros] for s in ("points", "rebounds", "assists", "threes")}
                ros_names = [last_name[p] for p in ros]
                game_outs = outs.get(str(gid), frozenset())
                pp = [0.0 if listed_out(n, game_outs, ros_names) else 1.0 for n in ros_names]
                mu = base if all(pp) else c2_means(base, pp, [mean(p, "tpa") for p in ros], C2.LAMBDA)
                att = [(mean(p, "tpa2"), mean(p, "tpa")) for p in ros]
                mu = {**mu, "points": priced_points(mu["points"], scored[team], allowed[opp], home[gid] == team)}
                if opp not in ent_full:
                    ent_full[opp] = de_full.entry(opp)
                deltas = {}
                for ver, pr, de in (("box", pr_box, ent_box.get(opp)), ("full", pr_full, ent_full[opp])):
                    d_pts, d_thr = np.zeros(len(ros)), np.zeros(len(ros))
                    for i, p in enumerate(ros):
                        # the box table has no entry for a player with no shots last season, so neither does the box score
                        if not pp[i] or mu["points"][i] <= 0 or de is None or (ver == "box" and p not in pr.nd):
                            continue
                        role = ro_prev.get(p) if ver == "box" else ro.get(p)
                        e = pr.get(p, role or "F")
                        entry = {"role": e["role"], "mix2": dict(zip(SM.ZONES2, e["mix"][:3])),
                                 "mix3": dict(zip(SM.ZONES3, e["mix"][3:])), "make": dict(zip(Z, e["make"]))}
                        dd = SM.delta(entry, de, *att[i])
                        scale = mu["points"][i] / base["points"][i] if base["points"][i] > 0 else 1.0
                        d_pts[i], d_thr[i] = dd["points"] * scale, dd["threes"] * scale
                    deltas[ver] = (d_pts, d_thr)
                primary = None
                g_hist = [(mean(p, "min"), p) for p, v in h.items() if len(v) >= 5 and ro.get(p) == "G"]
                if g_hist:
                    primary = max(g_hist)[1]
                recs.append(dict(gid=gid, date=date, team=team, opp=opp, ros=ros, mu=mu, pp=pp, deltas=deltas,
                                 reb_prev=reb_prev.get(opp, 1.0),
                                 reb_full=rebound_factor(box, sch, season, k_games=20, before=date, team=opp),
                                 actual={p: (actual[p].points, actual[p].rebounds_total, actual[p].three_pointers_made,
                                             actual[p].min) for p in ros if p in actual},
                                 guard_out=primary is not None and primary not in actual, primary=primary))
        for (gid, team), v in day.groupby(["game_id", "team_id"]).points.sum().items():
            scored[team].append(float(v))
            allowed[away[gid] if home[gid] == team else home[gid]].append(float(v))
        for r in day.itertuples():
            hist[r.team_id][r.person_id].append(
                {"min": r.min, "points": float(r.points), "rebounds": float(r.rebounds_total), "assists": float(r.assists),
                 "threes": float(r.three_pointers_made), "tpa": float(r.three_pointers_attempted),
                 "tpa2": float(r.field_goals_attempted - r.three_pointers_attempted)})
    return recs


def priced_points(weights, scored, allowed, at_home) -> list:
    """What the props stream prices: the engine's expected team points (its own shrunk ratings) split by the weights."""
    sh = lambda v: (sum(v) + F.PRIOR_GAMES * F.LEAGUE) / (len(v) + F.PRIOR_GAMES)
    team = (sh(scored) + sh(allowed)) / 2 + (0.5 if at_home else -0.5) * F.PARAMS.hca
    total = float(sum(weights))
    return [float(team * w / total) if total > 0 else 0.0 for w in weights]


_REB: dict = {}


def rebound_factor(box, sch, season, k_games=20, before=None, team=None):
    """Rebounds per game grabbed by a team's opponents, relative to the league, shrunk with ``k_games`` games. With
    ``before``: the previous season plus this season's earlier days (full version)."""
    if season not in _REB:
        tg = box[box.season == season].groupby(["game_id", "date", "team_id"]).rebounds_total.sum().reset_index()
        pair = tg.merge(tg, on=["game_id", "date"], suffixes=("", "_opp"))
        _REB[season] = pair[pair.team_id != pair.team_id_opp]
    d = _REB[season]
    if before is not None:
        rebound_factor(box, sch, season - 1)
        d = pd.concat([_REB[season - 1], d[d.date < before]])
    lg = d.rebounds_total_opp.mean()
    if team is not None:
        x = d.rebounds_total_opp[d.team_id == team]
        return float((x.sum() + k_games * lg) / (len(x) + k_games) / lg)
    g = d.groupby("team_id").rebounds_total_opp.agg(["sum", "size"])
    return ((g["sum"] + k_games * lg) / (g["size"] + k_games) / lg).to_dict()


def arrays(recs, ver, w=None):
    """Judged rows (15+ minutes): actual, base mean, raw step (mean change at w = 1) per stat."""
    rows = []
    for r in recs:
        d_pts, d_thr = r["deltas"][ver]
        pts = np.asarray(r["mu"]["points"], float)
        wp = 1.0 if w is None else w["points"]
        new = np.maximum(pts + wp * d_pts, 0)
        unscaled = new.copy()
        if new.sum() > 0:
            new = new * pts.sum() / new.sum()
        reb = r["reb_prev" if ver == "box" else "reb_full"] - 1
        for i, p in enumerate(r["ros"]):
            a = r["actual"].get(p)
            if a is None or a[3] < 15:
                continue
            rows.append(dict(game=r["gid"], guard_out=r["guard_out"] and p != r["primary"],
                             y_points=a[0], y_rebounds=a[1], y_threes=a[2],
                             b_points=r["mu"]["points"][i], b_rebounds=r["mu"]["rebounds"][i], b_threes=r["mu"]["threes"][i],
                             s_points=new[i] - pts[i], s_unrescaled=unscaled[i] - pts[i], s_threes=d_thr[i],
                             s_rebounds=r["mu"]["rebounds"][i] * reb))
    return pd.DataFrame(rows)


def fit_w(shots, box, sch, codes, k, outs) -> dict:
    frames = [arrays(player_games(box, shots, sch, codes, k, s, outs), "box") for s in (2024, 2025)]
    d = pd.concat(frames, ignore_index=True)
    w = {}
    for s in ("points", "threes", "rebounds"):
        x, r = d[f"s_{s}"].to_numpy(), (d[f"y_{s}"] - d[f"b_{s}"]).to_numpy()
        w[s] = float(max((x * r).sum() / max((x * x).sum(), 1e-9), 0.0))
    disp = {}
    for s in ("points", "threes", "rebounds"):
        m, y = d[f"b_{s}"].to_numpy(), d[f"y_{s}"].to_numpy()
        keep = m > 0.2
        excess = ((y[keep] - m[keep]) ** 2 - m[keep]).sum()
        disp[s] = float((m[keep] ** 2).sum() / max(excess, 1e-9))
    return {"w": w, "nb_r": disp, "rows": int(len(d))}


def nb_tail(mean, r, line):
    m = np.maximum(mean, 0.05)
    p = r / (r + m)
    term = p ** r
    cdf = term.copy()
    for k in range(1, line):
        term = term * (k - 1 + r) / k * (1 - p)
        cdf += term
    return np.clip(1 - cdf, 1e-6, 1 - 1e-6)


def score(d: pd.DataFrame, stat: str, new: np.ndarray, r: float) -> dict:
    y, base = d[f"y_{stat}"].to_numpy(float), d[f"b_{stat}"].to_numpy(float)
    games = d.game.tolist()
    diff = (new - y) ** 2 - (base - y) ** 2
    out = {"rows": int(len(d)), "games": int(d.game.nunique()), "mse_today": float(((base - y) ** 2).mean()),
           "mse_new": float(((new - y) ** 2).mean()), "diff": clustered_mean(diff.tolist(), games, 0.95),
           "mean_abs_move": float(np.abs(new - base).mean()), "lines": {}}
    ll_b, ll_n = 0.0, 0.0
    for line in LINES[stat]:
        hit = (y >= line).astype(float)
        pb, pn = nb_tail(base, r, line), nb_tail(new, r, line)
        lb = -(hit * np.log(pb) + (1 - hit) * np.log(1 - pb))
        ln = -(hit * np.log(pn) + (1 - hit) * np.log(1 - pn))
        ll_b, ll_n = ll_b + lb, ll_n + ln
        out["lines"][str(line)] = {"hit_rate": float(hit.mean()), "mean_p_today": float(pb.mean()),
                                   "mean_p_new": float(pn.mean()), "logloss_today": float(lb.mean()),
                                   "logloss_new": float(ln.mean()),
                                   "brier_today": float(((pb - hit) ** 2).mean()), "brier_new": float(((pn - hit) ** 2).mean())}
    out["logloss_diff"] = clustered_mean(((ll_n - ll_b) / len(LINES[stat])).tolist(), games, 0.95)
    return out


def judge(shots, box, sch, codes, fit, outs) -> dict:
    recs = player_games(box, shots, sch, codes, fit["k"], JUDGE, outs)
    out = {"season": "2025-26", "versions": {}}
    for ver in ("box", "full"):
        d = arrays(recs, ver, fit["w"])
        res = {}
        for stat in ("points", "threes", "rebounds"):
            step = d[f"s_{stat}"].to_numpy()
            new = d[f"b_{stat}"].to_numpy() + (step if stat == "points" else fit["w"][stat] * step)
            res[stat] = score(d, stat, np.maximum(new, 0), fit["nb_r"][stat])
            go = d.guard_out.to_numpy(bool)
            res[stat + "_primary_guard_out"] = score(d[go], stat, np.maximum(new[go], 0), fit["nb_r"][stat])
        res["points_unrescaled"] = score(d, "points", d.b_points.to_numpy() + d.s_unrescaled.to_numpy(), fit["nb_r"]["points"])
        # diagnostic only, never the primary: the points and threes moves at full strength (weight 1)
        d1 = arrays(recs, ver, {"points": 1.0})
        for stat in ("points", "threes"):
            res[stat + "_w1_diagnostic"] = score(d1, stat, np.maximum(d1[f"b_{stat}"] + d1[f"s_{stat}"], 0).to_numpy(),
                                                 fit["nb_r"][stat])
        out["versions"][ver] = res
    return out


def build_table(shots, box, sch, codes, fit, season: int) -> dict:
    """The box table for the season after ``season``: players and defences from ``season`` alone."""
    ro = roles(box, "9999")
    s = shots[shots.season == season]
    pr, de = Prior(s, ro, fit["k"]), Defence(s, ro, fit["k"])
    last = box[box.season == season].sort_values("date").groupby("person_id").name.last()
    players = {}
    for pid, nm in last.items():
        e = pr.get(pid)
        key = norm_name(nm)
        n = float(e["n"].sum())
        if key in players and players[key]["shots"] >= n:
            continue
        players[key] = {"role": e["role"], "shots": int(n),
                        "mix2": {z: round(float(v), 4) for z, v in zip(SM.ZONES2, e["mix"][:3])},
                        "mix3": {z: round(float(v), 4) for z, v in zip(SM.ZONES3, e["mix"][3:])},
                        "make": {z: round(float(v), 4) for z, v in zip(Z, e["make"])}}
    teams = sorted(set(s.opp_id))
    defences = {}
    for t in teams:
        ent = de.entry(t)
        defences[codes[t]] = {a: {z: {r: round(v, 4) for r, v in ent[a][z].items()} for z in Z} for a in ("make", "freq")}
    _REB.clear()
    reb = rebound_factor(box, sch, season)
    return {"as_of": str(s.date.max()), "season_used": f"{season - 1}-{str(season)[2:]}",
            "weights": {a: round(b, 4) for a, b in fit["w"].items()}, "prior_strengths": fit["k"],
            "defences": defences, "rebound_factor": {codes[t]: round(float(reb[t]), 4) for t in teams}, "players": players}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["fit", "weights", "question", "judge", "table"])
    ap.add_argument("--store", required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--commit", default="", help="git rev-parse --short HEAD, stamped on the outputs")
    a = ap.parse_args(argv)
    shots, box, sch, codes = load(Path(a.store))
    shots = add_situations(shots, box, sch)
    stamp = {"command": "run.py " + a.step, "seed": 0,
             "commit": a.commit,
             "data_sha256": hashlib.sha256(pd.util.hash_pandas_object(shots[["game_id", "person_id", "zone", "make"]], index=False).values.tobytes()).hexdigest()[:16]}
    fit_path = HERE / "FIT.json"

    def write(name, obj):
        safe_out(HERE / name).write_text(json.dumps(obj, indent=1, default=float) + "\n")

    if a.step == "fit":
        fk = fit_k(shots, box)
        print("situation", flush=True)
        k_sit = fit_k_situation(shots, fk["k"])
        print("weights", flush=True)
        fw = fit_w(shots, box, sch, codes, fk["k"], pretip_outs(Path(a.store)))
        write("FIT.json", {**stamp, "k": fk["k"], "k_situation": k_sit["k"], "w": fw["w"], "nb_r": fw["nb_r"],
                           "w_fit_rows": fw["rows"], "k_detail": fk["detail"], "k_situation_detail": k_sit})
        print(fw["w"], k_sit["k"])
        return 0
    fit = json.loads(fit_path.read_text())
    if a.step == "weights":                      # weights and error spreads only, at the frozen borrowing strengths
        fw = fit_w(shots, box, sch, codes, fit["k"], pretip_outs(Path(a.store)))
        write("FIT.json", {**fit, "w": fw["w"], "nb_r": fw["nb_r"], "w_fit_rows": fw["rows"],
                           "weights_commit": stamp["commit"]})
        print(fw)
        return 0
    names = box.drop_duplicates("person_id", keep="last").set_index("person_id").name.to_dict()
    if a.step == "question":
        out = question(shots, box, fit["k"], fit["k_situation"], names)
        write("question.json", {**stamp, **out})
        for r in out["ranking"]:
            print(f"{r['player']:28s} {r['value']:.3f} [{r['lo']:.3f},{r['hi']:.3f}] exact {r['exact_made']}/{r['exact_attempts']} all {r['all_midrange_attempts']} {r['from']}")
        print(out["exact_league_attempts"], out["league_midrange"], out["league_effect_as_conditions_add"])
    elif a.step == "judge":
        out = judge(shots, box, sch, codes, fit, pretip_outs(Path(a.store)))
        write("judge.json", {**stamp, **out})
        for ver, res in out["versions"].items():
            for k_, v in res.items():
                print(ver, k_, v["rows"], round(v["mse_today"], 4), round(v["mse_new"], 4), round(v["diff"]["mean"], 5),
                      round(v["diff"]["lo"], 5), round(v["diff"]["hi"], 5), "move", round(v["mean_abs_move"], 3),
                      "ll", round(v["logloss_diff"]["mean"], 6))
    else:
        t = build_table(shots, box, sch, codes, fit, JUDGE)
        # written beside the study (isolation fence); the box copy is data/reference/nba_shot_matchup_2025_26.json, copied by hand
        p = safe_out(HERE / "nba_shot_matchup_2025_26.json")
        p.write_text(json.dumps(t, separators=(",", ":"), sort_keys=True) + "\n")
        print(p, p.stat().st_size, len(t["players"]), len(t["defences"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
