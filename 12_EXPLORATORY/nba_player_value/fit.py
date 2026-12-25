"""W178.3: player values as of each game date, the absence shift for every game, and the wave's pass rule. See SPEC.md.

Usage: PYTHONPATH=src python3 fit.py <NBA_EVENTS root holding raw/>     (run repro_177.py first: it caches the 177.1 build)
Writes results.json, shift.csv.gz and player_values.json beside this file.
"""
from __future__ import annotations

import json
import pickle
import sys
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
for d in ("nba_engine_v3", "nba_availability", "."):
    sys.path.insert(0, str(EXP / d))
from _fence import safe_out  # noqa: E402
import run_w93_1 as W  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_availability as A  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_lineups as L  # noqa: E402
from prediction_market_bot.nba_engine import player_value as PV, who_plays as WP  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

CACHE = HERE / "_cache"
TRAIN_SEASONS = (2021, 2022)          # box coefficients, ridge strength, replacement, pace: never judged
JUDGED = (2023, 2024, 2025)
SEEN = 2026
LAMBDAS = (500, 1000, 2000, 4000, 8000)
STATS = ["points", "assists", "turnovers", "rebounds_offensive", "rebounds_defensive", "steals", "blocks",
         "field_goals_attempted", "three_pointers_attempted", "free_throws_attempted", "fouls_personal"]
TOP_N, TOP_MIN = 40, 1000.0           # the top-40 test
BOOT, SEED = 4000, 20261224
FEB = date(2026, 2, 1)


def pid(x) -> str:
    return str(int(float(x)))


def stints(root, b):
    """The clean, eligible stints of every season, ids as strings (the same filter as the 177.1 build)."""
    path = CACHE / "stints.pkl"
    if path.exists():
        return pickle.loads(path.read_bytes())
    keep = set(b["pg"].game_id.astype(str))
    out = []
    for s in W.SEASONS:
        st = L.build_stints(W.rd(root, "pbp", s), W.rd(root, "lineups", s), W.rd(root, "schedule", s).assign(game_id=lambda d: d.game_id.astype(str)))
        st = st[st.game_id.astype(str).isin(keep)].copy()
        st["game_id"] = st.game_id.astype(str)
        for c in [f"{side}{i}" for side in ("home", "away") for i in range(1, 6)]:
            st[c] = st[c].map(pid)
        out.append(st)
        print("stints", s, len(st), flush=True)
    st = pd.concat(out, ignore_index=True)
    safe_out(path).write_bytes(pickle.dumps(st))
    return st


class Design:
    """Stint rows as sparse (columns, values, weight, y): columns 0 = intercept, 1 = home, then O and D per player."""

    def __init__(self, st, index):
        self.P = len(index)
        self.n = 2 + 2 * self.P
        cols, vals, w, y, game = [], [], [], [], []
        h = np.stack([st[f"home{i}"].map(index).to_numpy() for i in range(1, 6)], axis=1)
        a = np.stack([st[f"away{i}"].map(index).to_numpy() for i in range(1, 6)], axis=1)
        for off, dfn, pts, poss, home in ((h, a, "pts_h", "poss_h", 1.0), (a, h, "pts_a", "poss_a", 0.0)):
            m = st[poss].to_numpy(float) > 0
            k = int(m.sum())
            cols.append(np.column_stack([np.zeros(k, int), np.ones(k, int), 2 + off[m], 2 + self.P + dfn[m]]))
            vals.append(np.column_stack([np.ones(k), np.full(k, home), np.ones((k, 5)), -np.ones((k, 5))]))
            w.append(st[poss].to_numpy(float)[m])
            y.append(100.0 * st[pts].to_numpy(float)[m] / st[poss].to_numpy(float)[m])
            game.append(st.game_id.to_numpy()[m])
        self.cols, self.vals = np.concatenate(cols), np.concatenate(vals)
        self.w, self.y, self.game = np.concatenate(w), np.concatenate(y), np.concatenate(game)

    def normal(self, mask):
        c, v, w, y = self.cols[mask], self.vals[mask], self.w[mask], self.y[mask]
        flat = (c[:, :, None] * self.n + c[:, None, :]).ravel()
        gram = np.bincount(flat, weights=(v[:, :, None] * v[:, None, :] * w[:, None, None]).ravel(), minlength=self.n ** 2)
        rhs = np.bincount(c.ravel(), weights=(v * (w * y)[:, None]).ravel(), minlength=self.n)
        return gram.reshape(self.n, self.n), rhs

    def solve(self, gram, rhs, prior_o, prior_d, lam):
        prior = np.concatenate([[0.0, 0.0], prior_o, prior_d])
        act = np.flatnonzero((np.diag(gram) > 0) | (np.arange(self.n) < 2))
        beta = prior.copy()
        beta[act] = PV.ridge(gram[np.ix_(act, act)], rhs[act], prior[act], lam, 2)
        return beta


