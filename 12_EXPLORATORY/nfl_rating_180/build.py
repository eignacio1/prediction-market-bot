"""W180.2 builder. Reads nflverse files (not in git), fits, judges, writes the ratings file.

Usage: python3 build.py <data_dir> prep|choose|judge|ratings
data_dir holds pbp_<y>.csv.gz, injuries_<y>.csv, snap_counts_<y>.csv, ts/<y>.csv (stats_team_week), games.csv, players.csv.
"""
from __future__ import annotations

import itertools
import multiprocessing
import json
import pickle
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "src"))
PREP = "nfl_rating_180/_cache/prep.pkl"  # regenerable, gitignored (*.pkl)
from prediction_market_bot.nfl_engine import game_rating as GR  # noqa: E402
from prediction_market_bot.nfl_engine import season_stakes_nfl as SS  # noqa: E402
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

YEARS = range(2016, 2027)
SEAL = "2026-11-01"   # no result on or after this date fits, chooses or judges anything
POS_UNIT = {"T": "OL", "G": "OL", "C": "OL", "OL": "OL", "OT": "OL", "OG": "OL", "WR": "SK", "TE": "SK", "RB": "SK", "FB": "SK",
            "DE": "DL", "DT": "DL", "NT": "DL", "DL": "DL", "CB": "CB", "LB": "BK", "ILB": "BK", "OLB": "BK", "MLB": "BK",
            "SS": "BK", "FS": "BK", "S": "BK", "DB": "BK"}
BASE_QB = {"prior_n": 200.0, "hl_q": 500.0}
PER_GAME = 36.0
CARRY_GRID = dict(w=[0.3, 0.5, 0.7], hl=[120.0, 240.0, 480.0], carry=[0.5, 0.75, 1.0], lam=[3.0, 6.0, 12.0], gw=[0.25, 1.0], tw=[0.5, 1.0])
QB_GRID = dict(prior_n=[100.0, 200.0, 400.0], hl_q=[300.0, 700.0])


def games_table(d: Path) -> pd.DataFrame:
    g = pd.read_csv(d / "games.csv")
    g = g[g.season.isin(YEARS)].copy()
    for c in ("home_team", "away_team"):
        g[c] = g[c].map(SS.code)
    g["day"] = pd.to_datetime(g.gameday)
    g["kick"] = pd.to_datetime(g.gameday + " " + g.gametime.fillna("13:00")).dt.tz_localize("America/New_York").dt.tz_convert("UTC")
    g["neutral"] = g.location == "Neutral"
    return g


def prep(d: Path) -> None:
    """Per team-game: weighted EPA sums under each garbage/turnover weight, and dropbacks by passer."""
    cols = ["game_id", "posteam", "epa", "qb_epa", "wp", "pass", "rush", "interception", "fumble_lost", "qb_dropback", "passer_player_id", "id"]
    tg, qb = [], []
    for y in YEARS:
        p = pd.read_csv(d / f"pbp_{y}.csv.gz", usecols=cols, low_memory=False)
        p = p[p.posteam.notna() & p.epa.notna() & ((p["pass"] == 1) | (p["rush"] == 1))].copy()
        p["posteam"] = p.posteam.map(SS.code)
        e = p.epa.clip(-4, 4)
        garbage = (p.wp < 0.05) | (p.wp > 0.95)
        turn = (p.interception == 1) | (p.fumble_lost == 1)
        for gw, tw in itertools.product(CARRY_GRID["gw"], CARRY_GRID["tw"]):
            p[f"e_{gw}_{tw}"] = e * np.where(garbage, gw, 1.0) * np.where(turn, tw, 1.0)
        tg.append(p.groupby(["game_id", "posteam"])[[c for c in p.columns if c.startswith("e_")]].sum().reset_index())
        q = p[(p.qb_dropback == 1) & p.qb_epa.notna()].copy()
        q["pid"] = q.passer_player_id.fillna(q.id)
        qb.append(q[q.pid.notna()].groupby(["game_id", "posteam", "pid"]).qb_epa.agg(["size", "sum"]).reset_index())
        print(y, len(p))
    pickle.dump((pd.concat(tg), pd.concat(qb)), open(safe_out(PREP), "wb"))


