"""W173.5: implied sd of margin / total / team total from this season's price ladders (probit(mid) linear in strike, slope -1/sd). `y` never loaded."""
import re
from statistics import NormalDist
from pathlib import Path

import numpy as np
import pandas as pd

ROWS = Path(__file__).resolve().parents[1] / "market_calibration" / "rows.parquet"
COLS = ["ticker", "series", "sport", "family", "game", "horizon", "mid", "spread"]  # never `y`
FAMILIES = ["GAME", "SPREAD", "TOTAL", "TEAMTOTAL"]


def safe_out(path):  # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    p, root = Path(path).resolve(), Path(__file__).resolve().parent
    if root != p and root not in p.parents:
        raise PermissionError(f"refusing to write outside {root}: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p


def load() -> pd.DataFrame:
    d = pd.read_parquet(ROWS, columns=COLS)
    return d[d.sport.str.upper().isin(["NBA", "NHL", "NFL"]) & d.family.isin(FAMILIES)].copy()


def sds(d: pd.DataFrame) -> pd.DataFrame:
    inv = NormalDist().inv_cdf
    x = d[(d.horizon == "2h") & (d.family != "GAME") & d.mid.between(0.10, 0.90) & (d.spread <= 0.10)].copy()
    tail = x.ticker.str.rsplit("-", n=1).str[1]
    x["team"] = tail.str.replace(r"[0-9.]+$", "", regex=True)
    x["k"] = tail.str.extract(r"([0-9.]+)$")[0].astype(float)
    out = []
    for (sport, fam, game, team), g in x.groupby(["sport", "family", "game", "team"]):
        if len(g) >= 3 and g.k.nunique() >= 3:
            slope = np.polyfit(g.k, [inv(m) for m in g.mid], 1)[0]
            if slope < 0:
                out.append((sport.upper(), fam, -1.0 / slope))
    return pd.DataFrame(out, columns=["sport", "family", "sd"])


if __name__ == "__main__":
    d = load()
    print(d.groupby(["sport", "family", "horizon"]).size().unstack())
    print(d.groupby(["sport", "family"]).ticker.first())
    print(d.spread.describe())
    print(sds(d).groupby(["sport", "family"]).sd.describe())
