"""SW-12: the shared yardstick for Wave 178. One row per regular-season game, 2022-23 to 2025-26: what the engine expected, what happened.

Engine: W177.1's stack (v3 player factors without look-ahead + v4 matchup shifts). Each season is priced with coefficients fitted on the
OTHER seasons; 2025-26 with 2022-23 to 2024-25 only. Kalshi's margin (2025-26, an hour before tip) is the winner mid turned into points (sd 13.5)."""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from engine_vs_kalshi import R, safe_out  # noqa: E402


def main(root, cache):
    root, cache = Path(root), Path(cache)
    b = pickle.loads((cache / "build.pkl").read_bytes())
    F = pickle.loads((cache / "factors.pkl").read_bytes())[0]
    F = F[F.season >= 2023].dropna(subset=R.SV.COLS)
    H = pickle.loads((cache / "honest.pkl").read_bytes())
    tg = R.SA.load(root / "raw")
    tg = tg[tg["season_type"] == "regular-season"]
    gt, gtr, _ = R.fold(F, tg)
    fr4 = pickle.loads((cache / "v4frame.pkl").read_bytes())
    fr4.index = fr4.index.astype(str)
    x4, xh = R.as_x(fr4, list(R.V4.NAMES)), R.as_x(H, R.SV.COLS)
    club, rows = R.codes(b["sch"]), []
    for s in (2023, 2024, 2025, 2026):
        tr = gtr[gtr.season != s]
        te = gt if s == 2026 else gtr[gtr.season == s]
        full, c = R.SV.train_variant(tr, F, R.SV.VARIANTS["v3_all"])
        p4, c4 = R.VP.v4_params(fr4[(fr4.season <= 2025) & (fr4.season != s)])
        p = R.V.V2Params(**{**full.__dict__, "shift_margin": {**full.shift_margin, **p4.shift_margin}, "shift_total": {**full.shift_total, **p4.shift_total}})
        cen = R.V3.Centers({**c.mean, **c4.mean})
        for gid, r in te.iterrows():
            g = str(gid)
            meta, sid = b["gm"].loc[g], b["sid"].loc[g]
            base = (r["mu_poss"] * r["ppp_h"] / 100.0, r["mu_poss"] * r["ppp_a"] / 100.0)
            m, t = R.V3.game_means(p, cen, *base, {**x4.get(g, {}), **xh.get(g, {})})
            rows.append(dict(game_id=g, season=s, date=meta.day.isoformat(), home=club[str(sid.home_team_id)], away=club[str(sid.away_team_id)],
                             eng_margin=round(m, 3), eng_total=round(t, 3), margin=int(r.home_pts - r.away_pts), total=int(r.home_pts + r.away_pts)))
    d = pd.DataFrame(rows).sort_values(["date", "game_id"])
    j = pd.read_csv(HERE.parent / "reason_score" / "oof_scores.csv.gz")
    j["mid"] = (j.bid + j.ask) / 2
    w = j[(j.family == "winner") & (j.band == "T3")]
    from scipy.stats import norm
    mid = {k: (m if y == k[-3:] else 1 - m) for k, y, m in zip(w.game, w.yes, w.mid)}
    ev = pd.to_datetime(d.date).dt.strftime("%y%b%d").str.upper() + d.away + d.home
    d["kalshi_margin"] = [round(float(norm.ppf(mid[e])) * 13.5, 2) if e in mid else np.nan for e in ev]
    d.to_csv(safe_out(HERE / "season_table.csv.gz"), index=False, compression={"method": "gzip", "mtime": 0})
    print(d.groupby("season").agg(n=("margin", "size"), k=("kalshi_margin", "count")).T)


if __name__ == "__main__":
    main(*sys.argv[1:3])