class Data:
    def __init__(self, d: Path):
        self.d = d
        self.games = games_table(d)
        tg, qb = pickle.load(open(safe_out(PREP), "rb"))
        meta = self.games.set_index("game_id")[["day", "season"]]
        done = self.games.dropna(subset=["home_score"])
        rows = []
        for r in done.itertuples():
            for team, opp, pts, side in ((r.home_team, r.away_team, r.home_score, 1), (r.away_team, r.home_team, r.away_score, -1)):
                rows.append((r.game_id, team, opp, pts, 0 if r.neutral else side, r.day, r.season))
        r = pd.DataFrame(rows, columns=["game_id", "team", "opp", "pts", "side", "day", "season"])
        self.rows = r.merge(tg.rename(columns={"posteam": "team"}), on=["game_id", "team"], how="inner").sort_values("day").reset_index(drop=True)
        self.teams = sorted(set(self.rows.team))
        ti = {t: i for i, t in enumerate(self.teams)}
        self.rows["ti"], self.rows["oi"] = self.rows.team.map(ti), self.rows.opp.map(ti)
        qb = qb.rename(columns={"posteam": "team"}).join(meta, on="game_id")
        self.qb = qb.dropna(subset=["day"]).sort_values("day").reset_index(drop=True)
        self.qb_i = {p: i for i, p in enumerate(sorted(set(self.qb.pid)))}
        self.qb["pi"] = self.qb.pid.map(self.qb_i)
        players = pd.read_csv(d / "players.csv", low_memory=False)
        self.names = dict(zip(players.gsis_id, players.display_name))
        self.first_round = set(players[players.draft_round == 1].gsis_id)
        self.pfr_gsis = dict(zip(players.pfr_id.dropna(), players.gsis_id[players.pfr_id.notna()]))
        # passer priors: EPA a dropback over each passer's first 150, 2016-2021 debuts only
        fit = self.qb[self.qb.season <= 2021]
        first = fit.assign(before=fit.groupby("pid")["size"].cumsum() - fit["size"])
        rook = set(players[players.rookie_season >= 2016].gsis_id)
        first = first[(first.before < 150) & first.pid.isin(rook)]
        grp = first.pid.isin(self.first_round)
        self.priors = {True: float(first[grp]["sum"].sum() / first[grp]["size"].sum()),
                       False: float(first[~grp]["sum"].sum() / first[~grp]["size"].sum())}
        self.reports, self.snaps = self._reports(), self._snaps()
        # starters: (team) -> [(day, season, gsis)] from completed games
        self.starts = {}
        for r in done.sort_values("day").itertuples():
            for team, q in ((r.home_team, r.home_qb_id), (r.away_team, r.away_qb_id)):
                if isinstance(q, str):
                    self.starts.setdefault(team, []).append((r.day, r.season, q))
        self._states: dict = {}

    def _reports(self) -> dict:
        out: dict = {}
        for y in YEARS:
            f = self.d / f"injuries_{y}.csv"
            i = pd.read_csv(f)
            i = i[i.report_status.isin(["Out", "Doubtful", "Questionable"])]
            stamp = pd.to_datetime(i["date_modified"] if "date_modified" in i else pd.Series(pd.NaT, index=i.index), utc=True, errors="coerce")
            for r, t in zip(i.itertuples(), stamp):
                out.setdefault((int(r.season), int(r.week), SS.code(r.team)), []).append((r.gsis_id, r.report_status, t))
        return out

    def _snaps(self) -> dict:
        """team -> list of (day, {gsis: (unit, share)}) in date order."""
        day = dict(zip(self.games.game_id, self.games.day))
        out: dict = {}
        for y in YEARS:
            s = pd.read_csv(self.d / f"snap_counts_{y}.csv")
            s["gsis"] = s.pfr_player_id.map(self.pfr_gsis)
            for (gid, team), x in s.groupby(["game_id", "team"]):
                if gid not in day:
                    continue
                rec = {}
                for r in x.itertuples():
                    unit = POS_UNIT.get(r.position)
                    if unit and isinstance(r.gsis, str):
                        share = r.offense_pct if unit in GR.UNITS_OWN else r.defense_pct
                        if share > 0:
                            rec[r.gsis] = (unit, float(share))
                out.setdefault(SS.code(team), []).append((day[gid], rec))
        for t in out:
            out[t].sort(key=lambda z: z[0])
        return out

    # ---------------- inputs for one game, known before kickoff
    def report(self, season, week, team, kick) -> dict:
        return {p: s for p, s, t in self.reports.get((season, week, team), []) if pd.isna(t) or t <= kick}

    def starter(self, team, day, season, week, kick):
        """(passer id, why). The last completed game's starter (EXP-037); if the final report rules him Out or Doubtful,
        the team's most recent other starter (this or last season) not ruled out; else unknown."""
        prior = [x for x in self.starts.get(team, []) if x[0] < day]
        if not prior:
            return None, "no prior start"
        rep = self.report(season, week, team, kick)
        out = {p for p, s in rep.items() if s in ("Out", "Doubtful")}
        last = prior[-1][2]
        if last not in out:
            return last, "last start"
        for _, s, q in reversed(prior):
            if s >= season - 1 and q not in out:
                return q, "last starter ruled out"
        return None, "last starter ruled out, no other"

    def units_out(self, team, day, season, week, kick, p_q) -> dict:
        hist = [rec for d, rec in self.snaps.get(team, []) if d < day and (day - d).days <= 400][-6:]
        rep = self.report(season, week, team, kick)
        miss: dict = {}
        for pid, status in rep.items():
            seen = [rec[pid] for rec in hist if pid in rec]
            if len(seen) < 3:
                continue
            share = float(np.mean([s for _, s in seen]))
            if share >= 0.40:
                unit = seen[-1][0]
                miss[unit] = miss.get(unit, 0.0) + share * (p_q if status == "Questionable" else 1.0)
        return miss

    def stakes_states(self, season, week, day) -> dict:
        if week < 17:
            return {}
        key = (season, week)
        if key not in self._states:
            g = self.games[(self.games.season == season) & (self.games.game_type == "REG")]
            if week > g.week.max():
                return {}
            recs = g[["week", "gameday", "home_team", "away_team", "home_score", "away_score"]].to_dict("records")
            date = str(g[g.week == week].gameday.min())
            self._states[key] = SS.states(*SS.split_games(recs, date, week), season, samples=2000)
        return self._states[key]

    def inputs(self, r, p_q: float) -> dict:
        hq, hwhy = self.starter(r.home_team, r.day, r.season, r.week, r.kick)
        aq, awhy = self.starter(r.away_team, r.day, r.season, r.week, r.kick)
        st = self.stakes_states(r.season, r.week, r.day)
        indoors = str(r.roof) in ("dome", "closed")
        return {"game_id": r.game_id, "home": r.home_team, "away": r.away_team, "neutral": bool(r.neutral), "week": int(r.week),
                "home_qb": hq, "away_qb": aq, "home_qb_why": hwhy, "away_qb_why": awhy,
                "home_qb_name": self.names.get(hq), "away_qb_name": self.names.get(aq),
                "home_out": self.units_out(r.home_team, r.day, r.season, r.week, r.kick, p_q),
                "away_out": self.units_out(r.away_team, r.day, r.season, r.week, r.kick, p_q),
                "home_rest": int(r.home_rest), "away_rest": int(r.away_rest),
                "wind": 0.0 if indoors or pd.isna(r.wind) else float(r.wind),
                "home_state": st.get(r.home_team), "away_state": st.get(r.away_team)}

    # ---------------- the state before a week
    def passer_values(self, day, prior_n, hl_q) -> tuple:
        q = self.qb[self.qb.day < day]
        age = (day - q.day).dt.days.to_numpy()
        w = 0.5 ** (age / hl_q)
        n = np.bincount(q.pi, weights=w * q["size"].to_numpy(), minlength=len(self.qb_i))
        s = np.bincount(q.pi, weights=w * q["sum"].to_numpy(), minlength=len(self.qb_i))
        recent = q[age <= 730]
        league = float(recent["sum"].sum() / recent["size"].sum())
        vals = {p: GR.qb_value(s[i], n[i], self.priors[p in self.first_round], prior_n, league, PER_GAME) for p, i in self.qb_i.items()}
        unknown = GR.qb_value(0.0, 0.0, self.priors[False], prior_n, league, PER_GAME)
        return vals, unknown

    def _arrays(self) -> dict:
        """Columns as numpy, once (the state is built thousands of times in the settings search)."""
        if not hasattr(self, "_a"):
            r, q = self.rows, self.qb
            key = {k: i for i, k in enumerate(zip(r.game_id, r.team))}
            a = {"day": r.day.to_numpy("datetime64[D]").astype(int), "season": r.season.to_numpy(), "pts": r.pts.to_numpy(float),
                 "side": r.side.to_numpy(), "ti": r.ti.to_numpy(), "oi": r.oi.to_numpy(),
                 "q_day": q.day.to_numpy("datetime64[D]").astype(int), "q_row": np.array([key.get(k, -1) for k in zip(q.game_id, q.team)]),
                 "q_n": q["size"].to_numpy(float), "q_pi": q.pi.to_numpy(), "e": {c: r[c].to_numpy() for c in r.columns if c.startswith("e_")}}
            home = np.flatnonzero(a["side"] == 1)
            g = self.games.dropna(subset=["away_score"])
            away = dict(zip(g.game_id, g.away_score))
            a["hm_margin"] = a["pts"][home] - r.game_id.iloc[home].map(away).to_numpy(float)
            a["hm_season"], a["hm_day"] = a["season"][home], a["day"][home]
            self._a = a
        return self._a

    def state(self, season, day, prm: dict, coef: dict, qbv: tuple | None = None) -> dict:
        a = self._arrays()
        d = int(np.datetime64(day, "D").astype(int))
        m = a["day"] < d
        vals, unknown = qbv or self.passer_values(day, prm["prior_n"], prm["hl_q"])
        # net of the passers actually used in each past game
        v = np.array([vals[p] for p in self.qb_i])          # qb_i is ordered by index
        k = (a["q_day"] < d) & (a["q_row"] >= 0)
        num = np.bincount(a["q_row"][k], weights=a["q_n"][k] * v[a["q_pi"][k]], minlength=len(m))
        den = np.bincount(a["q_row"][k], weights=a["q_n"][k], minlength=len(m))
        adj = np.divide(num, den, out=np.zeros(len(m)), where=den > 0)[m]
        # home edge: the three earlier seasons, moved by this season's games
        margin, hs = a["hm_margin"], a["hm_season"]
        prev = margin[(hs >= season - 3) & (hs < season)]
        cur = margin[(hs == season) & (a["hm_day"] < d)]
        h0 = float(prev.mean()) if len(prev) else 2.0
        hfa = float((200.0 * h0 + cur.sum()) / (200.0 + len(cur)))
        w = 0.5 ** ((d - a["day"][m]) / prm["hl"]) * prm["carry"] ** (season - a["season"][m])
        pts = a["pts"][m]
        lg = float(np.average(pts, weights=w))
        y = prm["w"] * pts + (1 - prm["w"]) * (lg + a["e"][f"e_{prm['gw']}_{prm['tw']}"][m]) - adj - hfa / 2.0 * a["side"][m]
        fit = GR.fit_teams({"team": a["ti"][m], "opp": a["oi"][m], "y": y, "w": w}, self.teams, prm["lam"])
        return {**fit, "hfa": hfa, "qb": vals, "qb_unknown": unknown, "coef": coef}


