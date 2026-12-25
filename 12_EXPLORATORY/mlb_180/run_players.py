"""W180.4 simulations. One output file per (season, variant).

usage: PYTHONPATH=src python3 12_EXPLORATORY/mlb_180/run_players.py OUT_DIR SEASON VARIANT[,VARIANT..] [sample]
Variants: old (frozen `sim.simulate`), run (measured base-running), rm (run + starter removal), full (rm + home field).
League rates, transition table, removal table and home factor for season Y come from seasons before Y (2024: itself,
warm-up, never judged). `sample` = games drawn with seed 180 (step 1). OUT_DIR is outside the repository."""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

from prediction_market_bot.mlb_engine import pa_model as pm
from prediction_market_bot.mlb_engine import player_trips as pt
from prediction_market_bot.mlb_engine import team_form_mlb as tf
from prediction_market_bot.mlb_engine.sim import simulate

T = Path.home() / "mlb_store/tables"
N = 2000
WORKERS = 6


def job(a):
    P, Ph, bf, pk, cum, removal, variants = a
    out = {}
    for v in variants:
        seed = 1000 + int(pk)
        if v == "old":
            d = simulate(P, bf, N, seed)
        else:
            d = pt.simulate_players(Ph if v == "full" else P, bf, cum, N, seed, removal if v in ("rm", "full") else None)
        h, aw = d["home_runs"], d["away_runs"]
        out[v] = {"p_h1": (d["hits"] >= 1).mean(0), "p_h2": (d["hits"] >= 2).mean(0), "p_tb2": (d["tb"] >= 2).mean(0),
                  "p_hr1": (d["hrs"] >= 1).mean(0), "p_k1": (d["ks"] >= 1).mean(0),
                  "exp_h": d["hits"].mean(0), "exp_tb": d["tb"].mean(0),
                  "exp_pa": d["pa"].mean(0) if "pa" in d else np.full((2, 9), np.nan),
                  "exp_pa_all": d["pa_all"].mean(0) if "pa_all" in d else np.full((2, 9), np.nan),
                  "hist": pt.joint_hist(h, aw), "exp_home": h.mean(), "exp_away": aw.mean()}
    return int(pk), out


def margins(pitches: pd.DataFrame, b: pd.DataFrame) -> np.ndarray:
    """Batting side's lead at the first pitch of each PA of `b`."""
    first = pitches.sort_values("pitch_number").drop_duplicates(["game_pk", "at_bat_number"])
    m = b[["game_pk", "at_bat_number", "home"]].merge(
        first[["game_pk", "at_bat_number", "home_score", "away_score"]], how="left", on=["game_pk", "at_bat_number"])
    diff = (m.home_score - m.away_score).fillna(0).to_numpy()
    return np.where(m.home.to_numpy() == 1, diff, -diff)


def load(season: int):
    """(inputs for the season's games, home-adjusted P, transition cum, removal table, home factor)."""
    pa, games, lineups = (pd.read_parquet(T / f"{n}.parquet") for n in ("pa", "games", "lineups"))
    pitches = pd.read_parquet(T / "pitches.parquet")
    train = range(2024, max(season, 2025))
    past = pa[pa.game_date.dt.year.isin(train)]
    prepped = pm.prep(past)
    trans = tf.pa_transitions(pitches)
    cum = tf.transition_cum(trans[trans.game_date.dt.year.isin(train)])
    b = pt.batting_pa(past)
    removal = pt.removal_table(b, margins(pitches, b))
    factor = pt.home_factor(prepped)
    inp = pm.game_inputs(games[games.game_date.dt.year == season], lineups, pm.PAHistory(pa, games), pm.fit_league(prepped))
    return inp, pt.apply_home(inp["P"], factor), cum, removal, factor


def main(out: Path, season: int, variants, sample: int = 0):
    out.mkdir(parents=True, exist_ok=True)
    inp, Ph, cum, removal, factor = load(season)
    idx = np.arange(len(inp["game_pk"]))
    if sample:
        idx = np.sort(np.random.default_rng(180).choice(idx, sample, replace=False))
    jobs = [(inp["P"][i], Ph[i], inp["bf_mean"][i], inp["game_pk"][i], cum, removal, variants) for i in idx]
    with ProcessPoolExecutor(WORKERS) as ex:
        res = list(ex.map(job, jobs, chunksize=4))
    for v in variants:
        keys = res[0][1][v].keys()
        np.savez_compressed(out / f"{v}_{season}{'_s' + str(sample) if sample else ''}.npz",
                            game_pk=np.array([pk for pk, _ in res]), batter_id=inp["batter_id"][idx],
                            game_date=np.asarray(inp["game_date"])[idx].astype("datetime64[D]"),
                            removal=removal, home_factor=factor,
                            **{k: np.stack([r[v][k] for _, r in res]) for k in keys})
    print(season, variants, len(res), "games")


if __name__ == "__main__":
    main(Path(sys.argv[1]), int(sys.argv[2]), sys.argv[3].split(","), int(sys.argv[4]) if len(sys.argv) > 4 else 0)
