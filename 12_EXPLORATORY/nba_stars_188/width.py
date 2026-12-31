"""W188.4 step 4: a wider form draw for high-usage men only, on the fit seasons (to 2024-25). Writes WIDTH.txt.
Ran at commit 8b334f99, which carried JointParams.s_use_high; no value was kept, so the parameter was removed."""
from __future__ import annotations

import common188 as C
from _fence import safe_out

J187 = C.J187
SOLVE = dict(blow_center=True, three_floor=True, solve_points=True)
out = ["stars, percent with N+ points (20 / 25 / 30) and squared miss on points; s_use for everyone else 0.2832"]
for season in (2023, 2024, 2025):
    rows = C.rows(season)
    for high in (None, 0.38, 0.48, 0.60):
        J187.ARMS = {"new": dict(SOLVE, s_use_high=high)}
        d = J187.draws(rows)
        d["load"] = C.load_of(d)
        for name, x in (("all stars", d[d.star]), ("with room", d[d.star & (d["load"] <= 0.97)])):
            out.append(f"  {season} {name:10} high={high or 0.2832:<7} happened " + " / ".join(f"{100 * (x.y_points >= m).mean():.1f}" for m in J187.MARKS)
                       + "  drawn " + " / ".join(f"{100 * x[f'new_p{m}'].mean():.1f}" for m in J187.MARKS)
                       + f"  points miss {((x.new_points - x.y_points) ** 2).mean():.3f}")
        print("\n".join(out[-2:]), flush=True)
safe_out(C.HERE / "WIDTH.txt").write_text("\n".join(out) + "\n")