def walk(data: Data, seasons, prm: dict, coef: dict, p_q: float, cache: dict, qcache: dict) -> pd.DataFrame:
    g = data.games[data.games.season.isin(seasons) & data.games.home_score.notna() & (data.games.gameday < SEAL)]
    out = []
    for (season, week), wk in g.groupby(["season", "week"]):
        day = wk.day.min()
        qk = (day, prm["prior_n"], prm["hl_q"])
        if qk not in qcache:
            qcache[qk] = data.passer_values(day, prm["prior_n"], prm["hl_q"])
        st = data.state(season, day, prm, coef, qcache[qk])
        for r in wk.itertuples():
            if r.game_id not in cache:
                cache[r.game_id] = data.inputs(r, p_q)
            res = GR.rate(st, cache[r.game_id])
            out.append({"game_id": r.game_id, "season": season, "week": week, "margin": res["margin"], "total": res["total"],
                        "y_margin": r.home_score - r.away_score, "y_total": r.home_score + r.away_score,
                        "close_margin": r.spread_line, "close_total": r.total_line,
                        **{f"m_{k}": v["margin"] for k, v in res["terms"].items()}, **{f"t_{k}": v["total"] for k, v in res["terms"].items()}})
    return pd.DataFrame(out)


EDGE_GRID = dict(w=[0.7, 0.85], hl=[60, 120], lam=[12, 24], prior_n=[400, 800], hl_q=[150, 300])
_POOL: dict = {}   # filled before the fork so workers share the loaded data


