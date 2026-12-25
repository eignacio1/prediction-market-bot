"""W179.5: play every 2024-26 store game through the old baserunning and the measured one, on the same PA odds.

usage: PYTHONPATH=src python 12_EXPLORATORY/mlb_price_179/run_sim.py OUT_DIR [limit]
League rates and the transition table for season Y come from seasons before Y (2024: itself, warm-up, never judged).
OUT_DIR is inside 12_EXPLORATORY (the fence refuses anything else).
Writes OUT_DIR/sim_games.parquet (means per game) and OUT_DIR/sim_hist.npz (total and margin histograms)."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out
from prediction_market_bot.mlb_engine import pa_model as pm
from prediction_market_bot.mlb_engine import team_form_mlb as tf
from prediction_market_bot.mlb_engine.sim import simulate

T = Path.home() / "mlb_store/tables"
N = 2000


def job(a):
    P, bf, pk, cum = a
    row, hist = {"game_pk": int(pk)}, {}
    for tag, d in (("old", simulate(P, bf, N, 1000 + int(pk))), ("new", tf.simulate_chain(P, bf, cum, N, 1000 + int(pk)))):
        h, aw = d["home_runs"], d["away_runs"]
        row.update({f"{tag}_exp_home": h.mean(), f"{tag}_exp_away": aw.mean(), f"{tag}_f5": d["runs_f5"].sum(1).mean(),
                    f"{tag}_extras": (d["innings"] > 9).mean(), f"{tag}_p_home_ml": (h > aw).mean(),
                    f"{tag}_home_ge4": (h >= 4).mean(), f"{tag}_away_ge4": (aw >= 4).mean()})
        hist[f"{tag}_total"] = np.bincount(np.minimum(h + aw, 40), minlength=41)
        hist[f"{tag}_margin"] = np.bincount(np.clip(h - aw, -30, 30) + 30, minlength=61)
    return row, hist


def main(out: Path, limit: int = 0):
    pa, games, lineups = (pd.read_parquet(T / f"{n}.parquet") for n in ("pa", "games", "lineups"))
    pitches = pd.read_parquet(T / "pitches.parquet")
    trans = tf.pa_transitions(pitches)
    hist = pm.PAHistory(pa, games)
    jobs = []
    for year in (2024, 2025, 2026):
        train = range(2024, max(year, 2025))
        league = pm.fit_league(pm.prep(pa[pa.game_date.dt.year.isin(train)]))
        cum = tf.transition_cum(trans[trans.game_date.dt.year.isin(train)])
        g = games[games.game_date.dt.year == year]
        inp = pm.game_inputs(g.head(limit) if limit else g, lineups, hist, league)
        jobs += [(inp["P"][i], inp["bf_mean"][i], inp["game_pk"][i], cum) for i in range(len(inp["game_pk"]))]
    with ProcessPoolExecutor(7) as ex:
        res = list(ex.map(job, jobs, chunksize=8))
    games_out = safe_out(out / "sim_games.parquet")
    hist_out = safe_out(out / "sim_hist.npz")
    pd.DataFrame([r for r, _ in res]).to_parquet(games_out, index=False)
    np.savez_compressed(hist_out, game_pk=np.array([r["game_pk"] for r, _ in res]),
                        **{k: np.stack([h[k] for _, h in res]) for k in res[0][1]})
    print(len(res), "games")


if __name__ == "__main__":
    main(Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 0)
