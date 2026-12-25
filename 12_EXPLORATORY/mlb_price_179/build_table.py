"""W179.5 yardstick: one row per store game 2024-26. usage: PYTHONPATH=src python build_table.py SIM_DIR
Columns ending _h/_a are home/away. Every form column uses earlier dates only. Lineups are as played. Weather is not held."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
from prediction_market_bot.mlb_engine import team_form_mlb as tf  # noqa: E402

T = Path.home() / "mlb_store/tables"


def main(sim_dir: Path):
    games, lineups, pa = (pd.read_parquet(T / f"{n}.parquet") for n in ("games", "lineups", "pa"))
    pitches = pd.read_parquet(T / "pitches.parquet", columns=[
        "game_pk", "game_date", "pitcher", "inning", "inning_topbot", "home_team", "away_team", "events",
        "release_speed", "is_fastball", "post_home_score", "post_away_score"])
    for d in (games, pa, pitches):
        d["game_date"] = pd.to_datetime(d.game_date)
    tab = games[["game_pk", "game_date", "home_team", "away_team", "home_runs", "away_runs", "home_starter", "away_starter"]].copy()
    tab["park"] = tab.home_team
    f5 = pitches[pitches.inning <= 5].groupby("game_pk")[["post_home_score", "post_away_score"]].max().sum(axis=1)
    tab["f5_runs"] = tab.game_pk.map(f5)
    tab["extras"] = tab.game_pk.map(pitches.groupby("game_pk").inning.max() > 9).astype(int)
    tab = tab.merge(pd.read_parquet(sim_dir / "sim_games.parquet"), on="game_pk")

    rating = tf.moving_rating(tf.team_games(pa))
    pg = tf.pitcher_games(pitches, games)
    pen, miss, chg = tf.bullpen_state(pg), tf.regulars_missing(lineups, games), tf.starter_change(pg)
    for side, s in (("home", "h"), ("away", "a")):
        for frame in (rating, pen, miss):
            cols = {c: f"{c}_{s}" for c in frame.columns if c not in ("game_pk", "team")}
            tab = tab.merge(frame.rename(columns={"team": f"{side}_team", **cols}), on=["game_pk", f"{side}_team"], how="left")
        c = chg.rename(columns={"pitcher": f"{side}_starter", "d_k": f"d_k_{s}", "d_velo": f"d_velo_{s}"})
        tab = tab.merge(c, on=["game_pk", f"{side}_starter"], how="left")

    q = pd.read_csv(HERE.parent / "tree_refit_mlb/quotes.csv.gz")
    q = q[q.hrs == 0].assign(mid=lambda d: (d.bid + d.ask) / 2)
    mid = q.pivot_table(index="game_pk", columns="kind", values="mid")
    for col, kind in (("k_p_home", "winner"), ("k_over75", "total_8"), ("k_over85", "total_9"), ("k_over95", "total_10")):
        tab[col] = tab.game_pk.map(mid[kind])
    sides = pd.concat([games[["game_pk", "game_date", f"{x}_team"]].rename(columns={f"{x}_team": "team"}) for x in ("home", "away")])
    sides = sides.sort_values(["team", "game_date", "game_pk"])
    sides["rest"] = sides.groupby(["team", sides.game_date.dt.year]).game_date.diff().dt.days.clip(0, 4)
    starts = pg[pg.started].sort_values(["pitcher", "game_date"])
    starts = starts.assign(sp_rest=starts.groupby(["pitcher", starts.game_date.dt.year]).game_date.diff().dt.days.clip(0, 10))
    for side, s in (("home", "h"), ("away", "a")):
        tab = tab.merge(sides[["game_pk", "team", "rest"]].rename(columns={"team": f"{side}_team", "rest": f"rest_{s}"}),
                        on=["game_pk", f"{side}_team"], how="left")
        tab = tab.merge(starts[["game_pk", "pitcher", "sp_rest"]].rename(columns={"pitcher": f"{side}_starter", "sp_rest": f"sp_rest_{s}"}),
                        on=["game_pk", f"{side}_starter"], how="left")
    tab = tab.sort_values(["game_date", "game_pk"])
    out = safe_out(HERE / "season_table_mlb.csv.gz")
    tab.to_csv(out, index=False, float_format="%.5g", compression={"method": "gzip", "mtime": 0})
    print(len(tab), "games", np.round(out.stat().st_size / 1e6, 2), "MB")
    print(tab.isna().mean()[lambda s: s > 0].round(3).to_string())


if __name__ == "__main__":
    main(Path(sys.argv[1]))
