"""W178.5 yardstick: one row per regular-season game 2022-23..2025-26 with today's engine's expectation (coefficients from the OTHER three seasons)
and what happened. Inputs: the NHL event store (arg 1). Outputs: yardstick.csv.gz, MONTHS.md. Run: PYTHONPATH=src python3 yardstick.py <store>."""
import json
import sys
from math import lgamma
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nhl_engine import frozen as F, inputs as I, model

HERE = Path(__file__).resolve().parent
SEASONS = [2022, 2023, 2024, 2025]
N = 21                                             # regulation goals grid 0..20 per side


def joint(lh, la, k, tie_odds):
    """Exact regulation score pmf of ``goals.simulate``: Poisson pair with a shared Gamma(k) factor, diagonal weighted by ``tie_odds``."""
    h = np.arange(N)[:, None]
    a = np.arange(N)[None, :]
    lg = np.array([lgamma(i + 1) for i in range(N)])
    if np.isfinite(k):
        lgk = np.array([lgamma(k + i) for i in range(2 * N)])
        p = np.exp(lgk[h + a] - lgamma(k) - lg[h] - lg[a] + k * np.log(k) + h * np.log(lh) + a * np.log(la) - (k + h + a) * np.log(k + lh + la))
    else:
        p = np.exp(-lh - la + h * np.log(lh) + a * np.log(la) - lg[h] - lg[a])
    p = p * np.where(h == a, tie_odds, 1.0)
    return p / p.sum()


def price(lh, la, k, p_ot, tie_odds):
    """(P home wins incl. OT/SO, pmf of the final total, expected final margin). A regulation tie adds exactly one goal."""
    p = joint(lh, la, k, tie_odds)
    h = np.arange(N)[:, None]
    a = np.arange(N)[None, :]
    tie = np.trace(p)
    p_home = p[h > a].sum() + p_ot * tie
    total = np.bincount((h + a + (h == a)).ravel(), weights=p.ravel(), minlength=2 * N)
    margin = (p * (h - a)).sum() + tie * (2 * p_ot - 1)
    return float(p_home), total, float(margin)


def frame(store):
    """The engine's own training frame (``frozen.fit_artifact`` without the fit)."""
    g, ev, bx = F.read_tables(store, [2021] + SEASONS)
    g = F.finished(g)
    ev = ev[ev["game_id"].isin(g["game_id"])]
    sx = I.xg_by_season(I.shots(ev), F.XG_FIRST)
    g = g[g["season"] >= F.XG_FIRST]
    sx = sx[sx["game_id"].isin(g["game_id"])]
    tg = I.team_game_table(g, sx, ev[ev["game_id"].isin(g["game_id"])])
    fr = I.game_features(tg, I.previous_starter_gsax(g, bx, sx))
    fr = fr.merge(g[["game_id", "game_type", "home_score", "away_score", "home", "away", "game_date_et"]], on="game_id", how="left")
    reg = tg[["game_id", "is_home", "reg_goals"]].pivot(index="game_id", columns="is_home", values="reg_goals")
    reg = reg.set_axis(["reg_h" if c else "reg_a" for c in reg.columns], axis=1)
    fr = fr.merge(reg.reset_index(), on="game_id", how="left")
    return fr[(fr["game_type"] == 2) & fr["reg_h"].notna() & fr["home_score"].notna()].reset_index(drop=True)


def fit_on(tr):
    return model.fit(tr, tr["reg_h"].to_numpy(), tr["reg_a"].to_numpy(), (tr["home_score"] > tr["away_score"]).to_numpy())


def main(store):
    fr = frame(store)
    # M10: the whole-sample fit must reproduce the frozen artifact before anything is built on this frame
    m = fit_on(fr)
    art = F.load_frozen().fit
    print("reproduce: max |coef - frozen| =", float(np.abs(m.coef - art.coef).max()), " k", m.k, art.k, " p_ot", m.p_home_ot, art.p_home_ot,
          " tie", m.tie_odds, art.tie_odds, " games", len(fr))
    rows = []
    for t in SEASONS:
        o = fit_on(fr[fr["season"] != t])
        te = fr[fr["season"] == t]
        lh, la = o.rates(te)
        for r, x, y in zip(te.to_dict("records"), lh, la):
            rows.append(dict(game_id=int(r["game_id"]), season=t, date=str(r["game_date_et"])[:10], home=r["home"], away=r["away"],
                             lam_h=round(float(x), 5), lam_a=round(float(y), 5), k=round(float(o.k), 5), p_ot=round(o.p_home_ot, 5),
                             tie_odds=round(o.tie_odds, 5), reg_h=int(r["reg_h"]), reg_a=int(r["reg_a"]),
                             final_h=int(r["home_score"]), final_a=int(r["away_score"])))
    y = pd.DataFrame(rows).sort_values(["date", "game_id"])
    y.to_csv(safe_out(HERE / "yardstick.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})
    months(y)


def months(y):
    pr = [price(r.lam_h, r.lam_a, r.k, r.p_ot, r.tie_odds) for r in y.itertuples()]
    hw = (y.final_h > y.final_a).to_numpy()
    p = np.array([x[0] for x in pr])
    tot = (y.final_h + y.final_a).to_numpy()
    y = y.assign(ll=-np.log(np.where(hw, p, 1 - p)), ll_flat=-np.log(np.where(hw, hw.mean(), 1 - hw.mean())),
                 pred_total=[float((np.arange(len(x[1])) * x[1]).sum()) for x in pr], total=tot,
                 margin_err=(y.final_h - y.final_a).to_numpy() - np.array([x[2] for x in pr]), month=y.date.str[5:7].astype(int))
    y["part"] = np.where((y.month.isin([3]) & (y.date.str[8:10].astype(int) >= 8)) | (y.month == 4), "after deadline", "before")
    out = ["# W178.5: today's engine by month, 2022-23 to 2025-26 (coefficients from other seasons)", "",
           "`gain` = winner log loss of a flat home-win rate minus the engine's (bigger = the engine knows more). Total bias = actual minus predicted goals.", "",
           "| month | games | winner log loss | gain over flat | total: predicted | actual | bias | total abs err | margin abs err |", "|---|---|---|---|---|---|---|---|---|"]

    def line(name, d):
        return (f"| {name} | {len(d)} | {d.ll.mean():.4f} | {d.ll_flat.mean() - d.ll.mean():+.4f} | {d.pred_total.mean():.2f} | {d.total.mean():.2f} | "
                f"{d.total.mean() - d.pred_total.mean():+.2f} | {(d.total - d.pred_total).abs().mean():.2f} | {d.margin_err.abs().mean():.2f} |")

    for mm, name in zip((10, 11, 12, 1, 2, 3, 4), ("Oct", "Nov", "Dec", "Jan", "Feb", "Mar", "Apr")):
        out.append(line(name, y[y.month == mm]))
    for name, d in y.groupby("part", sort=False):
        out.append(line(name, d))
    for s, d in y.groupby("season"):
        out.append(line(f"season {s}-{(s + 1) % 100}", d))
    out.append(line("all", y))
    safe_out(HERE / "MONTHS.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main(sys.argv[1])
