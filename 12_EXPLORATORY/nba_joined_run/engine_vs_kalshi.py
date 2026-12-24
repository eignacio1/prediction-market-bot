"""SW-12, the Wave 177 joined run: the engine that knows who plays, priced at Kalshi's own strikes on 2025-26, beside the market.

Usage (from this folder): PYTHONPATH=../../src:../../scripts:../.. python3 engine_vs_kalshi.py <NBA_EVENTS root> <reproduce.py cache>
Prices: ``reason_score/oof_scores.csv.gz`` (two-sided quotes, last month-out-of-sample window Dec to Jun). Engine: W177.1's fold,
fitted before the season. Descriptive; the season has been read before. T3 (an hour before tip) unless said."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nba_who_plays"))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import reproduce as R  # noqa: E402
from run_w93_1 import load_inj  # noqa: E402
from prediction_market_bot.quant.money import fee_rate  # noqa: E402


def engine(root, cache):
    b = pickle.loads((cache / "build.pkl").read_bytes())
    F, rates, _r, names = pickle.loads((cache / "factors.pkl").read_bytes())
    F = F[F.season >= 2023].dropna(subset=R.SV.COLS)
    tg = R.SA.load(root / "raw")
    tg = tg[tg["season_type"] == "regular-season"]
    gt, gtr, _ = R.fold(F, tg)
    full, c_full = R.SV.train_variant(gtr, F, R.SV.VARIANTS["v3_all"])
    ports, _c, _p = R.port_frames(b, names, rates, load_inj(), set(gt.index.astype(str)), pickle.loads((cache / "ratings.pkl").read_bytes()))
    fr4 = pickle.loads((cache / "v4frame.pkl").read_bytes())
    fr4.index = fr4.index.astype(str)
    p4, c4 = R.VP.v4_params(fr4[fr4.season <= R.T - 1])
    p = R.V.V2Params(**{**full.__dict__, "shift_margin": {**full.shift_margin, **p4.shift_margin}, "shift_total": {**full.shift_total, **p4.shift_total}})
    cen = R.V3.Centers({**c_full.mean, **c4.mean})
    x4, xp = R.as_x(fr4, list(R.V4.NAMES)), R.as_x(ports["R3_port"], R.SV.COLS)
    club = R.codes(b["sch"])
    out = {}
    for gid, r in gt.iterrows():
        g = str(gid)
        meta, row = b["gm"].loc[g], b["sid"].loc[g]
        h, a = club[str(row.home_team_id)], club[str(row.away_team_id)]
        base = (r["mu_poss"] * r["ppp_h"] / 100.0, r["mu_poss"] * r["ppp_a"] / 100.0)
        out[meta.day.strftime("%y%b%d").upper() + a + h] = dict(home=h, away=a, hs=float(r.home_pts), aws=float(r.away_pts), out=xp.get(g, {}),
            today=R.V3.game_means(p, cen, *base, x4.get(g, {})), who=R.V3.game_means(p, cen, *base, {**x4.get(g, {}), **xp.get(g, {})}))
    return p, out


def prob(p, g, which, fam, yes, strike):
    m, t = g[which]
    m = m if yes in (g["home"], "") or pd.isna(yes) else -m
    f = {"winner": "ml", "teamtotal": "team_total"}.get(fam, fam)
    return float(R.V.calibrated(p, f, R.V.raw_prob(p, f, m, t, 1 if f == "ml" else int(np.ceil(strike)))))


def boot(d, col, n=2000, seed=20261224):
    v = d.groupby("date")[col].agg(["sum", "count"]).to_numpy(float)
    rng = np.random.default_rng(seed)
    i = rng.integers(0, len(v), (n, len(v)))
    s = v[i].sum(1)
    q = s[:, 0] / s[:, 1]
    return [round(float(d[col].mean()), 5), round(float(np.quantile(q, .05)), 5), round(float(np.quantile(q, .95)), 5)]


def main(root, cache):
    p, games = engine(Path(root), Path(cache))
    d = pd.read_csv(HERE.parent / "reason_score" / "oof_scores.csv.gz")
    d = d[d.game.isin(games)].copy()
    for w in ("today", "who"):
        d["p_" + w] = [prob(p, games[g], w, f, y, s) for g, f, y, s in zip(d.game, d.family, d.yes, d.strike)]
    d["mid"] = (d.bid + d.ask) / 2
    d["mkt"] = (d.mid - d.y) ** 2
    lines = {}
    for band in ("T3", "H2", "T2", "T1"):
        for fam in ("winner", "spread", "total", "teamtotal"):
            e = d[(d.family == fam) & (d.band == band)].copy()
            if e.empty:
                continue
            r = {"rows": len(e), "games": int(e.game.nunique())}
            for w in ("today", "who"):
                e["x"] = (e["p_" + w] - e.y) ** 2 - e.mkt
                r[w + "_minus_kalshi"] = boot(e, "x")
                gap = e["p_" + w] - e.mid
                yes = gap > 0
                cost = np.where(yes, e.ask, 1 - e.bid)
                win = np.where(yes, e.y, 1 - e.y)
                e["net"] = 100 * (win - cost - np.array([fee_rate(t.split("-")[0], float(c)) for t, c in zip(e.ticker, cost)]))
                for lo in (0.0, 0.05, 0.10):
                    k = e[gap.abs() >= lo]
                    r[f"{w}_net_c_gap{int(lo * 100)}"] = [len(k)] + (boot(k, "net") if len(k) > 30 else [])
            # does the engine add anything to the price? slope of the outcome on the engine-price gap, price as offset
            g = e.p_who - e.mid
            r["who_gap_slope"] = round(float((g * (e.y - e.mid)).sum() / (g * g).sum()), 3)
            r["change_slope"] = round(float(((e.p_who - e.p_today) * (e.y - e.mid)).sum() / ((e.p_who - e.p_today) ** 2).sum()), 3)
            lines[f"{band} {fam}"] = r
    safe_out(HERE / "engine_vs_kalshi.json").write_text(json.dumps(lines, indent=1))
    d.to_pickle(safe_out(HERE / "_rows.pkl"))
    safe_out(HERE / "_games.pkl").write_bytes(pickle.dumps(games))
    for k, v in lines.items():
        print(k, v)


if __name__ == "__main__":
    main(*sys.argv[1:3])