def _score(prm: dict) -> dict:
    x = walk(_POOL["data"], [2022, 2023], prm, {}, _POOL["p_q"], _POOL["cache"], _POOL["qcache"])
    return {**prm, "margin_mse": float(((x.margin - x.y_margin) ** 2).mean()), "total_mse": float(((x.total - x.y_total) ** 2).mean())}


def choose(d: Path) -> None:
    data = Data(d)
    p_q = questionable_miss_rate(data)
    _POOL.update(data=data, p_q=p_q, cache={}, qcache={})
    tried: list = []
    with multiprocessing.get_context("fork").Pool(4) as pool:
        def run(prms):
            for rec in pool.imap(_score, prms, chunksize=3):
                tried.append(rec)
                if len(tried) % 30 == 0:
                    pd.DataFrame(tried).to_csv(safe_out(HERE / "tried_settings.csv"), index=False)
                    print("settings done", len(tried), flush=True)
            best = min(tried, key=lambda r: r["margin_mse"] + r["total_mse"])
            return {k: v for k, v in best.items() if not k.endswith("_mse")}

        best = run([{**dict(zip(CARRY_GRID, c)), **BASE_QB} for c in itertools.product(*CARRY_GRID.values())])
        prm = run([{**best, **dict(zip(QB_GRID, c))} for c in itertools.product(*QB_GRID.values())])
        # the first best sat on the grid's edge in most directions: widen those edges, still on 2022-2023 only
        prm = run([{**prm, **dict(zip(EDGE_GRID, c))} for c in itertools.product(*EDGE_GRID.values())])
    pd.DataFrame(tried).to_csv(safe_out(HERE / "tried_settings.csv"), index=False)
    coef, raw = fit_terms(data, prm, p_q)
    json.dump({"params": prm, "coef": coef, "coef_before_sign_rule": raw, "p_questionable_missed": p_q, "qb_priors": {"first_round": data.priors[True], "other": data.priors[False]},
               "settings_tried": len(tried)}, open(safe_out(HERE / "chosen.json"), "w"), indent=1)
    print(open(HERE / "chosen.json").read())


