"""W175.1 step 2: the TD price for the 2025 NFL rows of scorer_props/rows.csv (SPEC section 1). Run from the repo root.
usage: python3 12_EXPLORATORY/nfl_props_live/td_score.py <passyds_cache dir>"""
import csv, json, resource, sys
from collections import Counter
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from prediction_market_bot.board_draws import legs as L  # noqa: E402
from prediction_market_bot.nfl_engine import board_v3 as B3, draws_adapter as DA, player_layer as PL, v3_players as VP  # noqa: E402
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

N, SEED = 5000, 20261223
HERE = Path(__file__).parent



def safe_out(path):  # local copy of 12_EXPLORATORY/_fence.safe_out; writes only inside this folder
    p, root = Path(path).resolve(), Path(__file__).resolve().parent
    if root != p and root not in p.parents:
        raise PermissionError(f"refusing to write outside {root}: {p}")
    p.parent.mkdir(parents=True, exist_ok=True)
    return p

def price_rows(cache: Path):
    rows = [r for r in csv.DictReader(open(ROOT / "12_EXPLORATORY/scorer_props/rows.csv")) if r["sport"] == "NFL" and r["season"] == "2025"]
    sch = pd.read_parquet(cache / "games.parquet").set_index("game_id")
    layer = PL.load_frozen(ROOT / "models")
    wk = PL.load_week_stats(cache, range(2018, 2026), columns=PL.RUNTIME_COLS)
    rosters, games, out, miss = {}, {}, [], Counter()
    for r in rows:
        games.setdefault(r["game"], []).append(r)
    cond = B3.GameConditions(weather=WeatherContext("none"))
    for gid, rs in sorted(games.items(), key=lambda kv: (int(kv[1][0]["start"]), kv[0])):
        season, week, away, home = gid.split("_")
        s = sch.loc[gid]
        if pd.isna(s.spread_line) or pd.isna(s.total_line):
            miss["no_game_lines"] += len(rs)
            continue
        key = (int(season), int(week))
        print(gid, len(out), flush=True, file=sys.stderr)
        if key not in rosters:
            rosters[key] = DA.roster_asof(layer, wk, *key)
        slots = (VP.team_slots(rosters[key], home), VP.team_slots(rosters[key], away))
        hn, an = B3.simulate(cond, N, SEED, neutral=True)
        hc, ac, tap = VP.simulate_with_players(cond, slots, N, SEED)
        w, _, _ = DA.anchor_weights(hn, an, hc, ac, float(s.spread_line), float(s.total_line))
        arrays = VP.player_arrays(tap, slots)
        pid = {(side, code): p for (side, p), code in VP.player_codes(slots).items()}
        for r in rs:
            lg = L.parse_ticker(r["ticker"].replace("KXNFLANYTD", "KXNFLTD") + "-1")
            if lg.kind != "player":
                miss["unparsed:" + str(lg.reason)] += 1
                continue
            x = arrays.get((lg.side, pid.get((lg.side, lg.player)), "TD"))
            if x is None:
                miss["player_not_in_draws"] += 1
                continue
            hit = x >= 1
            out.append(dict(game=gid, start=int(r["start"]), ticker=r["ticker"], mid=(float(r["bid"]) + float(r["ask"])) / 2,
                            raw=float(hit.mean()), anchored=float((w * hit).sum()), y=float(r["settle"]), played=int(r["played"])))
    return rows, out, miss


def logit(p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def fit_ab(p, y):
    X, beta = np.column_stack([np.ones_like(p), logit(p)]), np.array([0.0, 1.0])
    for _ in range(50):
        q = 1 / (1 + np.exp(-X @ beta))
        beta += np.linalg.solve(X.T @ (X * (q * (1 - q))[:, None]), X.T @ (y - q))
    return beta


def loss(p, y):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def main():
    rows, out, miss = price_rows(Path(sys.argv[1]))
    d = pd.DataFrame(out)
    d.to_csv(safe_out(HERE / "td_priced.csv"), index=False)
    order = {g: i for i, g in enumerate(dict.fromkeys(d.game))}
    d["split"] = ["fit" if order[g] % 2 == 0 else "judge" for g in d.game]
    fit, judge = d[(d.split == "fit") & (d.played == 1)], d[(d.split == "judge") & (d.played == 1)]
    res = dict(rows=len(rows), priced=len(d), missed=dict(miss), games=int(d.game.nunique()), dnp_priced=int((d.played == 0).sum()),
               fit_rows=len(fit), judge_rows=len(judge), judge_games=int(judge.game.nunique()), calib={}, logloss={}, vs_mid={}, mean_p={})
    preds = dict(mid=judge.mid.values, raw=judge.raw.values, anchored=judge.anchored.values)
    for k in ("raw", "anchored"):
        a, b = fit_ab(fit[k].values, fit.y.values)
        res["calib"][k] = dict(a=round(float(a), 4), b=round(float(b), 4))
        preds[k + "_cal"] = 1 / (1 + np.exp(-(a + b * logit(judge[k].values))))
    y, g = judge.y.values, judge.game.values
    for k, p in preds.items():
        ll = loss(p, y)
        res["logloss"][k], res["mean_p"][k] = round(float(ll.mean()), 4), round(float(p.mean()), 4)
        if k != "mid":
            by = {}
            for gk, v in zip(g, ll - loss(preds["mid"], y)):
                by.setdefault(gk, []).append(float(v))
            res["vs_mid"][k] = cluster_bootstrap(by)
    res["base_rate"] = round(float(y.mean()), 4)
    res["peak_rss_mb"] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1024 * 1024 if sys.platform == "darwin" else 1024), 1)
    safe_out(HERE / "td_score.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps(res, default=float))


if __name__ == "__main__":
    main()
