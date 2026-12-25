"""W180.4: real starter outcomes beside saved simulation files.

usage: PYTHONPATH=src python3 12_EXPLORATORY/mlb_180/score.py FILE.npz [FILE.npz ..]
Prints bias (mean probability minus real rate) per hitter line, clustered by date, with its 95% interval."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from prediction_market_bot.quant.inference import cluster_bootstrap

T = Path.home() / "mlb_store/tables"
LINES = ("p_h1", "p_h2", "p_tb2", "p_hr1", "p_k1")


def outcomes(pa: pd.DataFrame) -> pd.DataFrame:
    d = pa[pa.events != "truncated_pa"].copy()
    tb = d.events.map({"single": 1, "double": 2, "triple": 3, "home_run": 4}).fillna(0)
    d["h"], d["tb"], d["hr"] = tb > 0, tb, tb == 4
    d["k"] = d.events.isin(["strikeout", "strikeout_double_play"])
    g = d.groupby(["game_pk", "batter"])[["h", "tb", "hr", "k"]].sum()
    g["n_pa"] = d.groupby(["game_pk", "batter"]).size()
    return g


def hitter_frame(f: dict, real: pd.DataFrame) -> pd.DataFrame:
    """One row per starting hitter: probabilities and 0/1 results. Every starter is in `real` or the frame refuses."""
    G = len(f["game_pk"])
    d = pd.DataFrame({"game_pk": np.repeat(f["game_pk"], 18), "game_date": np.repeat(f["game_date"], 18),
                      "side": np.tile(np.repeat([0, 1], 9), G), "slot": np.tile(np.arange(9), 2 * G),
                      "batter": f["batter_id"].reshape(-1)})
    for k in LINES + ("exp_h", "exp_tb", "exp_pa", "exp_pa_all"):
        d[k] = f[k].reshape(-1)
    r = real.reindex(pd.MultiIndex.from_frame(d[["game_pk", "batter"]]))
    missing = int(r.n_pa.isna().sum())
    if missing > 0.005 * len(d):
        raise ValueError(f"{missing} starters without a plate appearance")
    for col, src, k in (("y_h1", "h", 1), ("y_h2", "h", 2), ("y_tb2", "tb", 2), ("y_hr1", "hr", 1), ("y_k1", "k", 1)):
        d[col] = (r[src].to_numpy() >= k).astype(float)
    d["real_h"], d["real_tb"], d["real_pa"] = r.h.to_numpy(), r.tb.to_numpy(), r.n_pa.to_numpy()
    return d[r.n_pa.notna().to_numpy()].reset_index(drop=True)


def bias(d: pd.DataFrame, p: str, y: str):
    out = cluster_bootstrap({k: list(v) for k, v in (d[p] - d[y]).groupby(d.game_date)}, b=2000)
    return out


def main(paths):
    pa = pd.read_parquet(T / "pa.parquet")
    real = outcomes(pa)
    for path in paths:
        d = hitter_frame(dict(np.load(path)), real)
        print(Path(path).name, "rows", len(d))
        for p in LINES:
            y = "y_" + p[2:]
            print(f"  {p[2:]:4s} p {d[p].mean():.4f} real {d[y].mean():.4f} bias {bias(d, p, y)}")


if __name__ == "__main__":
    main(sys.argv[1:])