def questionable_miss_rate(data: Data) -> float:
    """Share of Questionable starters (2016-2021) who played no snap."""
    n = miss = 0
    played: dict = {}
    for team, seq in data.snaps.items():
        for day, rec in seq:
            played[(team, day)] = set(rec)
    for r in data.games[(data.games.season <= 2021) & data.games.home_score.notna()].itertuples():
        for team in (r.home_team, r.away_team):
            if (team, r.day) not in played:
                continue
            hist = [rec for dd, rec in data.snaps.get(team, []) if dd < r.day][-6:]
            for pid, status in data.report(r.season, r.week, team, r.kick).items():
                seen = [rec[pid][1] for rec in hist if pid in rec]
                if status == "Questionable" and len(seen) >= 3 and np.mean(seen) >= 0.40:
                    n += 1
                    miss += pid not in played[(team, r.day)]
    return miss / n


def fit_terms(data: Data, prm: dict, p_q: float) -> tuple:
    """Each added term on the walk-forward residuals of the base (teams + passer) rating, 2018-2021. Wrong sign = 0."""
    cache, qcache = {}, {}
    x = walk(data, [2018, 2019, 2020, 2021], prm, {}, p_q, cache, qcache)
    inp = [cache[g] for g in x.game_id]
    rm, rt = (x.y_margin - x.margin).to_numpy(), (x.y_total - x.total).to_numpy()
    # units: team-points residual, home row then away row
    res = np.concatenate([(rt + rm) / 2.0, (rt - rm) / 2.0])
    cols = list(GR.UNITS_OWN) + list(GR.UNITS_OPP)
    a = []
    for side, other in (("home_out", "away_out"), ("away_out", "home_out")):
        for i in inp:
            a.append([i[side].get(u, 0.0) for u in GR.UNITS_OWN] + [i[other].get(u, 0.0) for u in GR.UNITS_OPP])
    a = np.column_stack([np.ones(len(a)), np.array(a)])
    raw = dict(zip(cols, np.linalg.lstsq(a, res, rcond=None)[0][1:]))
    # margin terms, jointly
    short = np.array([float(i["away_rest"] < GR.SHORT_REST and not i["neutral"]) for i in inp])
    bye = np.array([float(i["home_rest"] >= GR.BYE_REST) - float(i["away_rest"] >= GR.BYE_REST) for i in inp])
    stake = np.array([0.0 if not (i["home_state"] and i["away_state"]) else float(i["away_state"] in GR.DEAD) - float(i["home_state"] in GR.DEAD) for i in inp])
    mb = np.linalg.lstsq(np.column_stack([np.ones(len(rm)), short, bye, stake]), rm, rcond=None)[0]
    raw.update({"short_road": mb[1], "bye": mb[2], "stakes": mb[3]})
    w = np.array([max(0.0, i["wind"] - GR.WIND_KNEE) for i in inp])
    raw["wind"] = np.linalg.lstsq(np.column_stack([np.ones(len(rt)), w]), rt, rcond=None)[0][1]
    sign = {"OL": -1, "SK": -1, "DL": 1, "BK": 1, "CB": 1, "short_road": 1, "bye": 1, "stakes": 1, "wind": -1}
    # short_road and stakes are written as home-margin terms: a short road team and a dead road team both help home
    raw = {k: float(v) for k, v in raw.items()}
    coef = {k: (v if v * sign[k] > 0 else 0.0) for k, v in raw.items()}
    n = {"short_road": int(short.sum()), "bye": int((bye != 0).sum()), "stakes": int((stake != 0).sum()), "wind": int((w > 0).sum()), "games": len(rm)}
    print("term rows", n)
    return coef, raw


