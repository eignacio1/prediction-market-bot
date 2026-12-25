"""W178.5 skater value: ridge adjusted plus-minus on xG (5v5 and power play) plus shrunk finishing, per vintage (season s uses s-2 at 0.5 and s-1 at 1).

``python3 skater_value.py <store>`` writes values.csv.gz (one row per priced season and skater, 2022..2026) and prints the top lists.
xG: seasons 2022+ walk-forward (``inputs.xg_by_season``); 2021 is scored in-sample (no earlier season). Penalty kill is not valued."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nhl_engine import frozen as F, inputs as I

HERE = Path(__file__).resolve().parent
EV = F.EV_COLS + ["shooter_id"]
HISTORY = [2021, 2022, 2023, 2024, 2025]
LAMBDA_GRID = [2, 5, 10, 20, 40, 80, 160]          # hours of ice the prior (zero effect) is worth
FIN_PRIOR_GAMES = 150.0
REPL_MAX_GP = 20


def scored_shots(store):
    g, ev, bx = F.read_tables(store, HISTORY, ev_cols=EV, box_cols=["game_id", "season", "team_id", "player_id", "group", "toi_s", "is_home"])
    g = F.finished(g)
    ev = ev[ev["game_id"].isin(g["game_id"])]
    s = I.shots(ev)
    from sklearn.linear_model import LogisticRegression
    first = s[s["season"] == 2021].copy()
    m = LogisticRegression(C=1.0, max_iter=500).fit(I.design(first), first["goal"])
    first["xg"] = m.predict_proba(I.design(first))[:, 1]
    return g, pd.concat([first, I.xg_by_season(s, 2022)], ignore_index=True), bx[bx["game_id"].isin(g["game_id"])]


def attack_rows(store, season, g, sx, bx):
    """One row per (stint, attacking side) at 5v5 or with a man advantage, both goalies in: dur, xg, skaters of both sides."""
    sh = pd.read_parquet(Path(store) / f"shifts_{season}.parquet", columns=["game_id", "player_id", "team_id", "period", "start_s", "end_s"])
    games = g[g["season"] == season].set_index("game_id")[["home_team_id", "game_type"]]
    gl = set(zip(bx.loc[bx["group"] == "goalies", "game_id"], bx.loc[bx["group"] == "goalies", "player_id"]))
    shots = {k: v for k, v in sx[sx["season"] == season].groupby(["game_id", "period"])}
    rows = []
    for (gid, per), d in sh.groupby(["game_id", "period"]):
        if gid not in games.index or (games.at[gid, "game_type"] == 2 and per >= 5):
            continue
        st, en, pl = d["start_s"].to_numpy(), d["end_s"].to_numpy(), d["player_id"].to_numpy()
        home = d["team_id"].to_numpy() == games.at[gid, "home_team_id"]
        isg = np.array([(gid, p) in gl for p in pl])
        cut = np.unique(np.concatenate([st, en]))
        lo, hi = cut[:-1], cut[1:]
        on = (st[:, None] <= lo[None, :]) & (en[:, None] >= hi[None, :])
        nh, na = on[home & ~isg].sum(0), on[~home & ~isg].sum(0)
        okg = (on[home & isg].sum(0) == 1) & (on[~home & isg].sum(0) == 1)
        use = okg & (np.minimum(nh, na) >= 3) & (np.maximum(nh, na) <= 5) & ~((nh == na) & (nh < 5))
        xg = np.zeros((2, len(lo)))                    # 0 = home attacking
        s = shots.get((gid, per))
        if s is not None:
            seg = np.searchsorted(cut, s["time_in_period_s"].to_numpy(), side="left") - 1     # lo < t <= hi
            ok = (seg >= 0) & (seg < len(lo))
            np.add.at(xg, (np.where(s["owner_is_home"].to_numpy().astype(bool), 0, 1)[ok], seg[ok]), s["xg"].to_numpy()[ok])
        for j in np.nonzero(use)[0]:
            hs, as_ = tuple(pl[on[:, j] & home & ~isg]), tuple(pl[on[:, j] & ~home & ~isg])
            dur = float(hi[j] - lo[j])
            for side, (att, deff) in enumerate(((hs, as_), (as_, hs))):
                if len(att) < len(deff):
                    continue
                kind = "5v5" if len(att) == len(deff) else "pp"
                rows.append((gid, season, kind, dur, xg[side, j], 1 - side, len(att) - len(deff), att, deff))
    return pd.DataFrame(rows, columns=["game_id", "season", "kind", "dur", "xg", "home", "adv", "att", "def"])


def design(r, players):
    """Sparse [1, home, two-man advantage, attackers..., defenders...]."""
    ix = {p: i for i, p in enumerate(players)}
    n, P = len(r), len(players)
    rr, cc = [], []
    for i, (a, d) in enumerate(zip(r["att"], r["def"])):
        rr += [i] * (len(a) + len(d))
        cc += [3 + ix[p] for p in a] + [3 + P + ix[p] for p in d]
    X = sparse.csr_matrix((np.ones(len(rr)), (rr, cc)), shape=(n, 3 + 2 * P))
    base = sparse.csr_matrix(np.column_stack([np.ones(n), r["home"].to_numpy(float), (r["adv"] == 2).to_numpy(float)]))
    return X + sparse.hstack([base, sparse.csr_matrix((n, 2 * P))]).tocsr()


def ridge(X, y, w, lam):
    A = (X.T @ X.multiply(w[:, None])).toarray()
    pen = np.full(A.shape[0], float(lam))
    pen[:3] = 1e-6
    A[np.diag_indices_from(A)] += pen
    return np.linalg.solve(A, X.T @ (w * y))


def rapm(r, weight_by_season, lam):
    players = sorted({p for t in r["att"] for p in t} | {p for t in r["def"] for p in t})
    hrs = r["dur"].to_numpy() / 3600.0
    w = hrs * r["season"].map(weight_by_season).to_numpy()
    b = ridge(design(r, players), r["xg"].to_numpy() / hrs, w, lam)
    P = len(players)
    return {p: (b[3 + i], b[3 + P + i]) for i, p in enumerate(players)}


def choose_lambda(r):
    """Game-split cross-fit on 2021-22 and 2022-23 stints: weighted squared error of xG per hour in the held-out half."""
    r = r[r["season"].isin([2021, 2022])]
    half = (r["game_id"] % 2).to_numpy()
    players = sorted({p for t in r["att"] for p in t} | {p for t in r["def"] for p in t})
    X = design(r, players)
    hrs = r["dur"].to_numpy() / 3600.0
    y = r["xg"].to_numpy() / hrs
    out = {}
    for lam in LAMBDA_GRID:
        e = 0.0
        for k in (0, 1):
            tr, te = half == k, half != k
            b = ridge(X[tr], y[tr], hrs[tr], lam)
            e += float((hrs[te] * (y[te] - X[te] @ b) ** 2).sum())
        out[lam] = e
    return min(out, key=out.get), out


def main(store):
    g, sx, bx = scored_shots(store)
    parts = []
    for s in HISTORY:
        parts.append(attack_rows(store, s, g, sx, bx))
        print(s, len(parts[-1]), "rows; 5v5 hours", round(parts[-1].query("kind=='5v5'").dur.sum() / 7200))
    r = pd.concat(parts, ignore_index=True)
    lams = {}
    for kind in ("5v5", "pp"):
        lams[kind], curve = choose_lambda(r[r["kind"] == kind])
        print("lambda", kind, lams[kind], {k: round(v - min(curve.values()), 1) for k, v in curve.items()})

    # per skater-game ice time by state, and finishing
    toi = {}
    for kind in ("5v5", "pp"):
        x = r[r["kind"] == kind][["game_id", "season", "dur", "att"]].explode("att")
        toi[kind] = x.groupby(["season", "att"])["dur"].sum()
    sk = bx[(bx["group"] != "goalies") & (bx["toi_s"] > 0)]
    tot = sk.groupby(["season", "player_id"]).agg(toi=("toi_s", "sum"), gp=("game_id", "nunique"), group=("group", "last"))
    fin = sx.assign(d=sx["goal"] - sx["xg"]).groupby(["season", "shooter_id"])["d"].sum()

    out = []
    for season in [2022, 2023, 2024, 2025, 2026]:
        ws = {season - 1: 1.0, season - 2: 0.5}
        d = r[r["season"].isin(ws)]
        five, pp = rapm(d[d["kind"] == "5v5"], ws, lams["5v5"]), rapm(d[d["kind"] == "pp"], ws, lams["pp"])
        v = tot[tot.index.get_level_values("season").isin(ws)].reset_index()
        v["w"] = v["season"].map(ws)
        for pid, rows in v.groupby("player_id"):
            keys = [(int(s), pid) for s in rows["season"]]
            t = float((rows["toi"] * rows["w"]).sum())
            gpw = float((rows["gp"] * rows["w"]).sum())
            out.append(dict(season=season, player_id=int(pid), pos="D" if rows["group"].iloc[-1] == "defense" else "F", gp=int(rows["gp"].sum()),
                            toi=t / gpw, sh5=float(sum(toi["5v5"].get(k, 0.0) * ws[k[0]] for k in keys)) / t,
                            shpp=float(sum(toi["pp"].get(k, 0.0) * ws[k[0]] for k in keys)) / t,
                            off5=float(five.get(pid, (0, 0))[0]), def5=float(five.get(pid, (0, 0))[1]), offpp=float(pp.get(pid, (0, 0))[0]),
                            fin=float(sum(fin.get(k, 0.0) * ws[k[0]] for k in keys)) / (gpw + FIN_PRIOR_GAMES)))
    v = pd.DataFrame(out)
    # per game at the skater's own vintage minutes, then replacement by position (skaters with <= 20 games in the vintage, minutes weighted)
    v["off"] = v["off5"] * v["toi"] * v["sh5"] / 3600 + v["offpp"] * v["toi"] * v["shpp"] / 3600 + v["fin"]
    v["dfn"] = -v["def5"] * v["toi"] * v["sh5"] / 3600
    reps = []
    for (season, pos), d in v[v["gp"] <= REPL_MAX_GP].groupby(["season", "pos"]):
        w = d["toi"] * d["gp"]
        reps.append(dict(season=season, pos=pos, rep_off=float(np.average(d["off"], weights=w)), rep_dfn=float(np.average(d["dfn"], weights=w))))
    v = v.merge(pd.DataFrame(reps), on=["season", "pos"])
    names = pd.concat([pd.read_parquet(Path(store) / f"rosters_{s}.parquet", columns=["player_id", "first", "last"])
                       for s in HISTORY + [2026] if (Path(store) / f"rosters_{s}.parquet").exists()]).drop_duplicates("player_id", keep="last")
    v = v.merge(names.assign(name=names["first"] + " " + names["last"])[["player_id", "name"]], on="player_id", how="left")
    v = v.round(6).sort_values(["season", "player_id"])
    v.to_csv(safe_out(HERE / "values.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})
    print(pd.DataFrame(reps).round(3).to_string(index=False))
    top = v[(v["season"] == 2026)].assign(value=lambda d: d["off"] - d["rep_off"] + d["dfn"] - d["rep_dfn"],
                                          o=lambda d: d["off"] - d["rep_off"], de=lambda d: d["dfn"] - d["rep_dfn"])
    cols = ["name", "pos", "gp", "toi", "o", "de", "value"]
    print("TOP 20 (2026-27 vintage)\n" + top.nlargest(20, "value")[cols].round(3).to_string(index=False))
    print("TOP 10 D\n" + top[top["pos"] == "D"].nlargest(10, "value")[cols].round(3).to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
