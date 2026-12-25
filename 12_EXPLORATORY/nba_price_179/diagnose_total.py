"""W179.1 step 2: where the server's total leaves the table's. Swap one input at a time on parity.py's 100 games.
Usage: PYTHONPATH=src:scripts python3 diagnose_total.py <NBA_EVENTS root holding raw/> <cache with build,factors,honest,v4frame .pkl>"""
from __future__ import annotations

import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
for d in ("nba_season_shifts", "nba_joined_run"):
    sys.path.insert(0, str(HERE.parent / d))
import parity as P  # noqa: E402
import season_table as ST  # noqa: E402

R, L, V4, L3, B = ST.R, P.L, P.V4, P.L3, P.B


def main(root: str, cache: str) -> None:
    cache = Path(cache)
    F = pickle.loads((cache / "factors.pkl").read_bytes())[0]
    F = F[F.season >= 2023].dropna(subset=R.SV.COLS)
    H = pickle.loads((cache / "honest.pkl").read_bytes())
    H.index = H.index.astype(str).str.lstrip("0")
    fr4 = pickle.loads((cache / "v4frame.pkl").read_bytes())
    fr4.index = fr4.index.astype(str).str.lstrip("0")
    raw = Path(root) / "raw"
    tg = R.SA.load(raw)
    tg = tg[tg["season_type"] == "regular-season"]
    gt, gtr, _ = R.fold(F, tg)
    gt.index = gt.index.astype(str).str.lstrip("0")
    tr = gtr[gtr.season != 2026]
    full, c = R.SV.train_variant(tr, F, R.SV.VARIANTS["v3_all"])
    p4, c4 = R.VP.v4_params(fr4[fr4.season <= 2025])
    tp = R.V.V2Params(**{**full.__dict__, "shift_margin": {**full.shift_margin, **p4.shift_margin}, "shift_total": {**full.shift_total, **p4.shift_total}})
    tc = R.V3.Centers({**c.mean, **c4.mean})
    x4, xh = R.as_x(fr4, list(R.V4.NAMES)), R.as_x(H, R.SV.COLS)
    art = L3.load_frozen(L3.FROZEN)
    sp, sc = V4.build_model(art, V4.load_frozen(L3.V4_FROZEN, art))
    stg = V4.game_stats(L.load_history(str(raw)))
    stg = stg[stg["season_type"] == "regular-season"]
    lg, ids = V4.league_ref(stg, 2026), L.abbr_id_map(str(raw))
    table = pd.read_csv(ST.HERE / "season_table.csv.gz", dtype={"game_id": str})
    pick = table[table.season == 2026].sample(P.N, random_state=P.SEED).sort_values(["date", "game_id"])
    rows = []
    for r in pick.itertuples():
        g = r.game_id.lstrip("0")
        row = gt.loc[g]
        cut = pd.Timestamp(f"{r.date}T07:05:00Z")
        h, a = ids[r.home], ids[r.away]
        gm = L.game_means(L.team_rating(stg, h, 2026, cut), L.team_rating(stg, a, 2026, cut))
        sx = V4.matchup_x(V4.profile_asof(stg, h, 2026, cut), V4.profile_asof(stg, a, 2026, cut), lg)
        tb = (row["mu_poss"] * row["ppp_h"] / 100.0, row["mu_poss"] * row["ppp_a"] / 100.0)
        sb = (gm["mu_poss"] * gm["ppp_h"] / 100.0, gm["mu_poss"] * gm["ppp_a"] / 100.0)
        tx = {**x4.get(g, {}), **xh.get(g, {})}
        out = {k: float(v) for k, v in H.loc[g].items() if k in sp.shift_margin or k in sp.shift_total} if g in H.index else {}
        fx = {**sx, **out}
        inp = {"params": (tp, sp), "centers": (tc, sc), "base": (tb, sb), "factors": (tx, fx)}

        def price(*swap):
            v = {k: x[1 if k in swap else 0] for k, x in inp.items()}
            return R.V3.game_means(v["params"], v["centers"], *v["base"], v["factors"])

        rec = {"table": price(), "server": B.team_means(B.MeansModel(sp, sc, None), B.MeansInput({**gm, **fx}, {}, "no_pam_artifact"))[:2],
               "all_swapped": price(*inp), **{k: price(k) for k in inp}}
        out_row = {}
        for k, (m, t) in rec.items():
            out_row[k + "_m"], out_row[k + "_t"] = m - r.eng_margin, t - r.eng_total
        rows.append(out_row)
    d = pd.DataFrame(rows)
    print(pd.DataFrame({"mean": d.mean(), "mad": d.abs().mean(), "max": d.abs().max()}).round(3).to_string())
    # the recipe moved one season on (train 2024-2026, v4 through 2026): is it the frozen artifact?
    allg = pd.concat([gtr[gtr.season.isin([2024, 2025])], gt])
    nxt, nc = R.SV.train_variant(allg, F, R.SV.VARIANTS["v3_all"])
    n4, n4c = R.VP.v4_params(fr4[fr4.season <= 2026])
    for k in ("hca", "tbias", "sd_margin", "sd_total"):
        print("recipe_2027", k, round(getattr(nxt, k), 4), "frozen", round(getattr(sp, k), 4))
    for n in ("shift_margin", "shift_total"):
        rec = {**getattr(nxt, n), **getattr(n4, n)}
        print("recipe_2027", n, "max |recipe - frozen|", max(abs(rec[k] - getattr(sp, n)[k]) for k in rec))
    cc = {**nc.mean, **n4c.mean}
    np27 = R.V.V2Params(**{**nxt.__dict__, "shift_margin": {**nxt.shift_margin, **n4.shift_margin}, "shift_total": {**nxt.shift_total, **n4.shift_total}})
    nc27 = R.V3.Centers(cc)
    for n in ("shift_total", "shift_margin"):
        a, z = getattr(np27, n), getattr(sp, n)
        print("2027", n, {k: (round(a.get(k, np.nan), 3), round(z.get(k, np.nan), 3)) for k in sorted(set(a) | set(z))})
    dm, dt, parts = [], [], {"params": [], "centers": []}
    for g in gt.index:
        row = gt.loc[g]
        base = (row["mu_poss"] * row["ppp_h"] / 100.0, row["mu_poss"] * row["ppp_a"] / 100.0)
        x = {**x4.get(g, {}), **xh.get(g, {})}
        m1, t1 = R.V3.game_means(np27, nc27, *base, x)
        m2, t2 = R.V3.game_means(sp, sc, *base, x)
        dm.append(m2 - m1)
        dt.append(t2 - t1)
    for tag, v in (("margin", np.array(dm)), ("total", np.array(dt))):
        print("frozen minus recipe_2027, all", len(v), "games of 2025-26:", tag, "mean", round(v.mean(), 3), "mad", round(np.abs(v).mean(), 3), "max", round(np.abs(v).max(), 3))

if __name__ == "__main__":
    main(*sys.argv[1:3])
