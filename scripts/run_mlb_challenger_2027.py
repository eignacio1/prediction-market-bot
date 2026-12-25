"""W180.4: freeze the 2027 MLB challenger's coefficient file, and price a slate from it. Nothing schedules this script;
it writes prices to its own log and places no order.

usage (from the repository root, python with pyarrow):
  PYTHONPATH=src python3 scripts/run_mlb_challenger_2027.py freeze SEASON SIM_DIR OUT_FILE
      tables from seasons before SEASON (2024 on), park from 2015..SEASON-1, game equations on SIM_DIR/full_<y>.npz
      for y = 2025..SEASON-1 (run_players.py output)
  PYTHONPATH=src python3 scripts/run_mlb_challenger_2027.py price DATE FROZEN_FILE SHA256 [LOG_FILE]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.mlb_engine import challenger_2027 as ch  # noqa: E402
from prediction_market_bot.mlb_engine import pa_model as pm  # noqa: E402
from prediction_market_bot.mlb_engine import player_trips as pt  # noqa: E402
from prediction_market_bot.mlb_engine import team_form_mlb as tf  # noqa: E402
from prediction_market_bot.mlb_engine.sim import simulate  # noqa: E402

STORE = Path.home() / "mlb_store/tables"
SCHEDULE = ROOT / "12_EXPLORATORY/mlb_180/schedule_2015_2026.csv.gz"
LOG = ROOT / "exp_output/MLB_CHALLENGER_2027" / ch.LOG_NAME
FEATURES = ("r_off_h", "r_off_a", "r_def_h", "r_def_a", "d_k_h", "d_k_a")


def tables():
    # ledger-read-ok: columnar season tables, manual offline runner, never a ledger
    return [pd.read_parquet(STORE / f"{n}.parquet") for n in ("pa", "games", "lineups", "pitches")]


def margins(pitches: pd.DataFrame, b: pd.DataFrame) -> np.ndarray:
    """Batting side's lead at the first pitch of each PA of `b`."""
    first = pitches.sort_values("pitch_number").drop_duplicates(["game_pk", "at_bat_number"])
    m = b[["game_pk", "at_bat_number", "home"]].merge(
        first[["game_pk", "at_bat_number", "home_score", "away_score"]], how="left", on=["game_pk", "at_bat_number"])
    diff = (m.home_score - m.away_score).fillna(0).to_numpy()
    return np.where(m.home.to_numpy() == 1, diff, -diff)


def features(games: pd.DataFrame, pa: pd.DataFrame, pitches: pd.DataFrame) -> pd.DataFrame:
    """Each side's moving rating and its starter's recent strikeout change, as known before each game."""
    rating = tf.moving_rating(tf.team_games(pa))
    chg = tf.starter_change(tf.pitcher_games(pitches, games))
    d = games[["game_pk", "home_team", "away_team", "home_starter", "away_starter"]]
    for side, s in (("home", "h"), ("away", "a")):
        r = rating.rename(columns={"team": f"{side}_team", "r_off": f"r_off_{s}", "r_def": f"r_def_{s}"})
        c = chg[["game_pk", "pitcher", "d_k"]].rename(columns={"pitcher": f"{side}_starter", "d_k": f"d_k_{s}"})
        d = d.merge(r, on=["game_pk", f"{side}_team"], how="left").merge(c, on=["game_pk", f"{side}_starter"], how="left")
    return d


def freeze(season: int, sims: Path, out: Path) -> str:
    pa, games, _, pitches = tables()
    years = range(2024, season)
    past = pa[pa.game_date.dt.year.isin(years)]
    prepped = pm.prep(past)
    trans = tf.pa_transitions(pitches)
    b = pt.batting_pa(past)
    sched = pd.read_csv(SCHEDULE)
    effects = ch.park_effects(sched, season)
    park = ch.park_map(effects)

    feats = features(games, pa, pitches).set_index("game_pk")
    final = sched.drop_duplicates("game_pk").set_index("game_pk")
    rows = []
    for y in range(2025, season):
        # ledger-read-ok: one season's simulation arrays, manual offline freeze step
        f = np.load(sims / f"full_{y}.npz")
        d = feats.loc[f["game_pk"]].reset_index()
        d["exp_home"], d["exp_away"] = f["exp_home"], f["exp_away"]
        seen = ch.park_map(ch.park_effects(sched, y))
        d["park_total"] = final.venue_id.reindex(d.game_pk).map(seen).fillna(0.0).to_numpy()
        for c in ("home_runs", "away_runs"):
            d[c] = final[c].reindex(d.game_pk).to_numpy()
        rows.append(d)
    d = pd.concat(rows, ignore_index=True)
    if d[["home_runs", "away_runs", "r_off_h", "r_off_a"]].isna().any().any():
        raise ValueError("a fit game has no score or no rating")
    frozen = {"version": ch.VERSION, "season": season, "tables_from": [min(years), max(years)],
              "n_sims": ch.N_SIMS,
              "league": pm.fit_league(prepped).tolist(),
              "transition_cum": tf.transition_cum(trans[trans.game_date.dt.year.isin(years)]).tolist(),
              "removal": pt.removal_table(b, margins(pitches, b)).tolist(),
              "home_factor": pt.home_factor(prepped).tolist(),
              "park": {str(k): v for k, v in park.items()},
              "equations": ch.fit_game_equations(d),
              # the same equations without the park term, so the forward log can say what park added
              "equations_no_park": ch.fit_game_equations(d, park=False)}
    sha = ch.write_frozen(out, frozen)
    print(json.dumps({"file": str(out), "sha256": sha, "season": season, "equations": frozen["equations"]}))
    return sha


