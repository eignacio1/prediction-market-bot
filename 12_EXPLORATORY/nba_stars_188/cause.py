"""W188.4 step 2: does the star's shortfall grow with how full the team is? 2024-25, baseline draw. Writes CAUSE.txt."""
from __future__ import annotations

import numpy as np
import pandas as pd

import common188 as C
from _fence import safe_out

d = C.J187.draws(C.rows(2025))
d["load"] = C.load_of(d)
d["team"] = C.team_key(d)
d["gap"] = d.new_points - d.price_points
# second proxy for the team's total: the team's mean points in earlier games
t = d[["team", "team_id", "date", "team_pts"]].drop_duplicates("team").sort_values(["date", "team"])
g = t.groupby("team_id").team_pts
t["to_date"] = (g.cumsum() - t.team_pts) / g.cumcount().replace(0, np.nan)
d["load_b"] = d.price_points.groupby(d.team).transform("sum") / d.team.map(t.set_index("team").to_date)

out = []
for name, col in (("stand-in total", "load"), ("team's mean to date", "load_b")):
    out.append(f"\n2024-25, load = priced points / {name}")
    out.append(f"  {'load':>10}{'teams':>8}{'stars':>7}{'star price':>12}{'star gap':>10}{'others gap':>12}{'star p-h':>10}{'all p-h':>9}")
    for label, lo, hi in (("<=0.80", 0, .80), ("0.80-0.90", .80, .90), ("0.90-0.97", .90, .97), ("0.97-1.05", .97, 1.05), (">1.05", 1.05, 99)):
        x = d[(d[col] > lo) & (d[col] <= hi)]
        if not len(x):
            continue
        s, o = x[x.star], x[~x.star]
        out.append(f"  {label:>10}{x.team.nunique():>8}{len(s):>7}{s.price_points.mean():>12.2f}{s.gap.mean():>10.2f}{o.gap.mean():>12.2f}"
                   f"{(s.price_points - s.y_points).mean():>10.2f}{(x.price_points - x.y_points).mean():>9.2f}")
    q = d[col].groupby(d.team).first().quantile([.1, .5, .9]).round(3).tolist()
    out.append(f"  load 10th / 50th / 90th percentile: {q}")
for s in ("rebounds", "assists", "threes"):
    out.append(f"  stars, drawn - priced {s}: {(d[d.star][f'new_{s}'] - d[d.star][f'price_{s}']).mean():+.3f}; "
               f"everyone {(d[f'new_{s}'] - d[f'price_{s}']).mean():+.3f}")
x = d[d.star]
out.append("  stars N+ points (percent) happened / drawn: " + ", ".join(
    f"{n}+ {100 * (x.y_points >= n).mean():.1f} / {100 * x[f'new_p{n}'].mean():.1f}" for n in (20, 25, 30)))
safe_out(C.HERE / "CAUSE.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
