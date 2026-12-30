"""W186.3 step 2: on 2021-22 and 2022-23, our mean against what happened, by star, stretch and minutes, step by step.
python diag.py (reads _raw/walk_2022_2023.pkl). Writes DIAG.txt."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

HERE = Path(__file__).resolve().parent
STATS = ("points", "rebounds", "assists", "threes")
BLOW_K, BLOW_MEAN = 0.19502, 0.37     # the draw's trim; 0.37 = Jokic's mean blowout share on 12-28 (trace)
EDGE, MIN_EDGE, GAMES = 4.0, 3.0, 8


def labels(d: pd.DataFrame) -> pd.DataFrame:
    d = d[d.games >= GAMES].copy()
    d["star"] = np.where((d.usg >= 24) & (d.u_min >= 24), "star", "rest")
    gap = d.l5_pts - d.savg_points
    d["stretch"] = np.where(gap <= -EDGE, "cold", np.where(gap >= EDGE, "hot", "level"))
    d["mins"] = np.where((d.l5_min - d.s_min).abs() >= MIN_EDGE, "changed", "steady")
    return d


def steps(d: pd.DataFrame, s: str) -> dict:
    base = np.maximum(d[f"rate_{s}"] * d.min_if, 0.05)
    opp = base * d[f"x1_{s}"]
    trim = 1 - BLOW_K * BLOW_MEAN * np.clip((d.min_if - 20) / 12, -1, 1)
    both = np.clip(1 + d[f"form_{s}"] + d[f"opp2_{s}"], 0.85, 1.15)
    return {"season avg": d[f"savg_{s}"], "rate x min": base, "+opp": opp,
            "+form": opp * np.clip(1 + d[f"form_{s}"], 0.85, 1.15), "+form+opp2": opp * both,
            "board(trim)": opp * both * trim, "no-opp2 form": base * np.clip(1 + d[f"form_{s}"], 0.85, 1.15) * d[f"x1_{s}"]}


def table(d: pd.DataFrame, s: str, out: list) -> None:
    st = steps(d, s)
    y = d[f"y_{s}"]
    groups = [("all", np.ones(len(d), bool))]
    for a in ("star", "rest"):
        for b in ("cold", "level", "hot"):
            groups.append((f"{a} {b}", ((d.star == a) & (d.stretch == b)).to_numpy()))
    for b in ("steady", "changed"):
        groups.append((f"star cold, min {b}", ((d.star == "star") & (d.stretch == "cold") & (d.mins == b)).to_numpy()))
    out.append(f"\n== {s}: bias (mean said - happened) / squared miss")
    out.append(f"{'group':26}{'n':>7}{'actual':>8}" + "".join(f"{k:>18}" for k in st))
    for name, m in groups:
        line = f"{name:26}{int(m.sum()):>7}{y[m].mean():>8.2f}"
        for v in st.values():
            line += f"{(v[m] - y[m]).mean():>+9.2f}{((v[m] - y[m]) ** 2).mean():>9.2f}"
        out.append(line)


def minutes(d: pd.DataFrame, out: list) -> None:
    out.append("\n== minutes: played, expected (no report), season, last five, expected after the draw's trim")
    for a in ("star", "rest"):
        for b in ("cold", "level", "hot"):
            for c in ("steady", "changed"):
                g = d[(d.star == a) & (d.stretch == b) & (d.mins == c)]
                t = g.min_if * (1 - BLOW_K * BLOW_MEAN * np.clip((g.min_if - 20) / 12, -1, 1))
                out.append(f"{a:5}{b:6}{c:8} n={len(g):6} played {g['min'].mean():5.2f}  expected {g.min_if.mean():5.2f}"
                           f"  season {g.s_min.mean():5.2f}  last5 {g.l5_min.mean():5.2f}  trimmed {t.mean():5.2f}"
                           f"  mae exp {(g['min'] - g.min_if).abs().mean():4.2f}  season {(g['min'] - g.s_min).abs().mean():4.2f}"
                           f"  last5 {(g['min'] - g.l5_min).abs().mean():4.2f}")


if __name__ == "__main__":
    d = labels(pd.read_pickle(HERE / "_raw" / "walk_2022_2023.pkl"))
    out = [f"rows {len(d)}"]
    minutes(d, out)
    for s in STATS:
        table(d, s, out)
    safe_out(HERE / "DIAG.txt").write_text("\n".join(out) + "\n")
    print("\n".join(out))
