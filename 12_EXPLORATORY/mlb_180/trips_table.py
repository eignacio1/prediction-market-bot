"""W180.4 step 2: the starter's plate appearances, simulated against real, by batting spot, home/away and final margin.

usage: PYTHONPATH=src:12_EXPLORATORY/mlb_180 python3 12_EXPLORATORY/mlb_180/trips_table.py
300 games of 2026 (seed 180). Writes trips_2026.csv beside this file. Margin is the batting side's FINAL lead, of the
real game for real rows and of each draw for simulated rows."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import score
from _fence import safe_out
from prediction_market_bot.mlb_engine import player_trips as pt
from run_players import load

N = 2000
NAMES = ("lost by 4+", "lost by 1-3", "tied", "won by 1-3", "won by 4+")


def main():
    inp, _, cum, removal, _ = load(2026)
    idx = np.sort(np.random.default_rng(180).choice(len(inp["game_pk"]), 300, replace=False))
    games = pd.read_parquet(score.T / "games.parquet").set_index("game_pk")
    real = score.outcomes(pd.read_parquet(score.T / "pa.parquet"))
    acc = {v: np.zeros((2, 9, 5, 2)) for v in ("run", "rm")}     # side, spot, margin, (sum of PA, weight)
    rows = []
    for i in idx:
        pk = int(inp["game_pk"][i])
        for v, rm in (("run", None), ("rm", removal)):
            d = pt.simulate_players(inp["P"][i], inp["bf_mean"][i], cum, N, 1000 + pk, rm)
            lead = d["home_runs"] - d["away_runs"]
            for s in (0, 1):
                mb = pt.margin_bucket(lead if s else -lead)
                for slot in range(9):
                    np.add.at(acc[v][s, slot, :, 0], mb, d["pa"][:, s, slot] / N)
                    np.add.at(acc[v][s, slot, :, 1], mb, 1.0 / N)
        g = games.loc[pk]
        for s in (0, 1):
            lead = (g.home_runs - g.away_runs) * (1 if s else -1)
            for slot in range(9):
                key = (pk, int(inp["batter_id"][i, s, slot]))
                if key in real.index:
                    rows.append((s, slot, int(pt.margin_bucket(lead)), real.loc[key].n_pa))
    r = pd.DataFrame(rows, columns=["side", "spot", "mb", "pa"]).groupby(["side", "spot", "mb"]).pa.agg(["mean", "size"])
    out = []
    for (s, slot, mb), row in r.iterrows():
        rec = {"side": "home" if s else "away", "spot": slot + 1, "margin": NAMES[mb], "real_games": int(row["size"]),
               "real_pa": round(row["mean"], 3)}
        for v in acc:
            total, weight = acc[v][s, slot, mb]
            rec["sim_no_removal" if v == "run" else "sim_removal"] = round(total / weight, 3)
        out.append(rec)
    pd.DataFrame(out).to_csv(safe_out(Path(__file__).with_name("trips_2026.csv")), index=False)
    t = pd.DataFrame(out)
    for by in (["side", "margin"], ["spot"]):
        w = t.assign(a=t.real_pa * t.real_games, b=t.sim_no_removal * t.real_games, c=t.sim_removal * t.real_games)
        g = w.groupby(by)[["a", "b", "c", "real_games"]].sum()
        print((g[["a", "b", "c"]].div(g.real_games, axis=0)).rename(
            columns={"a": "real", "b": "no_removal", "c": "removal"}).round(3))


if __name__ == "__main__":
    main()