class Box:
    """Per-(game, player) counting stats with possessions and minutes on the floor."""

    def __init__(self, b, st, index):
        pg = L.player_game_table(st)
        pg["person_id"], pg["game_id"] = pg.person_id.map(pid), pg.game_id.astype(str)
        pb = b["pb"][["game_id", "person_id"] + STATS].copy()
        pb["game_id"], pb["person_id"] = pb.game_id.astype(str), pb.person_id.map(pid)
        d = pg.merge(pb.drop_duplicates(["game_id", "person_id"]), on=["game_id", "person_id"], how="left")
        d = d[d.sec > 0]
        self.i = d.person_id.map(index).to_numpy()
        self.game = d.game_id.to_numpy()
        self.side = d.side.to_numpy()
        self.data = np.column_stack([d[c].fillna(0).to_numpy(float) for c in STATS] + [d.poss.to_numpy(float), d.sec.to_numpy(float) / 60.0, np.ones(len(d))])
        self.P = len(index)

    def totals(self, mask):
        t = np.zeros((self.P, self.data.shape[1]))
        np.add.at(t, self.i[mask], self.data[mask])
        return t


def features(t):
    """(design rows [1, per-100 stats, minutes per game], weighted minutes)."""
    poss, mins, games = t[:, len(STATS)], t[:, len(STATS) + 1], t[:, len(STATS) + 2]
    per100 = 100.0 * t[:, :len(STATS)] / np.maximum(poss, 1.0)[:, None]
    return np.column_stack([np.ones(len(t)), per100, mins / np.maximum(games, 1e-9)]), mins


def priors(t, coef, repl):
    X, mins = features(t)
    out = []
    for side in ("o", "d"):
        v = PV.box_blend(X @ coef[side], mins, repl[side])
        out.append(np.where(mins > 0, v, repl[side]))
    return out


def fit_fixed(des, box, season_of_row, season_of_box, team_game):
    """Ridge strength, box coefficients, replacement and pace from 2020-21 and 2021-22 only."""
    g21, r21 = des.normal(season_of_row == 2021)
    zero = np.zeros(des.P)
    m22 = season_of_row == 2022
    errs = {}
    for lam in LAMBDAS:
        beta = des.solve(g21, r21, zero, zero, lam)
        pred = (beta[des.cols[m22]] * des.vals[m22]).sum(axis=1)
        errs[lam] = float(np.average((des.y[m22] - pred) ** 2, weights=des.w[m22]))
    lam = min(errs, key=errs.get)
    g22, r22 = des.normal(m22)
    beta = des.solve(g21 + g22, r21 + r22, zero, zero, lam)
    t = box.totals(np.isin(season_of_box, TRAIN_SEASONS))
    X, mins = features(t)
    use = mins > 0
    sw = np.sqrt(mins[use])
    coef = {}
    for side, target in (("o", beta[2:2 + des.P]), ("d", beta[2 + des.P:])):
        coef[side] = np.linalg.lstsq(X[use] * sw[:, None], target[use] * sw, rcond=None)[0]
    # replacement: box value of players outside their team's top nine in minutes, season by season
    d = pd.DataFrame({"season": season_of_box, "i": box.i, "team": team_game, "min": box.data[:, len(STATS) + 1]})
    d = d[d.season.isin(TRAIN_SEASONS)].groupby(["season", "team", "i"])["min"].sum().reset_index()
    d["rank"] = d.groupby(["season", "team"])["min"].rank(ascending=False, method="first")
    low = d[d["rank"] > PV.TOP_OUTSIDE]
    repl = {side: float(np.average(X[low.i] @ coef[side], weights=low["min"])) for side in ("o", "d")}
    poss = box.data[np.isin(season_of_box, TRAIN_SEASONS)][:, len(STATS)].sum() / 5.0
    n_team_games = len({(g, s) for g, s, se in zip(box.game, box.side, season_of_box) if se in TRAIN_SEASONS})
    return {"lam": lam, "lam_errors": errs, "coef": coef, "repl": repl, "pace": float(poss / n_team_games)}


