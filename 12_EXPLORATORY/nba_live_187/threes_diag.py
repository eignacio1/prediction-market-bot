"""W187.1 step 2: where the threes mean misses, on the fit seasons 2021-22 to 2024-25 only. Writes THREES_DIAG.txt.
python threes_diag.py (reads _raw/walk_*.pkl)."""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402

FIT = (2022, 2023, 2024, 2025)


def rows() -> pd.DataFrame:
    d = pd.concat([pd.read_pickle(p) for p in sorted((HERE / "_raw").glob("walk_*.pkl"))])
    return d[d.season.isin(FIT)].copy()


def steps(d: pd.DataFrame) -> dict:
    base = np.maximum(d.rate_threes * d.min_if, 0.05)
    opp = base * d.x1_threes
    both = np.clip(1 + d.form_threes + d.opp2_threes, 0.85, 1.15)
    return {"rate x played min": np.maximum(d.rate_threes * d["min"], 0.05), "rate x expected min": base, "+opp": opp,
            "+form": opp * np.clip(1 + d.form_threes, 0.85, 1.15), "price": opp * both}


if __name__ == "__main__":
    d = rows()
    d["star"] = (d.games >= 8) & (d.usg >= 24) & (d.u_min >= 24)
    st = steps(d)
    out = [f"rows {len(d)}; mean said - happened",
           f"{'group':16}{'n':>8}{'actual':>8}{'min exp-played':>16}" + "".join(f"{k:>22}" for k in st)]
    groups = [("all", np.ones(len(d), bool))] + [(str(s), (d.season == s).to_numpy()) for s in FIT]
    groups += [("stars", d.star.to_numpy()), ("rest", (~d.star).to_numpy())]
    for lo, hi in ((0, 15), (15, 24), (24, 30), (30, 60)):
        groups.append((f"min_if {lo}-{hi}", ((d.min_if >= lo) & (d.min_if < hi)).to_numpy()))
    for lo, hi in ((0, 0.5), (0.5, 1.0), (1.0, 2.0), (2.0, 9)):
        m = st["price"]
        groups.append((f"price {lo}-{hi}", ((m >= lo) & (m < hi)).to_numpy()))
    for name, m in groups:
        y = d.y_threes[m].mean()
        out.append(f"{name:16}{int(m.sum()):>8}{y:>8.3f}{(d.min_if - d['min'])[m].mean():>+16.2f}"
                   + "".join(f"{v[m].mean() - y:>+22.3f}" for v in st.values()))
    safe_out(HERE / "THREES_DIAG.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))