def lead_rows(data: Data) -> pd.DataFrame:
    """The plain lead (teams only, 240 days, ridge 5): nfl_rating_lead/lead.py with the quarterback off, 2022 to 2026."""
    cols = ["game_id", "season", "week", "game_date", "home_team", "away_team", "home_score", "away_score", "location", "posteam", "epa", "rush", "pass"]
    games, epa = [], []
    for y in range(2021, 2027):
        d = pd.read_csv(data.d / f"pbp_{y}.csv.gz", usecols=cols, low_memory=False)
        games.append(d.groupby("game_id").first().reset_index()[["game_id", "season", "week", "game_date", "home_team", "away_team", "home_score", "away_score", "location"]])
        p = d[((d["pass"] == 1) | (d["rush"] == 1)) & d.epa.notna() & d.posteam.notna()].copy()
        p["epa"] = p.epa.clip(-4, 4)
        epa.append(p.groupby(["game_id", "posteam"]).epa.sum().reset_index())
    g = pd.concat(games).sort_values(["game_date", "game_id"]).reset_index(drop=True)
    off = {(a, b): v for a, b, v in pd.concat(epa).itertuples(index=False)}
    teams = sorted(set(g.home_team))
    ix, n = {t: i for i, t in enumerate(teams)}, len(teams)
    g["d"] = pd.to_datetime(g.game_date)
    rows, seen = [], []
    for (season, week), block in g.groupby(["season", "week"], sort=False):
        d0 = block.d.min()
        past = [x for x in seen if x[0] < d0]
        if season >= 2022:
            A = np.zeros((len(past), 2 * n + 2))
            y, wt = np.zeros(len(past)), np.zeros(len(past))
            for i, (day, team, opp, home, value) in enumerate(past):
                A[i, ix[team]] = A[i, n + ix[opp]] = A[i, -1] = 1
                A[i, 2 * n] = home
                y[i], wt[i] = value, 0.5 ** ((d0 - day).days / 240)
            pen = np.eye(2 * n + 2) * 5
            pen[2 * n, 2 * n] = pen[-1, -1] = 1e-6
            be = np.linalg.solve(A.T @ (A * wt[:, None]) + pen, A.T @ (wt * y))
            for r in block.dropna(subset=["home_score"]).itertuples():
                edge = 0 if r.location == "Neutral" else 1
                ph = be[ix[r.home_team]] + be[n + ix[r.away_team]] + be[-2] * edge + be[-1]
                pa = be[ix[r.away_team]] + be[n + ix[r.home_team]] + be[-1]
                rows.append((season, week, SS.code(r.home_team), SS.code(r.away_team), ph - pa, ph + pa))
        for r in block.itertuples():
            for team, opp, pts, home in ((r.home_team, r.away_team, r.home_score, 1), (r.away_team, r.home_team, r.away_score, 0)):
                seen.append((r.d, team, opp, home if r.location != "Neutral" else 0, 0.5 * pts + 0.5 * (22.5 + off.get((r.game_id, team), 0))))
    return pd.DataFrame(rows, columns=["season", "week", "home", "away", "lead_margin", "lead_total"])