class Values:
    """Values as of a date: earlier seasons at ``DECAY`` per season back plus this season before the date."""

    def __init__(self, des, box, row_season, row_day, box_season, box_day, fixed):
        self.des, self.box, self.fixed = des, box, fixed
        self.row_season, self.row_day, self.box_season, self.box_day = row_season, row_day, box_season, box_day
        self.full = {s: (*des.normal(row_season == s), box.totals(box_season == s)) for s in W.SEASONS}

    def walk(self, season, days):
        """Yield (day, o, d, weighted minutes) for each day of ``season`` in order; only games before the day are in."""
        earlier = [s for s in W.SEASONS if s < season]
        gram = sum(PV.DECAY ** (season - s) * self.full[s][0] for s in earlier)
        rhs = sum(PV.DECAY ** (season - s) * self.full[s][1] for s in earlier)
        tot = sum(PV.DECAY ** (season - s) * self.full[s][2] for s in earlier)
        last = date.min
        for day in sorted(days):
            new_r = (self.row_season == season) & (self.row_day >= last) & (self.row_day < day)
            new_b = (self.box_season == season) & (self.box_day >= last) & (self.box_day < day)
            if new_r.any():
                g, r = self.des.normal(new_r)
                gram, rhs = gram + g, rhs + r
                tot = tot + self.box.totals(new_b)
            last = day
            po, pdf = priors(tot, self.fixed["coef"], self.fixed["repl"])
            beta = self.des.solve(gram, rhs, po, pdf, self.fixed["lam"])
            o, d = beta[2:2 + self.des.P], beta[2 + self.des.P:]
            known = tot[:, len(STATS) + 1] > 0
            yield day, np.where(known, o, np.nan), np.where(known, d, np.nan), tot[:, len(STATS) + 1]


def absences(b, inj, rates, names, index, gids):
    """{game_id: {"home": [(minutes, player index)], "away": [...]}}: rotation players the last report before tip -60 min has out."""
    rot = L.rotation_weights(b["pg"], b["team_of"], b["gm"])
    rot["game_id"] = rot.game_id.astype(str)
    rot = rot[rot.game_id.isin(gids)]
    nm = names.assign(person_id=names.person_id.map(pid)).drop_duplicates("person_id").set_index("person_id")["norm_name"]
    by = {}
    for (g, t), x in rot.groupby(["game_id", "team_id"]):
        by[(g, str(t))] = [(nm.get(pid(p), pid(p)), pid(p), float(w)) for p, w in zip(x.person_id, x.w)]
    sid = b["sid"]
    out = {}
    for g in gids:
        meta = b["gm"].loc[g]
        slot, rep = A.last_report_before_tip(inj.get(meta.day, {}), meta.day, meta.tip_earliest.to_pydatetime(), 60.0)
        if slot is None:
            continue
        sides = {}
        for side in ("home", "away"):
            rows = by.get((g, str(sid.loc[g][f"{side}_team_id"])))
            if not rows:
                break
            probs = WP.probabilities({n: w for n, _, w in rows}, rep, None, rates)
            sides[side] = [(w * 240.0, index[p]) for n, p, w in rows if probs[n][1] < 0.5 and p in index]
        if len(sides) == 2:
            out[g] = sides
    return out


def fit(X, y, seasons, train):
    m = np.isin(seasons, train) & np.isfinite(y)
    return np.linalg.lstsq(X[m], y[m], rcond=None)[0]


def shifts_for(X, y, seasons):
    """Each season's shifts from weights fitted on the other judged seasons (2025-26 on all three)."""
    out, weights = np.zeros(len(y)), {}
    for s in (*JUDGED, SEEN):
        beta = fit(X, y, seasons, [t for t in JUDGED if t != s])
        weights[s] = beta.tolist()
        out[seasons == s] = X[seasons == s] @ beta
    return out, weights


def score(diff, dates, mask):
    by = {}
    for d, v in zip(dates[mask], diff[mask]):
        by.setdefault(d, []).append(float(v))
    mean, lo, hi = cluster_bootstrap(by, b=BOOT, seed=SEED)
    vals = diff[mask]
    se = float(np.sqrt(sum((np.sum(np.asarray(v) - mean)) ** 2 for v in by.values())) / len(vals))
    return {"n": int(mask.sum()), "delta_mse": round(mean, 4), "lo": round(lo, 4), "hi": round(hi, 4), "se": round(se, 4)}


