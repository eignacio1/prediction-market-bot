"""W187.2 step 4: the margin three ways, same games, walk forward. A no starters-out term; B today's four unit sizes with the
list filled; C one size x the difference in listed regular starters, REPLACING B. Sizes come from earlier seasons only.
  PYTHONPATH=src python3.11 -B 12_EXPLORATORY/nfl_out_187/margins.py <pbp_dir>   (180.2's nflverse files, read only)"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for p in (ROOT / "src", HERE.parent / "nfl_rating_180", HERE.parent / "nfl_passer_181", HERE.parent):
    sys.path.append(str(p))
import common as C  # noqa: E402
import picks as P  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.nfl_engine import passer as PQ  # noqa: E402
from prediction_market_bot.nfl_engine import who_is_out as W  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

B = C.B
B.PREP = HERE / "_cache" / "prep.pkl"
B.SEAL = "2027-01-01"           # through week 16 of 2026; the 180.2 cut (before 2026-11-01) is reported beside it
SEASONS = tuple(range(2017, 2027))
UNITS = list(B.GR.UNITS_OWN) + list(B.GR.UNITS_OPP)
SIGN = {"OL": -1, "SK": -1, "DL": 1, "BK": 1, "CB": 1}


def the_list(d: Path) -> dict:
    """{(season, week, team): men} from the block's own builder, with the reserve rows and without."""
    raw = HERE / "_raw"
    cat = lambda pre, root: [r for y in range(2016, 2027) if (root / f"{pre}_{y}.csv").exists() for r in W.read_csv(root / f"{pre}_{y}.csv")]
    rows = W.build(cat("injuries", raw), cat("snap_counts", raw), W.read_csv(raw / "players.csv"), cat("roster_weekly", raw),
                   W.read_csv(raw / "games.csv"), SEASONS, datetime.now(timezone.utc))
    out: dict = {}
    for r in rows:
        if r["status"] not in W.MARKERS:
            out.setdefault((int(r["season"]), int(r["week"]), r["team"]), []).append(r)
    return out


def rows_for(data, prm, coef, p_q, men) -> pd.DataFrame:
    dates = pd.read_csv(ROOT / "data" / "reference" / "nfl_qb_change_dates.csv")
    dates = dates[dates.verdict == "CONFIRMED"]
    dated = {(int(r.season), int(r.week), B.SS.code(r.team)): str(r.first_date) for r in dates.itertuples()}
    truth = pd.read_csv(ROOT / "12_EXPLORATORY" / "muse_qb_182" / "true_starters.csv")
    truth["team"] = truth.team.map(B.SS.code)
    true_id = {(r.game_id, r.team): r.id_true for r in truth.itertuples()}
    g = data.games[data.games.season.isin(SEASONS) & data.games.home_score.notna()]
    g = g[(g.season < 2026) | (g.week <= 16)]
    out = []
    for (season, week), wk in g.groupby(["season", "week"]):
        day = wk.day.min()
        st = data.state(season, day, prm, coef, data.passer_values(day, prm["prior_n"], prm["hl_q"]))
        for r in wk.itertuples():
            x = data.inputs(r, p_q)
            for side in ("home", "away"):                                   # a dated change, public before game day (186.1)
                team = getattr(r, f"{side}_team")
                first = dated.get((season, week, team), "nan")
                new = true_id.get((r.game_id, team))
                if first != "nan" and isinstance(new, str) and (r.day - pd.Timestamp(first)).days >= 1:
                    x[f"{side}_qb"] = new
            res = B.GR.rate(st, x)
            rec = {"game_id": r.game_id, "season": season, "week": week, "gameday": r.gameday, "close": r.spread_line,
                   "y": r.home_score - r.away_score, "yt": r.home_score + r.away_score,
                   "A": res["margin"] - res["terms"]["starters_out"]["margin"],
                   "At": res["total"] - res["terms"]["starters_out"]["total"]}
            for side, team in (("home", r.home_team), ("away", r.away_team)):
                m = men.get((season, week, W.code(team)), [])
                for tag, mm in (("", m), ("_inj", [z for z in m if z["status"] != "Reserve"])):
                    units = W.units(mm)
                    for u in UNITS:
                        rec[f"{side}{tag}_{u}"] = units.get(u, 0.0)
                    rec[f"{side}{tag}_n"] = sum(1 for z in mm if z["unit"] != "QB" and z["starter"] == 1 and z["status"] in W.SURE_OUT)
                    rec[f"{side}{tag}_q"] = sum(1 for z in mm if z["unit"] != "QB" and z["starter"] == 1 and z["status"] == "Questionable")
            out.append(rec)
        if week == 1:
            print(season, flush=True)
    return pd.DataFrame(out)