def exp037_rows(data: Data, ids: list) -> pd.DataFrame:
    """EXP-037's two frozen models on the same games (features from nflverse stats_team_week, as its ingestion builds them)."""
    from prediction_market_bot.c1_signal_ingestion.nfl_pregame_features import NFLPregameFeatureBuilder
    from prediction_market_bot.c1_signal_ingestion.nfl_qb_features import NFLQBFeatureBuilder
    from prediction_market_bot.pregame_shadow.nfl_model import NFLPregameModel
    from prediction_market_bot.pregame_shadow.nfl_qb_model import NFLQBChallengerModel
    ts = pd.concat([pd.read_csv(data.d / "ts" / f"{y}.csv", low_memory=False) for y in range(2020, 2027)])
    ts["off_epa"] = ts.passing_epa + ts.rushing_epa
    ts = ts[["season", "week", "season_type", "game_id", "team", "opponent_team", "off_epa"]].copy()
    ts["team"], ts["opponent_team"] = ts.team.map(SS.code), ts.opponent_team.map(SS.code)
    sch = data.games.copy()
    sch["gameday"] = sch.day.dt.date
    models = HERE.parents[1] / "models"
    frozen = (NFLPregameModel.load(models / "nfl_pregame_v1.json"), NFLPregameFeatureBuilder(ts, sch))
    qb = (NFLQBChallengerModel.load(models / "nfl_qb_challenger_v1.json"), NFLQBFeatureBuilder(ts, sch))
    out = []
    for r in sch[sch.game_id.isin(ids)].itertuples():
        rec = {"game_id": r.game_id}
        for name, (model, builder) in (("exp037", frozen), ("exp037qb", qb)):
            # noon UTC on gameday: the builder keeps games dated before as_of's UTC date, and a night kickoff is already
            # the next day in UTC, which would hand it the game it is predicting
            noon = datetime(r.gameday.year, r.gameday.month, r.gameday.day, 12, tzinfo=timezone.utc)
            row = builder.row(r.home_team, r.away_team, noon, r.home_rest, r.away_rest)
            if row is not None:
                dist = model.distribution(row["features"])
                rec[f"{name}_margin"] = dist["mu_margin"]
                if "mu_total" in dist:
                    rec[f"{name}_total"] = dist["mu_total"]
        out.append(rec)
    return pd.DataFrame(out)


def paired(x: pd.DataFrame, a: str, b: str, truth: str) -> dict:
    """Mean squared error of ``a`` minus that of ``b`` (negative = a is better), 95% by week."""
    from prediction_market_bot.quant.inference import cluster_bootstrap
    y = x.dropna(subset=[a, b])
    diff = (y[a] - y[truth]) ** 2 - (y[b] - y[truth]) ** 2
    by = {f"{s}-{w}": list(v) for (s, w), v in diff.groupby([y.season, y.week])}
    mean, lo, hi = cluster_bootstrap(by)
    return {"games": len(y), "weeks": len(by), "mse_diff": mean, "lo": lo, "hi": hi,
            "rmse_a": float(np.sqrt(((y[a] - y[truth]) ** 2).mean())), "rmse_b": float(np.sqrt(((y[b] - y[truth]) ** 2).mean()))}


def chosen() -> dict:
    return json.loads((HERE / "chosen.json").read_text())