def price(date: str, path: Path, sha: str, log: Path = LOG) -> list:
    frozen = ch.load_frozen(path, sha)
    day = pd.Timestamp(date)
    if day.year < frozen["season"]:
        raise ValueError(f"a {frozen['season']} file was fitted on {date[:4]}; it cannot price that season")
    pa, games, lineups, pitches = tables()
    slate = games[games.game_date == day]
    if slate.empty:
        raise ValueError(f"no games on {date} in the store")
    hist = pm.PAHistory(pa[pa.game_date < day], games[games.game_date < day])
    inp = pm.game_inputs(slate, lineups, hist, np.asarray(frozen["league"]))
    feats = features(games[games.game_date <= day], pa[pa.game_date <= day],
                     pitches[pitches.game_date <= day]).set_index("game_pk")
    venue = pd.read_csv(SCHEDULE).drop_duplicates("game_pk").set_index("game_pk").venue_id
    cum, factor = np.asarray(frozen["transition_cum"]), np.asarray(frozen["home_factor"])
    coef_t = frozen["equations"]["total"]

    rows = []
    for i, pk in enumerate(inp["game_pk"]):
        pk = int(pk)
        game = {**{k: float(np.nan_to_num(feats.at[pk, k])) for k in FEATURES}, "venue_id": int(venue[pk])}
        seed, n = 1000 + pk, frozen["n_sims"]
        new = ch.price_game(frozen, inp["P"][i], inp["bf_mean"][i], game, seed, n)
        old = simulate(inp["P"][i], inp["bf_mean"][i], n, seed)
        full_trips = pt.simulate_players(pt.apply_home(inp["P"][i], factor), inp["bf_mean"][i], cum, n, seed)
        old_total = float((old["home_runs"] + old["away_runs"]).mean())
        sim_total = new["sim_home"] + new["sim_away"]
        hitters = []
        for s, side in enumerate(("away", "home")):
            for k in range(9):
                hitters.append({
                    "side": side, "spot": k + 1, "batter_id": int(inp["batter_id"][i, s, k]),
                    "old": {"p_h1": round(float((old["hits"][:, s, k] >= 1).mean()), 4),
                            "p_k1": round(float((old["ks"][:, s, k] >= 1).mean()), 4)},
                    "runners_and_home": {"p_h1": round(float((full_trips["hits"][:, s, k] >= 1).mean()), 4)},
                    "new": {x: round(float(new["hitters"][x][s, k]), 4) for x in ch.LINES},
                    "trips": [round(float(full_trips["pa"][:, s, k].mean()), 2),
                              round(float(new["hitters"]["exp_pa"][s, k]), 2)]})
        flat = {**frozen, "equations": frozen["equations_no_park"]}
        no_park = ch.price_game(flat, inp["P"][i], inp["bf_mean"][i], game, seed, n)
        rows.append({
            "version": frozen["version"], "sha256": frozen["sha256"], "date": date, "game_pk": pk,
            "home": inp["home_team"][i], "away": inp["away_team"][i],
            "old": {"total": round(old_total, 3), "margin": round(float((old["home_runs"] - old["away_runs"]).mean()), 3),
                    "home_win": round(float((old["home_runs"] > old["away_runs"]).mean()), 4)},
            "new": {"total": round(new["total"], 3), "margin": round(new["margin"], 3),
                    "home_win": round(new["prices"]["home_win"], 4)},
            "no_park": {"total": round(no_park["total"], 3), "total_ge_9": round(no_park["prices"]["total_ge_9"], 4)},
            "why_total": {"simulation": round(sim_total - old_total, 3),
                          "park": round(coef_t[-1] * new["park_total"], 3),
                          "rating_starter_and_level": round(new["total"] - sim_total - coef_t[-1] * new["park_total"], 3)},
            "prices": {k: round(v, 4) for k, v in new["prices"].items()}, "hitters": hitters})
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "a") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print(f"{date}: {len(rows)} games -> {log}")
    return rows


def main(argv):
    if len(argv) == 4 and argv[0] == "freeze":
        freeze(int(argv[1]), Path(argv[2]), Path(argv[3]))
    elif len(argv) in (4, 5) and argv[0] == "price":
        price(argv[1], Path(argv[2]), argv[3], Path(argv[4]) if len(argv) == 5 else LOG)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