def design(x: pd.DataFrame, tag: str) -> tuple:
    """Home-points rows then away-points rows: own offence units, then the other side's defence units."""
    one = lambda s, o: x[[f"{s}{tag}_{u}" for u in B.GR.UNITS_OWN] + [f"{o}{tag}_{u}" for u in B.GR.UNITS_OPP]].to_numpy()
    return one("home", "away"), one("away", "home")


def unit_term(x: pd.DataFrame, coef: dict, tag: str) -> np.ndarray:
    h, a = design(x, tag)
    c = np.array([coef[u] for u in UNITS])
    return (h - a) @ c


def fit_units(x: pd.DataFrame, tag: str) -> dict:
    """180.2's own unit regression (fit_terms), on the games given; wrong sign = 0."""
    rm, rt = (x.y - x.A).to_numpy(), (x.yt - x.At).to_numpy()
    res = np.concatenate([(rt + rm) / 2.0, (rt - rm) / 2.0])
    h, a = design(x, tag)
    m = np.vstack([h, a])
    raw = np.linalg.lstsq(np.column_stack([np.ones(len(m)), m]), res, rcond=None)[0][1:]
    return {u: (float(v) if v * SIGN[u] > 0 else 0.0) for u, v in zip(UNITS, raw)}


def fit_count(x: pd.DataFrame, tag: str) -> float:
    d = (x[f"away{tag}_n"] - x[f"home{tag}_n"]).to_numpy(float)
    X = np.column_stack([np.ones(len(d)), d])
    return max(0.0, float(np.linalg.lstsq(X, (x.y - x.A).to_numpy(), rcond=None)[0][1]))


def paired(x: pd.DataFrame, a: str, b: str) -> dict:
    """Squared miss of a minus b, 90% resampled by season-week. Negative = a better."""
    diff = (x[a] - x.y) ** 2 - (x[b] - x.y) ** 2
    by = {f"{s}-{w}": list(v) for (s, w), v in diff.groupby([x.season, x.week])}
    mean, lo, hi = cluster_bootstrap(by, alpha=0.10)
    return {"a": a, "b": b, "games": len(x), "sq_diff": round(mean, 3), "lo90": round(lo, 3), "hi90": round(hi, 3)}


def main(d: Path) -> None:
    data, prm, coef, p_q = C.load(d)
    P.Named(data, PQ.Sources(d, data.games, B.SS.code))
    x = rows_for(data, prm, coef, p_q, the_list(d))
    sizes = {}
    cols = ["B", "C", "B_shipped", "B_inj", "C_inj"]
    for c in cols:
        x[c] = np.nan
    for y in range(2018, 2027):
        past, now = x[x.season < y], x.season == y
        u, u_inj = fit_units(past, ""), fit_units(past, "_inj")
        k, k_inj = fit_count(past, ""), fit_count(past, "_inj")
        sizes[y] = {"units": u, "count": k, "units_injury_only": u_inj, "count_injury_only": k_inj}
        z = x[now]
        x.loc[now, "B"] = z.A + unit_term(z, u, "")
        x.loc[now, "B_inj"] = z.A + unit_term(z, u_inj, "_inj")
        x.loc[now, "C"] = z.A + k * (z.away_n - z.home_n)
        x.loc[now, "C_inj"] = z.A + k_inj * (z.away_inj_n - z.home_inj_n)
        x.loc[now, "B_shipped"] = z.A + unit_term(z, coef, "")
    j = x[x.season >= 2018]
    out = {"sizes_by_season": sizes, "shipped_units": {u: coef[u] for u in UNITS},
           "next_season_sizes": {"units": fit_units(x, ""), "count": fit_count(x, "")}}
    for name, s in (("2018-2026 wk16", j), ("2024-2026 wk16", j[j.season >= 2024]), ("before 2026-11-01", j[j.gameday < "2026-11-01"]),
                    ("a regular starter listed", j[(j.home_n + j.away_n) > 0])):
        out[name] = {"games": len(s),
                     "miss": {c: round(float(np.sqrt(((s[c] - s.y) ** 2).mean())), 4) for c in ["A", *cols, "close"]},
                     "paired": [paired(s, a, b) for a, b in (("B", "A"), ("C", "A"), ("C", "B"), ("B_shipped", "A"), ("B_shipped", "B"),
                                                             ("B_inj", "A"), ("C_inj", "A"))]}
    out["coverage"] = {int(y): {"games": int(len(s)), "with_a_listed_regular": int((s.home_n + s.away_n > 0).sum()),
                                "listed_per_side": round(float((s.home_n + s.away_n).mean() / 2), 2),
                                "injury_only_per_side": round(float((s.home_inj_n + s.away_inj_n).mean() / 2), 2)}
                       for y, s in j.groupby("season")}
    x.to_csv(safe_out(HERE / "_cache" / "margins.csv"), index=False, float_format="%.4f")
    json.dump(out, open(safe_out(HERE / "margins.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "sizes_by_season"}, indent=1))
    print(json.dumps(sizes, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