def judge(d: Path) -> None:
    data = Data(d)
    c = chosen()
    prm, coef, p_q = c["params"], c["coef"], c["p_questionable_missed"]
    lead = lead_rows(data)

    def frame(seasons):
        cache, qcache = {}, {}
        x = walk(data, seasons, prm, coef, p_q, cache, qcache)
        x = x.merge(data.games[["game_id", "home_team", "away_team", "gameday"]], on="game_id")
        x = x.merge(lead, left_on=["season", "week", "home_team", "away_team"], right_on=["season", "week", "home", "away"], how="left")
        return x.merge(exp037_rows(data, list(x.game_id)), on="game_id", how="left"), cache

    # smallest detectable difference, from the choose seasons only, before any judge game is scored
    x0, _ = frame([2022, 2023])
    n_judge = int((data.games.season.isin([2024, 2025, 2026]) & data.games.home_score.notna() & (data.games.gameday < SEAL)).sum())
    mde = {}
    for what in ("margin", "total"):
        diff = (x0[what] - x0[f"y_{what}"]) ** 2 - (x0[f"lead_{what}"] - x0[f"y_{what}"]) ** 2
        se_pts = 2.8 * diff.std() / np.sqrt(n_judge)
        rmse = np.sqrt(((x0[f"lead_{what}"] - x0[f"y_{what}"]) ** 2).mean())
        mde[what] = {"mse": float(se_pts), "rmse_points": float(se_pts / (2 * rmse)), "judge_games": n_judge}
    print("smallest detectable (80% power, two-sided 95%):", mde)

    x, cache = frame([2024, 2025, 2026])
    res = {"smallest_detectable": mde}
    for what in ("margin", "total"):
        truth = f"y_{what}"
        rec = {"vs_lead": paired(x, what, f"lead_{what}", truth)}
        for other in ("exp037", "exp037qb"):
            if f"{other}_{what}" in x:
                rec[f"vs_{other}"] = paired(x, what, f"{other}_{what}", truth)
        rec["close_rmse"] = float(np.sqrt(((x[f"close_{what}"] - x[truth]) ** 2).mean()))
        rec["distance_to_close"] = {k: float(np.sqrt(((x[col] - x[f"close_{what}"]) ** 2).mean()))
                                    for k, col in (("ours", what), ("lead", f"lead_{what}"), ("exp037", f"exp037_{what}")) if col in x}
        rec["by_season"] = {int(s): paired(g, what, f"lead_{what}", truth)["mse_diff"] for s, g in x.groupby("season")}
        res[what] = rec
    x.to_csv(safe_out(HERE / "judge_games.csv"), index=False)
    json.dump(res, open(safe_out(HERE / "results.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


RATING_WEEKS = (4, 5, 6, 7, 8, 16)   # 4-8: judged weeks, for the live-equals-offline test; 16: the current week


def ratings(d: Path) -> None:
    """The dated ratings file game_rating reads. Week 16 takes the live forecast wind and the injury report as it stands."""
    from prediction_market_bot.nfl_engine import weather_forecast as WF
    data = Data(d)
    c = chosen()
    prm, coef, p_q = c["params"], c["coef"], c["p_questionable_missed"]
    now = datetime.now(timezone.utc)
    weeks = []
    for week in RATING_WEEKS:
        wk = data.games[(data.games.season == 2026) & (data.games.week == week)]
        day = wk.day.min()
        qbv = data.passer_values(day, prm["prior_n"], prm["hl_q"])
        st = data.state(2026, day, prm, coef, qbv)
        games = []
        for r in wk.itertuples():
            g = data.inputs(r, p_q)
            g["gameday"] = str(r.gameday)[:10]
            if week == RATING_WEEKS[-1] and str(r.roof) not in ("dome", "closed"):
                fc = WF.fetch_forecast(r.stadium_id, r.kick)
                g["wind"] = float(fc["wind_mph"]) if fc and fc.get("wind_mph") is not None else 0.0
                g["wind_source"] = f"forecast issued {fc['issued_utc']}" if fc else "no forecast: 0"
            games.append(g)
        used = {g[k] for g in games for k in ("home_qb", "away_qb")}
        st["qb"] = {p: round(float(v), 4) for p, v in st["qb"].items() if p in used}
        st["as_of_utc"] = str(np.datetime64(day, "D")) + "T00:00:00Z"
        weeks.append({"season": 2026, "week": week, "state": st, "games": games})
    out = safe_out(HERE / "nfl_game_ratings.json")  # promote by copying over data/reference/nfl_game_ratings.json
    out.write_text(json.dumps({"built_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "params": prm, "weeks": weeks}, indent=1, default=float) + "\n")
    print("wrote", GR.RATINGS_PATH, GR.RATINGS_PATH.stat().st_size, "bytes")


if __name__ == "__main__":
    d, step = Path(sys.argv[1]), sys.argv[2]
    if step == "prep":
        prep(d)
    elif step == "choose":
        choose(d)
    elif step == "judge":
        judge(d)
    elif step == "ratings":
        ratings(d)
