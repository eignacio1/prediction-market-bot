"""W187.1 step 2: the draw's existing round-down correction (three_floor) on the fit seasons, trim centred. Writes FLOOR_DIAG.txt."""
import sys
from dataclasses import replace

import numpy as np

import draw_diag as DD
import threes_diag as TD

d = TD.rows().reset_index(drop=True)
for s in DD.STATS:
    d[f"price_{s}"] = DD.price(d, s)
b = DD.team_games((2022, 2023, 2024, 2025))
b["game_id"] = b.game_id.astype(str)
d["game_id"] = d.game_id.astype(str)
b["team_pts"] = b.groupby(["game_id", "team_id"]).points.transform("sum")
d = d.merge(b[["game_id", "person_id", "team_id", "team_pts"]], on=["game_id", "person_id"], how="inner")
star = ((d.games >= 8) & (d.usg >= 24) & (d.u_min >= 24)).to_numpy()
p = DD.params()
res = {k: DD.run(d, replace(p, three_floor=k), n=500, centre=True).draw_threes.reindex(d.index).to_numpy() for k in (False, True)}
y = d.y_threes.to_numpy()
out = [f"rows {len(d)}; threes, trim centred; said - happened, squared miss; change = floor on - off, 90% by game"]
rng = np.random.default_rng(187)
for name, m in [("all", np.ones(len(d), bool)), ("stars", star)] + [(str(s), (d.season == s).to_numpy()) for s in TD.FIT]:
    diff = ((res[True] - y) ** 2 - (res[False] - y) ** 2)[m]
    g = d.game_id[m].factorize()[0]
    tot, cnt = np.bincount(g, diff), np.bincount(g)
    pick = rng.integers(0, len(cnt), (2000, len(cnt)))
    lo, hi = np.percentile(tot[pick].sum(1) / cnt[pick].sum(1), [5, 95])
    out.append(f"{name:6} off {(res[False] - y)[m].mean():+.3f}  on {(res[True] - y)[m].mean():+.3f}  miss off {((res[False] - y)[m] ** 2).mean():.4f}"
               f"  change {diff.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]")
named = d.groupby(["game_id", "team_id"]).agg(named=("price_points", "sum"), team=("team_pts", "first"))
out.append(f"named players' point prices add to {named.named.mean():.1f} a team-game; the team scored {named.team.mean():.1f}")
DD.safe_out(DD.HERE / "FLOOR_DIAG.txt").write_text("\n".join(out) + "\n")
print("\n".join(out))
