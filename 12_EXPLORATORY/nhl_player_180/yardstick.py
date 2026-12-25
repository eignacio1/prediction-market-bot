"""W180.5 step 2: today's layer against what happened, skater by game. python3 yardstick.py CACHE OUT.md"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402


def frame(cache):
    d = pd.concat([pd.read_pickle(f"{cache}/base_{s}.pkl") for s in (2022, 2023, 2024, 2025, 2026)], ignore_index=True)
    k = d.groupby(["gid", "team"])
    fwd = d.pos != "D"
    rank = d.toi10.groupby([d.gid, d.team, fwd]).rank(ascending=False, method="first")
    d["line"] = np.where(fwd, "F line " + np.minimum(np.ceil(rank / 3), 4).astype(int).astype(str),
                         "D pair " + np.minimum(np.ceil(rank / 2), 3).astype(int).astype(str))
    ppr = k.e_ppshare.rank(ascending=False, method="first")
    d["pp_unit"] = np.where(ppr <= 5, "PP unit 1", np.where(ppr <= 10, "PP unit 2", "no PP"))
    # star centre: the team's best-scoring centre of its last 10 games (0.7+ points a game); "out" = not dressed tonight
    star, seen = {}, {}
    for (season, team), g in d.groupby(["season", "team"]):
        past = []
        for gid, x in sorted(g.groupby("gid"), key=lambda kv: (kv[1].date.iloc[0], kv[0])):
            pool = {}
            for r in past[-10:]:
                pool.update(r)
            best = max(pool, key=pool.get) if pool else None
            star[(gid, team)] = "no star centre" if best is None or pool[best] < 0.7 else ("star in" if best in set(x.pid) else "star out")
            c = x[x.pos == "C"]
            past.append(dict(zip(c.pid, c.ppg10)))
    d["star_c"] = [star[(g, t)] for g, t in zip(d.gid, d.team)]
    d["role"] = np.where(fwd, "forward", "defence")
    for c, src in (("toi_min", "toi"), ("pp_min", "pp_sec")):
        d[c] = d[src] / 60.0 if src in d else np.nan
    d["e_pp_min"] = d.e_ppshare * d.team_pp_sec * 5.0 / 60.0      # expected share of the PP time the team actually got
    d["x_p1"] = d.p_p1
    d["e_toi_min"] = d.e_toi / 60.0
    d["y_p1"] = ((d.goals + d.assists) >= 1).astype(float)
    d["e_p"], d["pts"] = d.e_g + d.e_a, d.goals + d.assists
    return d


COLS = [("toi min", "e_toi_min", "toi_min"), ("pp min", "e_pp_min", "pp_min"), ("shots", "e_sog", "sog"), ("goals", "e_g", "goals"),
        ("assists", "e_a", "assists"), ("points", "e_p", "pts"), ("1+ point", "x_p1", "y_p1")]


def table(d, by):
    rows = ["| " + by + " | n | " + " | ".join(f"{n} exp / got" for n, _e, _a in COLS) + " | points MAE |",
            "|---|---|" + "---|" * (len(COLS) + 1)]
    for key, g in d.groupby(by):
        cells = [f"{g[e][g[a].notna()].mean():.3f} / {g[a].mean():.3f}" for _n, e, a in COLS]
        rows.append(f"| {key} | {len(g)} | " + " | ".join(cells) + f" | {(g.e_p - g.pts).abs().mean():.3f} |")
    return "\n".join(rows)


if __name__ == "__main__":
    d = frame(sys.argv[1])
    d["all"] = "all"
    out = safe_out(Path(sys.argv[2]).resolve())
    out.write_text("# Yardstick: today's layer, skater by game (dressed and listed)\n\n" + "\n\n".join(
        table(d, b) for b in ("season", "all", "role", "line", "pp_unit", "star_c")) + "\n")
    print(out.read_text())
