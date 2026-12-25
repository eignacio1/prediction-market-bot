"""W180.4: freeze the 2027 MLB challenger's coefficient file, and price a slate from it. Nothing schedules this script;
it writes prices to its own log and places no order.

usage (from the repository root, python with pyarrow):
  PYTHONPATH=src python3 scripts/run_mlb_challenger_2027.py freeze SEASON SIM_DIR OUT_FILE
      tables from seasons before SEASON (2024 on), park from 2015..SEASON-1, game equations on SIM_DIR/full_<y>.npz
      for y = 2025..SEASON-1 (run_players.py output)
  PYTHONPATH=src python3 scripts/run_mlb_challenger_2027.py price DATE FROZEN_FILE SHA256 [LOG_FILE]
  PYTHONPATH=src python3 scripts/run_mlb_challenger_2027.py freeze-v2 V1_FILE V1_SHA256 RESULTS_DIR OUT_FILE
      version 2 (W181.8) beside version 1: the V1 file's tables, the rates chosen in RESULTS_DIR (rate_params.json,
      results.json) refitted on seasons before the V1 file's season, and the expected-lineup models (lineup_models.json)
  PYTHONPATH=src python3 scripts/run_mlb_challenger_2027.py morning DATE V2_FILE SHA256 DAYNIGHT_CSV [LOG_FILE]
      price a slate before any lineup is posted, from days before DATE only
  PYTHONPATH=src python3 scripts/run_mlb_challenger_2027.py posted DATE V2_FILE SHA256 DAYNIGHT_CSV [LOG_FILE]
      the same, once DATE's lineups and starters are out: hitter lines with the same file and level shift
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
from prediction_market_bot.mlb_engine import expected_lineup as el  # noqa: E402
from prediction_market_bot.mlb_engine import pa_rates_v2 as v2  # noqa: E402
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


V2 = "MLB-CH27-v2"
MORNING_LOG = LOG.with_name("MLB-CH27-v2_morning.jsonl")
N_SCN = 40


def _logit_shift(p: float, shift: float) -> float:
    p = min(max(p, 1e-6), 1 - 1e-6)
    return float(1.0 / (1.0 + np.exp(-(np.log(p / (1 - p)) + shift))))


def freeze_v2(v1: Path, v1_sha: str, results: Path, out: Path) -> str:
    old = ch.load_frozen(v1, v1_sha)
    chosen = json.loads((results / "rate_params.json").read_text())  # ledger-read-ok: small committed JSON, read once at freeze
    judged = json.loads((results / "results.json").read_text())  # ledger-read-ok: small committed JSON, read once at freeze
    tests = {(t["line"], t["against"]): t for t in judged["tests"]}
    passed = all(tests[(line, "level_shift")]["adjusted_interval"][1] < 0 for line in ("h1", "k1"))
    pa, games, _, _ = tables()
    past = pa[pa.game_date.dt.year.isin(range(2024, old["season"]))]
    frozen = {k: v for k, v in old.items() if k != "sha256"}
    frozen.update(version=V2, v1_sha256=v1_sha, n_scenarios=N_SCN, lineup=json.loads((results / "lineup_models.json").read_text()))  # ledger-read-ok: small committed JSON, read once at freeze
    if passed:
        frozen["rates"] = v2.season_params(v2.RateHistory(pa, games), past, games, chosen["k_bat"], chosen["k_pit"])
        frozen["shift"] = {}
    else:   # 180.4's rates and length of start, plus the level shift fitted for its version
        frozen["rates"] = {"league": old["league"], "base": [1.0] * pm.NC, "recent": False, "length": "engine",
                           "tto": np.ones((3, pm.NC)).tolist(), "k_bat": [pm.K_B] * pm.NC, "k_pit": [pm.K_P] * pm.NC}
        frozen["shift"] = {"p_" + k: v["shift_logit_on_180_4_fit_2025"] for k, v in judged["lines"].items()}
    sha = ch.write_frozen(out, frozen)
    print(json.dumps({"file": str(out), "sha256": sha, "season": frozen["season"], "rates_v2_used": passed}))
    return sha


def posted_lineups(games: pd.DataFrame, lineups: pd.DataFrame, day: pd.Timestamp) -> dict:
    """{game_pk: (nine[side, 9], opposing starter[side])} for DATE's games with both nines and both starters known."""
    out = {}
    for g in games[(games.game_date == day) & games.home_starter.notna() & games.away_starter.notna()].itertuples():
        lu = lineups[(lineups.game_pk == g.game_pk) & lineups.slot.between(1, 9)].sort_values("slot")
        nine = [lu[lu.team_side == side].batter.astype(int).tolist() for side in ("away", "home")]
        if all(len(x) == 9 for x in nine):
            out[int(g.game_pk)] = (np.array(nine), np.array([int(g.home_starter), int(g.away_starter)]))
    return out


