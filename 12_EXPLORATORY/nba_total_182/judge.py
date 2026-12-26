"""W182.7: the one look at the judged seasons. Rule: SPEC.md.

Usage: judge.py <NBA_EVENTS> <Wave 181 cache dir> <totals_ruler.csv.gz>
Writes JUDGE.json and pred.csv.gz (one row per game)."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

import model as M
from data import ROOT, load, rd, safe_out
from lineup import Effects, deltas
from minutes import oracle, players
from prediction_market_bot.nba_engine.crew_archive import norm_name
from prediction_market_bot.quant.inference import cluster_bootstrap
from walk import rmse, run, totals

HERE = Path(__file__).resolve().parent
JUDGED = [2023, 2024, 2025]
ALL = JUDGED + [2026]


def report_shares(g, cache, root):
    who = pickle.loads((Path(cache) / "minutes.pkl").read_bytes())["who"]
    pb = rd(root, "player_box", ["game_id", "team_tricode", "person_id", "first_name", "family_name"])
    pb["name"] = [norm_name(f"{a} {b}") for a, b in zip(pb.first_name, pb.family_name)]
    by_team = {(s, t, n): str(p) for s, t, n, p in zip(pb.season, pb.team_tricode, pb["name"], pb.person_id)}
    anywhere = {n: str(p) for n, p in zip(pb["name"], pb.person_id)}
    share, lost = {}, [0.0, 0.0]
    for r in g[g.season.isin(ALL)].itertuples():
        v = who.get((r.game_id.lstrip("0"), r.team_tricode, 240))
        if not v:
            continue
        out = {}
        for name, p in v["players"].items():
            if p["share"] <= 0:
                continue
            pid = by_team.get((r.season, r.team_tricode, name)) or anywhere.get(name)
            lost[1] += p["share"]
            if pid is None:
                lost[0] += p["share"]
            else:
                out[pid] = p["share"]
        s = sum(out.values())
        if s > 0:
            share[(r.game_id, r.team_tricode)] = {k: x / s for k, x in out.items()}
    return share, lost[0] / max(lost[1], 1e-9)


def main(root, cache, ruler):
    g = load(root)
    played = players(root)
    eff = Effects(root, g)
    dev_share, _ = oracle(g, played)
    md = M.features(g, deltas(g, eff, dev_share, played))
    rd_ = run(g, M.DEV, **M.BASE)
    coef_all = M.fit(rd_, md, md.season.isin(M.DEV).values)
    share, lost = report_shares(g, cache, root)
    m = M.features(g, deltas(g, eff, share, played))
    base = run(g, ALL, **M.BASE)
    coef = {s: coef_all for s in range(2017, 2027)}
    pilot = totals(g, run(g, ALL))
    versions = {"pilot": pilot,
                "level": M.predict(g, base),
                "full": M.predict(g, M.adjust(base, m, coef, ("who",)))}
    x = versions["full"][["game_id", "season", "date", "y", "ps", "ot", "eff", "pa", "st"]].copy()
    for k, v in versions.items():
        x = x.merge(v[["game_id", "T"]].rename(columns={"T": k}), on="game_id")
    x = x.merge(totals(g, M.adjust(base, m, coef, ("who",)))[["game_id", "pa", "eff"]]
                .rename(columns={"pa": "pa_", "eff": "eff_"}), on="game_id")
    s = pd.read_csv(HERE.parent / "nba_joined_run" / "season_table.csv.gz", dtype={"game_id": str})
    s["game_id"] = s.game_id.str.split(".").str[0].str.zfill(10)
    f = pd.read_csv(HERE.parent / "nba_team_form" / "shift.csv.gz", dtype={"game_id": str})
    f["game_id"] = f.game_id.str.split(".").str[0].str.zfill(10)
    s = s[["game_id", "eng_total"]].merge(f[["game_id", "shift_total"]], on="game_id", how="left")
    s["ship"] = s.eng_total + 1.005 * s.shift_total.fillna(0)
    x = x.merge(s[["game_id", "ship"]], on="game_id")
    weights = {}
    for name in ("pilot", "full"):
        x[name + "_blend"] = np.nan
        for z in ALL:
            tr = x[x.season.isin(JUDGED) & (x.season != z)]
            a = (tr[name] - tr.ship).values
            w = float(a @ (tr.y - tr.ship).values / (a @ a))
            weights[f"{name} {z}"] = round(w, 3)
            k = x.season == z
            x.loc[k, name + "_blend"] = x.ship[k] + w * (x[name][k] - x.ship[k])
    cols = ["ship", "pilot", "pilot_blend", "level", "full", "full_blend"]
    out = dict(weights=weights, share_of_minutes_unmatched=round(lost, 4), looks={}, rmse={}, lean_pred_minus_actual={})
    sel = dict(judged=x.season.isin(JUDGED), beside_2026=x.season == 2026,
               judged_from_feb=x.season.isin(JUDGED) & x.date.dt.month.isin([2, 3, 4, 5, 6]))
    for lab, k in sel.items():
        q = x[k]
        out["rmse"][lab] = dict(n=len(q), **{c: round(rmse(q.y - q[c]), 3) for c in cols})
        for new, old in (("full_blend", "pilot_blend"), ("full_blend", "ship"), ("full", "ship"), ("full", "pilot"),
                         ("level", "pilot"), ("full", "level")):
            d = ((q.y - q[new]) ** 2 - (q.y - q[old]) ** 2).values
            by = {k2: list(v) for k2, v in pd.Series(d).groupby(q.date.dt.strftime("%Y-%m-%d").values)}
            out["looks"][f"{lab}: {new} vs {old}"] = [round(float(v), 2) for v in cluster_bootstrap(by)]
    for z in ALL:
        q = x[x.season == z]
        out["lean_pred_minus_actual"][z] = {c: round(float((q[c] - q.y).mean()), 2) for c in cols}

    # misses split, before (pilot) and after (full)
    q = x[x.season.isin(JUDGED) & (x.st.astype(str) == "2")]
    split = {}
    for lab, T, pa, ef in (("before", "pilot", "pa", "eff"), ("after", "full", "pa_", "eff_")):
        if lab == "before":
            p = pilot.set_index("game_id")
            pa_v, ef_v = q.game_id.map(p.pa), q.game_id.map(p.eff)
        else:
            pa_v, ef_v = q[pa], q[ef]
        miss = q.y - q[T]
        poss = 2 * (q.ps - pa_v) * ef_v / 100
        rest = miss - poss
        v = float((miss ** 2).mean())
        split[lab] = dict(rmse=round(rmse(miss), 3), lean_actual_minus_pred=round(float(miss.mean()), 2),
                          possessions=round(float((poss ** 2).mean()) / v, 3), efficiency=round(float((rest ** 2).mean()) / v, 3),
                          cross=round(float(2 * (poss * rest).mean()) / v, 3),
                          overtime_lean=round(float(miss[q.ot > 0].mean()), 2), overtime_games=int((q.ot > 0).sum()),
                          lean_by_month={int(k): round(float(a), 2) for k, a in miss.groupby(q.date.dt.month).mean().items()})
    out["split"] = split
    x.to_csv(safe_out(HERE / "pred.csv.gz"), index=False, float_format="%.4f")
    r = pd.read_csv(ruler, dtype={"key": str})
    r["game_id"] = r.key.str.zfill(10)
    r = r.merge(x[["game_id"] + cols], on="game_id")
    r["month"] = r.date.str[:7]
    out["kalshi"] = {}
    for lab, q in [("all", r)] + list(r.groupby("month")):
        out["kalshi"][lab] = dict(n=len(q), points_from_kalshi={c: round(float((q[c] - q.kalshi_total).abs().mean()), 2) for c in cols},
                                  rmse={c: round(rmse(q.total - q[c]), 3) for c in cols + ["kalshi_total"]})
    safe_out(HERE / "JUDGE.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps(out, default=float))


if __name__ == "__main__":
    main(*sys.argv[1:4])
