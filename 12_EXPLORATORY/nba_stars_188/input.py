"""W188.4 step 2b: where prices do not fit under the team's score, which input is wrong: minutes, rate or the total? 2024-25 and 2026-27.
No draws. Writes INPUT.txt."""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

import common188 as C
from _fence import safe_out

out = []
for season in (2025, 2027):
    d = C.rows(season)
    d["team"] = C.team_key(d)
    d["rot"] = d.min_if >= 10
    t = d.groupby("team").agg(price=("price_points", "sum"), played=("y_points", "sum"), team_pts=("team_pts", "first"),
                              min_if=("min_if", "sum"), min=("min", "sum"), n=("min", "size"),
                              stand=("league_total", "first"), spread=("spread", "first"))
    t["stand"] = (t.stand + t.spread) / 2
    t["load"] = t.price / t.stand
    out.append(f"\nseason ending {season}: {len(t)} team-games, {100 * (t.load > .97).mean():.0f}% with load > 0.97; rows cover "
               f"{(t.played / t.team_pts).mean():.3f} of the team's real points")
    out.append(f"  {'load':>10}{'teams':>7}{'players':>9}{'sum exp min':>13}{'sum real min':>14}{'sum price':>11}{'real pts':>10}{'stand-in':>10}"
               f"{'price/real':>12}{'price at real min':>19}")
    d["price_at_real"] = d.price_points * d["min"] / d.min_if.clip(lower=0.5)
    at = d.groupby("team").price_at_real.sum()
    for label, lo, hi in (("<=0.90", 0, .90), ("0.90-0.97", .90, .97), ("0.97-1.05", .97, 1.05), (">1.05", 1.05, 99)):
        x = t[(t.load > lo) & (t.load <= hi)]
        out.append(f"  {label:>10}{len(x):>7}{x.n.mean():>9.1f}{x.min_if.mean():>13.1f}{x['min'].mean():>14.1f}{x.price.mean():>11.1f}"
                   f"{x.played.mean():>10.1f}{x.stand.mean():>10.1f}{x.price.sum() / x.played.sum():>12.3f}{at[x.index].mean():>19.1f}")
    out.append(f"  all: sum of expected minutes {t.min_if.mean():.1f} against {t['min'].mean():.1f} played (a team plays 240); "
               f"sum price {t.price.mean():.1f}, real {t.played.mean():.1f}, price at real minutes {at.mean():.1f}")
safe_out(C.HERE / "INPUT.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