def morning(date: str, path: Path, sha: str, daynight: Path, log: Path = MORNING_LOG, data=None,
            posted: bool = False) -> list:
    """Reads, of DATE itself, only which teams play, the game id and day or night.
    `posted` reprices once the lineups are out: it also reads DATE's nines and starters, and skips games without them."""
    frozen = ch.load_frozen(path, sha)
    if frozen["version"] != V2:
        raise ValueError(f"morning prices need a {V2} file")
    day = pd.Timestamp(date)
    if day.year < frozen["season"]:
        raise ValueError(f"a {frozen['season']} file was fitted on {date[:4]}; it cannot price that season")
    pa, games, lineups = data if data is not None else tables()[:3]
    slate = games.loc[games.game_date == day, ["game_pk", "home_team", "away_team"]].sort_values("game_pk")
    if slate.empty:
        raise ValueError(f"no games on {date} in the store")
    known = posted_lineups(games, lineups, day) if posted else {}
    if posted:
        slate = slate[slate.game_pk.isin(known)]
    pa, games = pa[pa.game_date < day], games[games.game_date < day]
    lineups = lineups[lineups.game_pk.isin(games.game_pk)]
    dn = pd.read_csv(daynight)  # ledger-read-ok: one day/night row per game, a few thousand rows, run by hand
    night = dict(zip(dn.game_pk.astype(int), dn.day_night))
    history, rates = el.History(games, lineups, pa, night), v2.RateHistory(pa, games)
    cum, factor = np.asarray(frozen["transition_cum"]), np.asarray(frozen["home_factor"])
    removal, n, n_scn = np.asarray(frozen["removal"]), frozen["n_sims"], frozen["n_scenarios"]

    rows = []
    for g in slate.itertuples(index=False):
        pk = int(g.game_pk)
        if posted:
            nine, starter = known[pk]
            ids, opp, n_scn = nine[None], starter[None], 1
            read = [{"starter_ids": [starter[s]], "starter_p": [1.0], "cands": list(nine[s]), "p": [1.0] * 9,
                     "nine": nine[s]} for s in (0, 1)]
        else:
            ids, opp, read = el.draw_scenarios(history, g.home_team, g.away_team, day, night.get(pk, "night") == "night",
                                               frozen["lineup"], np.random.default_rng(1818 + pk), n_scn)
        R, bf = v2.price_scenarios(rates, frozen["rates"], ids[None, :n_scn], opp[None, :n_scn],
                                   np.array([g.home_team]), np.array([g.away_team]), np.array([day.to_datetime64()]))
        each = n // n_scn
        d = v2.simulate_scenarios(pt.apply_home(R[0], factor), bf[0], cum, n, 1000 + pk, removal,
                                  np.repeat(np.arange(n_scn), each))
        drawn = np.repeat(ids[:n_scn], each, axis=0)
        teams = {}
        for side, (name, team) in enumerate((("away", g.away_team), ("home", g.home_team))):
            m = read[side]
            starters = sorted(zip(m["starter_ids"], m["starter_p"]), key=lambda x: -x[1])
            hitters = []
            for player, p in sorted(zip(m["cands"], m["p"]), key=lambda x: -x[1]):
                share, lines = v2.given_he_starts(d, drawn, side, player)
                if not share:
                    continue
                hitters.append({"batter_id": int(player), "p_start": round(float(p), 3), "draws": int(round(share * n)),
                                "given_he_starts": {"p_" + k: round(_logit_shift(v, frozen["shift"].get("p_" + k, 0.0)), 4)
                                                    for k, v in lines.items()}})
            teams[name] = {"team": team, "starters": [[int(i), round(float(p), 3)] for i, p in starters[:4]],
                           "likely_nine": [int(x) for x in m["nine"]], "hitters": hitters}
        h, a = d["home_runs"], d["away_runs"]
        rows.append({"version": V2, "sha256": frozen["sha256"], "date": date, "game_pk": pk, "posted": posted, **teams,
                     "game_from_simulation": {"home_win": round(float((h > a).mean()), 4),
                                              "total": round(float((h + a).mean()), 3),
                                              "total_ge_9": round(float((h + a >= 9).mean()), 4)}})
    log.parent.mkdir(parents=True, exist_ok=True)
    with open(log, "a") as f:
        for r in rows:
            f.write(json.dumps(r, sort_keys=True) + "\n")
    print(f"{date}: {len(rows)} games priced {'from posted' if posted else 'before'} lineups -> {log}")
    return rows


def main(argv):
    if len(argv) == 5 and argv[0] == "freeze-v2":
        freeze_v2(Path(argv[1]), argv[2], Path(argv[3]), Path(argv[4]))
        return
    if len(argv) in (5, 6) and argv[0] in ("morning", "posted"):
        morning(argv[1], Path(argv[2]), argv[3], Path(argv[4]), Path(argv[5]) if len(argv) == 6 else MORNING_LOG,
                posted=argv[0] == "posted")
        return
    if len(argv) == 4 and argv[0] == "freeze":
        freeze(int(argv[1]), Path(argv[2]), Path(argv[3]))
    elif len(argv) in (4, 5) and argv[0] == "price":
        price(argv[1], Path(argv[2]), argv[3], Path(argv[4]) if len(argv) == 5 else LOG)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
