"""W181.1 step 1b, judged once: the morning price with no injury report, new against today's fallback, 2022-23 to 2024-25.

old  = live ratings base + v4 matchup shifts (what box_sources builds when _who_plays returns None)
new  = old + lineup factors with nobody ruled out + form, stakes and back-to-back at the committed weights
Each season is priced with engine coefficients fitted on the other seasons (nba_joined_run/season_table.py). The season weights
(season_shift_weights.json) were fitted on these seasons, so the comparison leans toward new by that much; printed with and without them.
Usage: python3 12_EXPLORATORY/nba_181/morning.py <NBA_EVENTS root>"""
import json
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "nba_joined_run"))
sys.path.insert(0, str(HERE.parent / "nba_180"))
from engine_vs_kalshi import R  # noqa: E402
import team as T  # noqa: E402

UNREPORTED = 0.76653            # who_plays prior["rates"]["Unreported"]
CACHE = HERE / "cache"


def prices(root: Path) -> pd.DataFrame:
    load = lambda n: pickle.loads((CACHE / n).read_bytes())  # noqa: E731
    b, F, H = load("build.pkl"), load("factors.pkl")[0], load("honest.pkl")
    F = F[F.season >= 2023].dropna(subset=R.SV.COLS)
    tg = R.SA.load(root / "raw")
    tg = tg[tg["season_type"] == "regular-season"]
    gt, gtr, _ = R.fold(F, tg)
    fr4 = load("v4frame.pkl")
    fr4.index = fr4.index.astype(str)
    x4, xh = R.as_x(fr4, list(R.V4.NAMES)), R.as_x(H, R.SV.COLS)
    rows = []
    for s in (2023, 2024, 2025, 2026):
        tr, te = gtr[gtr.season != s], gt if s == 2026 else gtr[gtr.season == s]
        full, c = R.SV.train_variant(tr, F, R.SV.VARIANTS["v3_all"])
        p4, c4 = R.VP.v4_params(fr4[(fr4.season <= 2025) & (fr4.season != s)])
        p = R.V.V2Params(**{**full.__dict__, "shift_margin": {**full.shift_margin, **p4.shift_margin},
                            "shift_total": {**full.shift_total, **p4.shift_total}})
        cen = R.V3.Centers({**c.mean, **c4.mean})
        for gid, r in te.iterrows():
            g = str(gid)
            base = (r["mu_poss"] * r["ppp_h"] / 100.0, r["mu_poss"] * r["ppp_a"] / 100.0)
            a, h = x4.get(g, {}), xh.get(g, {})
            blind = {**a, "d_exp_missing": 0.0, "s_exp_missing": 2 * (1 - UNREPORTED),
                     **{k: h[k] for k in ("d_lineup_net", "s_lineup_net") if k in h}}
            rows.append(dict(game_id=g, season=s, old=R.V3.game_means(p, cen, *base, a)[0], blind=R.V3.game_means(p, cen, *base, blind)[0],
                             informed=R.V3.game_means(p, cen, *base, {**a, **h})[0], margin=float(r.home_pts - r.away_pts)))
    return pd.DataFrame(rows)


def main(root: str) -> None:
    d = prices(Path(root))
    t = T.table()
    t["game_id"] = t.game_id.astype(str)
    d["game_id"] = d.game_id.astype(str)
    n = len(d)
    d = d.merge(t[["game_id", "date", "form", "stakes", "home_b2b", "away_b2b", "eng_margin"]], on="game_id")
    assert len(d) == n, (n, len(d))
    print("rebuild check: max |informed - season_table eng_margin| =", round(float((d.informed - d.eng_margin).abs().max()), 3))
    pieces = sum(T.SHIPPED[k] * d[k] for k in T.BASE)
    d["new"] = d.blind + pieces
    out = {}
    for label, m in (("2022-23..2024-25 (judge)", d.season < 2026), ("same, from 1 Feb", (d.season < 2026) & (pd.to_datetime(d.date).dt.month.isin([2, 3, 4]))),
                     ("2025-26 (beside)", d.season == 2026)):
        g = d[m]
        se = {k: (g[k] - g.margin) ** 2 for k in ("old", "blind", "new", "informed")}
        se["old+pieces"] = (g.old + pieces[m] - g.margin) ** 2
        row = dict(games=len(g), rmse={k: round(float(np.sqrt(v.mean())), 3) for k, v in se.items()})
        for a, b in (("new", "old"), ("blind", "old"), ("new", "blind")):
            dist = T.by_date(g.date, (se[a] - se[b]).to_numpy())
            x = se[a] - se[b]
            row[f"{a} - {b}"] = [round(float(v), 3) for v in (x.mean(), *np.quantile(dist, [0.025, 0.975]))]   # squared points, 95% by date
        out[label] = row
        print(label, json.dumps(row))
    T.safe_out(HERE / "MORNING.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
