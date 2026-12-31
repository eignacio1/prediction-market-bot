"""W188.3 step 4: do a roof and cold add to our total, beside the wind term? Written and committed before the first run.
  PYTHONHASHSEED=0 PYTHONPATH=src python3 12_EXPLORATORY/nfl_weekly_188/dome_cold.py <data_dir>
Terms: roof = dome or closed; cold = degrees under 40F / 10, outdoors (no temperature on file = 0). Sizes: least squares
on (final total - our total) over 2018-2023, both terms centred on their 2018-2023 means so the level does not move.
Judged once on 180.2's games (2024 to 2026-10-31): our total with them against our total and against the close, squared
error, 90% by week. The blend weight on (ours - close) is also fit on 2018-2023. Temperature is the recorded one."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from rebuild import OUT
from _fence import safe_out
import common as C
from prediction_market_bot.quant.inference import cluster_bootstrap

HERE = Path(__file__).resolve().parent


def terms(x: pd.DataFrame, games: pd.DataFrame) -> pd.DataFrame:
    g = games.set_index("game_id")
    roof = g.roof.reindex(x.game_id).astype(str).isin(["dome", "closed"]).to_numpy()
    temp = pd.to_numeric(g.temp.reindex(x.game_id), errors="coerce").to_numpy()
    cold = np.where(roof | np.isnan(temp), 0.0, np.maximum(0.0, 40.0 - np.nan_to_num(temp, nan=40.0)) / 10.0)
    return x.assign(dome=roof.astype(float), cold=cold)


def versus(x: pd.DataFrame, a: str, b: str) -> dict:
    d = (x[a] - x.y_total) ** 2 - (x[b] - x.y_total) ** 2
    by = {f"{s}-{w}": list(v) for (s, w), v in d.groupby([x.season, x.week])}
    mean, lo, hi = cluster_bootstrap(by, alpha=0.10)
    rmse = lambda c: float(np.sqrt(((x[c] - x.y_total) ** 2).mean()))  # noqa: E731
    return {"rmse": [round(rmse(a), 3), round(rmse(b), 3)], "mse_diff_90": [round(mean, 2), round(lo, 2), round(hi, 2)]}


def main(d: Path) -> None:
    C.B.PREP = safe_out(OUT / "prep.pkl")
    data, prm, coef, p_q = C.load(d)
    fit = terms(C.B.walk(data, range(2018, 2024), prm, coef, p_q, {}, {}), data.games)
    mean = fit[["dome", "cold"]].mean()
    A = (fit[["dome", "cold"]] - mean).to_numpy()
    res = fit.y_total - fit.total
    size = np.linalg.lstsq(np.column_stack([np.ones(len(A)), A]), res, rcond=None)[0][1:]
    add = lambda x: x.total + (x[["dome", "cold"]] - mean).to_numpy() @ size  # noqa: E731
    fit["new"] = add(fit)
    e = (fit.new - fit.close_total).to_numpy()
    weight = float(e @ (fit.y_total - fit.close_total) / (e @ e))
    judge = pd.read_csv(HERE.parent / "nfl_rating_180" / "judge_games.csv")  # ledger-read-ok: 180.2's committed judge rows
    judge = terms(judge, data.games)
    judge["new"] = add(judge)
    judge["blend"] = judge.close_total + weight * (judge.new - judge.close_total)
    out = {"fit_games": len(fit), "judge_games": len(judge), "size_points": {"dome": round(float(size[0]), 2), "cold_per_10F": round(float(size[1]), 2)},
           "share_of_judge_games": {"dome": round(float(judge.dome.mean()), 3), "cold": round(float((judge.cold > 0).mean()), 3)},
           "blend_weight_on_ours": round(weight, 3), "new_vs_ours": versus(judge, "new", "total"),
           "new_vs_close": versus(judge, "new", "close_total"), "blend_vs_close": versus(judge, "blend", "close_total")}
    safe_out(HERE / "dome_cold.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