def main(root: Path):
    b = pickle.loads((CACHE / "build.pkl").read_bytes())
    _F, rates, _rdf, names = pickle.loads((CACHE / "factors.pkl").read_bytes())
    st = stints(root, b)
    ids = sorted({p for side in ("home", "away") for i in range(1, 6) for p in st[f"{side}{i}"].unique()})
    index = {p: i for i, p in enumerate(ids)}
    des, box = Design(st, index), Box(b, st, index)
    gm = b["gm"].copy()
    gm.index = gm.index.astype(str)
    season_of, day_of = gm.season.to_dict(), gm.day.to_dict()
    row_season = np.array([season_of[g] for g in des.game])
    row_day = np.array([day_of[g] for g in des.game])
    box_season = np.array([season_of[g] for g in box.game])
    box_day = np.array([day_of[g] for g in box.game])
    sid = b["sid"]
    team_game = np.array([str(sid.at[g, f"{s}_team_id"]) for g, s in zip(box.game, box.side)])
    fixed = fit_fixed(des, box, row_season, box_season, team_game)
    print("fixed: lambda", fixed["lam"], "replacement", fixed["repl"], "pace", round(fixed["pace"], 2), flush=True)

    T = pd.read_csv(EXP / "nba_joined_run" / "season_table.csv.gz", dtype={"game_id": str})
    missing = sorted(set(T.game_id) - set(gm.index))
    gids = [g for g in T.game_id if g in gm.index]
    out_lists = absences(b, W.load_inj(), rates, names, index, gids)
    print("games", len(T), "with an injury report and rotation", len(out_lists), "not in the build", len(missing), flush=True)

    vals = Values(des, box, row_season, row_day, box_season, box_day, fixed)
    nm = names.assign(person_id=names.person_id.map(pid)).drop_duplicates("person_id").set_index("person_id")["norm_name"]
    who = [nm.get(p, p) for p in ids]
    feats, feb, opening, top_out = {}, None, None, {}
    for season in (*JUDGED, SEEN):
        by_day = {}
        for g in gids:
            if season_of[g] == season:
                by_day.setdefault(day_of[g], []).append(g)
        days = set(by_day) | ({FEB, date(2025, 10, 21)} if season == SEEN else set())
        for day, o, d, mins in vals.walk(season, days):
            if season == SEEN and day == FEB:
                feb = (o, d, mins)
            if season == SEEN and day == date(2025, 10, 21):
                opening = (o, d, mins)
            elig = np.where(mins >= TOP_MIN, o + d, -np.inf)
            top = set(np.argsort(-np.nan_to_num(elig, nan=-np.inf))[:TOP_N])
            for g in by_day.get(day, []):
                if g not in out_lists:
                    continue
                rows = {s: [(m, None if np.isnan(o[i]) else float(o[i]), None if np.isnan(d[i]) else float(d[i])) for m, i in out_lists[g][s]]
                        for s in ("home", "away")}
                feats[g] = PV.absence_features(rows["home"], rows["away"], fixed["repl"], fixed["pace"])
                top_out[g] = any(i in top for s in ("home", "away") for _, i in out_lists[g][s])
        print("values", season, flush=True)

    f = pd.DataFrame.from_dict(feats, orient="index").reindex(T.game_id).fillna(0.0)
    safe_out(CACHE / "features.pkl").write_bytes(pickle.dumps((f, top_out)))
    seasons, dates = T.season.to_numpy(), T.date.to_numpy().astype(str)
    res_m = (T.margin - T.eng_margin).to_numpy(float)
    res_t = (T.total - T.eng_total).to_numpy(float)
    judged = np.isin(seasons, JUDGED) & np.isfinite(res_m)
    top = np.array([top_out.get(g, False) for g in T.game_id])
    result = {"n_rows": len(T), "with_report": len(out_lists), "lambda": fixed["lam"], "lambda_errors": fixed["lam_errors"],
              "replacement": fixed["repl"], "pace": fixed["pace"], "versions": {}}
    versions = {"declared_value_and_minutes": (["x", "z"], ["xt", "zt"]), "value_only": (["x"], ["xt"]), "minutes_only": (["z"], ["zt"])}
    declared = None
    for name, (mc, tc) in versions.items():
        sm, wm = shifts_for(f[mc].to_numpy(float), res_m, seasons)
        stv, wt = shifts_for(f[tc].to_numpy(float), res_t, seasons)
        dm = (res_m - sm) ** 2 - res_m ** 2
        dt = (res_t - stv) ** 2 - res_t ** 2
        v = {"margin_weights": wm, "total_weights": wt,
             "margin": {"pooled": score(dm, dates, judged), **{str(s): score(dm, dates, judged & (seasons == s)) for s in JUDGED},
                        "2026_seen_before": score(dm, dates, (seasons == SEEN) & np.isfinite(res_m)),
                        "top40_out": score(dm, dates, judged & top), "no_top40_out": score(dm, dates, judged & ~top)},
             "total": {"pooled": score(dt, dates, judged), **{str(s): score(dt, dates, judged & (seasons == s)) for s in JUDGED},
                       "2026_seen_before": score(dt, dates, (seasons == SEEN) & np.isfinite(res_t)), "top40_out": score(dt, dates, judged & top)},
             "top40_rmse": {"without": float(np.sqrt(np.mean(res_m[judged & top] ** 2))), "with": float(np.sqrt(np.mean((res_m - sm)[judged & top] ** 2)))},
             "mean_abs_shift_top40": float(np.mean(np.abs(sm[judged & top])))}
        if "kalshi_margin" in T:
            k = (seasons == SEEN) & T.kalshi_margin.notna().to_numpy() & np.isfinite(res_m)
            km = (T.margin - T.kalshi_margin).to_numpy(float)
            v["vs_kalshi_2026"] = {"n": int(k.sum()), "mse_engine": float(np.mean(res_m[k] ** 2)), "mse_with_shift": float(np.mean((res_m - sm)[k] ** 2)),
                                   "mse_kalshi": float(np.mean(km[k] ** 2))}
        result["versions"][name] = v
        if name == "declared_value_and_minutes":
            declared = (sm, stv, wm, wt)
        print(name, json.dumps(v["margin"]["pooled"]), "top40", json.dumps(v["margin"]["top40_out"]), flush=True)

    sm, stv, wm, wt = declared
    pd.DataFrame({"game_id": T.game_id, "shift_margin": np.round(sm, 3), "shift_total": np.round(stv, 3)}).to_csv(
        safe_out(HERE / "shift.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})

    o, d, mins = feb
    v = o + d
    order = [i for i in np.argsort(-np.nan_to_num(v, nan=-99)) if mins[i] >= 500]
    result["top20_2026_02_01"] = [[who[i], round(float(v[i]), 2), round(float(o[i]), 2), round(float(d[i]), 2), int(mins[i])] for i in order[:20]]
    move = v - (opening[0] + opening[1])
    both = [i for i in range(len(ids)) if mins[i] >= 500 and opening[2][i] >= 500 and np.isfinite(move[i])]
    result["movers_2026_02_01"] = [[who[i], round(float(opening[0][i] + opening[1][i]), 2), round(float(v[i]), 2), int(mins[i])]
                                   for i in sorted(both, key=lambda i: -abs(move[i]))[:10]]

    # the file the box reads: values through the last game of 2025-26, weights from 2022-23..2024-25 (the judged ones)
    last = max(day_of.values())
    (_, o, d, mins), = list(vals.walk(SEEN, [date(2026, 10, 1)]))
    recent = pd.DataFrame({"i": box.i, "day": box_day, "season": box_season, "min": box.data[:, len(STATS) + 1]})
    recent = recent[recent.season == SEEN].sort_values("day").groupby("i").tail(WP.N_ROT).groupby("i")["min"].mean().to_dict()
    players = {}
    for i in sorted(range(len(ids)), key=lambda i: mins[i]):     # a shared name keeps the player with more minutes
        if mins[i] > 0 and np.isfinite(o[i]):
            players[who[i]] = {"o": round(float(o[i]), 3), "d": round(float(d[i]), 3), "value": round(float(o[i] + d[i]), 3),
                               "mpg": round(float(recent.get(i, 0.0)), 1), "weighted_min": int(mins[i])}
    values = {"version": PV.VERSION, "as_of": last.isoformat(), "unit": "points per 100 possessions above average",
              "replacement": {k: round(x, 4) for k, x in fixed["repl"].items()}, "pace": round(fixed["pace"], 3),
              # total is zero on purpose: the fitted totals version made the totals error much worse (RESULT_W178_3.md)
              "weights": {"margin": [round(x, 4) for x in wm[SEEN]], "total": [0.0, 0.0]},
              "total_weights_fitted_not_used": [round(x, 4) for x in wt[SEEN]], "passed_pass_rule": False, "players": players}
    safe_out(HERE / "player_values.json").write_text(json.dumps(values, separators=(",", ":"), sort_keys=True) + "\n")
    safe_out(HERE / "results.json").write_text(json.dumps(result, indent=1, default=float) + "\n")
    for row in result["top20_2026_02_01"]:
        print("top", row)
    for row in result["movers_2026_02_01"]:
        print("mover", row)


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
