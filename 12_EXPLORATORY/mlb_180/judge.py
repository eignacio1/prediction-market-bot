"""W180.4 step 5, the one judged pass. Equations fit on 2025, judged on 2026 (SPEC.md).

usage: PYTHONPATH=src /usr/bin/python3 12_EXPLORATORY/mlb_180/judge.py SIM_DIR SIM_179_DIR
SIM_DIR holds run_players.py output (old, run, rm, full for 2026; old, rm, full for 2025; old, full for 2024).
Writes results.json and park_table.csv. 2026 Kalshi quotes: THIRD use, description only."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PRICE = HERE.parent / "mlb_price_179"
for p in (HERE, PRICE, HERE.parent):
    sys.path.insert(0, str(p))
from _fence import safe_out  # noqa: E402
import ruler  # noqa: E402
import score  # noqa: E402
from prediction_market_bot.mlb_engine import challenger_2027 as ch  # noqa: E402
from prediction_market_bot.mlb_engine import player_trips as pt  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402

LINES = ("h1", "h2", "tb2", "hr1", "k1")
EPS = 0.00025          # half of one draw in 2,000


def ci(values, keys):
    by = {}
    for k, v in zip(np.asarray(keys).astype(str), np.asarray(values, float)):
        by.setdefault(k, []).append(v)
    return [round(float(x), 5) for x in cluster_bootstrap(by, b=2000)]


def load(sim: Path, variant: str, season: int) -> dict:
    return dict(np.load(sim / f"{variant}_{season}.npz"))


def schedule() -> pd.DataFrame:
    return pd.read_csv(HERE / "schedule_2015_2026.csv.gz")


def season_rows(tab: pd.DataFrame, f: dict, sched: pd.DataFrame, season: int) -> pd.DataFrame:
    """Season table rows with this simulation's means, venue and park term, in the simulation's game order."""
    t = tab.set_index("game_pk")
    keep = np.isin(f["game_pk"], t.index)
    d = t.loc[f["game_pk"][keep]].reset_index()
    d["exp_home"], d["exp_away"] = f["exp_home"][keep], f["exp_away"][keep]
    venue = sched.drop_duplicates("game_pk").set_index("game_pk").venue_id
    d["venue_id"] = d.game_pk.map(venue)
    if d.venue_id.isna().any():
        raise ValueError(f"{int(d.venue_id.isna().sum())} games of {season} not on the schedule")
    d["park_total"] = d.venue_id.map(ch.park_map(ch.park_effects(sched, season))).fillna(0.0)
    d["_i"] = np.flatnonzero(keep)
    return d


# ---------------------------------------------------------------- games

def games(tab, sim, sched):
    rows = {(v, y): season_rows(tab, load(sim, v, y), sched, y) for v in ("rm", "full") for y in (2025, 2026)}
    te = rows["full", 2026]
    ym, yt = (te.home_runs - te.away_runs).to_numpy(float), (te.home_runs + te.away_runs).to_numpy(float)

    preds, eqs = {}, {}
    for name, variant, park in (("declared", "full", True), ("no_park", "full", False),
                                ("no_home_field", "rm", True)):
        eqs[name] = ch.fit_game_equations(rows[variant, 2025], park)
        preds[name] = ch.game_means(eqs[name], rows[variant, 2026])
    base = tab[tab.game_date.str[:4].isin(["2025", "2026"])]
    tr, te0 = base[base.game_date.str[:4] == "2025"], base.set_index("game_pk").loc[te.game_pk].reset_index()
    a = te0.old_exp_home - te0.old_exp_away, te0.old_exp_home + te0.old_exp_away
    preds["level_shift"] = (
        (a[0] + (tr.home_runs - tr.away_runs).mean() - (tr.old_exp_home - tr.old_exp_away).mean()).to_numpy(),
        (a[1] + (tr.home_runs + tr.away_runs).mean() - (tr.old_exp_home + tr.old_exp_away).mean()).to_numpy())
    d179 = [ruler.an.fit_predict(tr, te0, ["rating", "starter_k"])[k][0] for k in (0, 1)]
    preds["w179_5"] = tuple(d179)
    preds["engine_as_is"] = (a[0].to_numpy(), a[1].to_numpy())

    se = {n: ((ym - m) ** 2, (yt - t) ** 2) for n, (m, t) in preds.items()}
    out = {n: {"margin_se": round(float(m.mean()), 4), "total_se": round(float(t.mean()), 4),
               "sum_se": round(float((m + t).mean()), 4)} for n, (m, t) in se.items()}
    total = lambda n: se[n][0] + se[n][1]  # noqa: E731
    out["declared_minus"] = {n: ci(total("declared") - total(n), te.game_date) for n in se if n != "declared"}
    out["park_total_se_diff"] = ci(se["declared"][1] - se["no_park"][1], te.game_date)
    out["games"] = len(te)
    return out, te, preds, eqs, rows


def home_rate(tab, sim, sched, eqs):
    out = {}
    for season in (2024, 2025, 2026):
        f = load(sim, "full", season)
        d = season_rows(tab, f, sched, season)
        won = (d.home_runs > d.away_runs).to_numpy(float)
        h, a = np.indices(f["hist"].shape[1:])
        hist = f["hist"][d._i.to_numpy()]
        raw = hist[:, h > a].sum(1) / hist.sum((1, 2))
        old = load(sim, "old", season)
        oh = old["hist"][np.isin(old["game_pk"], d.game_pk)]
        m, t = ch.game_means(eqs["declared"], d)
        tilted = np.array([pt.tilt(x, mm, tt)[h > a].sum() for x, mm, tt in zip(hist, m, t)])
        out[str(season)] = {"games": len(d), "real": round(float(won.mean()), 4),
                            "old_sim": round(float((oh[:, h > a].sum(1) / oh.sum((1, 2))).mean()), 4),
                            "sim_with_home_field": round(float(raw.mean()), 4),
                            "priced": round(float(tilted.mean()), 4),
                            "sim_minus_real_ci": ci(raw - won, d.game_date),
                            "priced_minus_real_ci": ci(tilted - won, d.game_date)}
    return out


# ---------------------------------------------------------------- hitters

def logit(p):
    p = np.clip(p, EPS, 1 - EPS)
    return np.log(p / (1 - p))


def inv(z):
    return 1.0 / (1.0 + np.exp(-z))


def level_shift(p, y) -> float:
    z, lo, hi = logit(p), -2.0, 2.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if inv(z + mid).mean() < y.mean() else (lo, mid)
    return (lo + hi) / 2


def loss(p, y):
    p = np.clip(p, EPS, 1 - EPS)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def hitters(sim, real):
    frames = {v: score.hitter_frame(load(sim, v, 2026), real) for v in ("old", "run", "rm", "full")}
    past = pd.concat([score.hitter_frame(load(sim, "old", y), real) for y in (2024, 2025)], ignore_index=True)
    d = frames["full"]
    for v, f in frames.items():
        if not (f[["game_pk", "batter"]].to_numpy() == d[["game_pk", "batter"]].to_numpy()).all():
            raise ValueError(f"rows of {v} are not the rows of full")
    out = {"rows": len(d)}
    for line in LINES:
        y = d["y_" + line].to_numpy()
        preds = {v: f["p_" + line].to_numpy() for v, f in frames.items()}
        preds["level_shift"] = inv(logit(preds["old"]) + level_shift(past["p_" + line].to_numpy(),
                                                                     past["y_" + line].to_numpy()))
        row = {"real": round(float(y.mean()), 4)}
        for name, p in preds.items():
            row[name] = {"p": round(float(p.mean()), 4), "bias_ci": ci(p - y, d.game_date),
                         "log_loss": round(float(loss(p, y).mean()), 5)}
        for name in ("old", "level_shift", "run", "rm"):
            row[f"full_minus_{name}_log_loss"] = ci(loss(preds["full"], y) - loss(preds[name], y), d.game_date)
        out[line] = row
    return out


def adds_up(sim, real):
    """Hitters against the team (M6): per team-game, the nine spots' simulated PA and hits against the real box."""
    f = load(sim, "full", 2026)
    d = score.hitter_frame(f, real)
    team = real.groupby("game_pk")[["h", "n_pa"]].sum()
    pa_sim = f["exp_pa_all"].sum((1, 2)).mean() / 2
    pa_real = team.n_pa.reindex(f["game_pk"]).mean() / 2
    by_spot = d.groupby("slot")[["exp_pa", "real_pa", "exp_h", "real_h"]].mean().round(3)
    return {"team_pa_sim": round(float(pa_sim), 3), "team_pa_real": round(float(pa_real), 3),
            "starter_pa": [round(float(d.exp_pa.mean()), 3), round(float(d.real_pa.mean()), 3)],
            "starter_hits": [round(float(d.exp_h.mean()), 3), round(float(d.real_h.mean()), 3)],
            "starter_tb": [round(float(d.exp_tb.mean()), 3), round(float(d.real_tb.mean()), 3)],
            "by_spot": by_spot.to_dict("index")}


def strikeouts(sim, real):
    """Why strikeouts 1+ stays high once trips are right: the rate per PA, starters only."""
    d = score.hitter_frame(load(sim, "full", 2026), real)
    k = real.k.reindex(pd.MultiIndex.from_frame(d[["game_pk", "batter"]])).to_numpy()
    old = score.hitter_frame(load(sim, "old", 2026), real)
    return {"real_k_per_pa": round(float(k.sum() / d.real_pa.sum()), 4),
            "real_h_per_pa": round(float(d.real_h.sum() / d.real_pa.sum()), 4),
            "sim_h_per_pa": round(float(d.exp_h.sum() / d.exp_pa.sum()), 4),
            "old_p_k1": round(float(old.p_k1.mean()), 4)}


# ---------------------------------------------------------------- Kalshi (description)

def kalshi(tab, sim, sim179, te, preds):
    z = np.load(sim179 / "sim_hist.npz")
    d = te[["game_pk", "game_date", "home_team", "venue_id", "park_total"]].copy()
    keyed = tab.set_index("game_pk").loc[te.game_pk].reset_index()
    d["kal_margin"], d["kal_total"] = ruler.kalshi_runs(keyed, z)
    seen = d.kal_total.notna().to_numpy()
    names = ("engine_as_is", "w179_5", "declared", "no_park")
    out = {"games": int(seen.sum()), "rms_runs": {}, "by_park": {}}
    for n in names:
        out["rms_runs"][n] = {lab: round(float(np.sqrt(np.nanmean((preds[n][i] - d["kal_" + lab]) ** 2))), 3)
                              for i, lab in enumerate(("margin", "total"))}
    g = d[seen].copy()
    for n in names:
        g[n] = g.kal_total - preds[n][1][seen]
    for park, x in g.groupby("home_team"):
        out["by_park"][park] = {"games": len(x), "park_term": round(float(x.park_total.mean()), 2),
                                **{n: round(float(x[n].mean()), 2) for n in names}}
    out["rms_of_park_mean_gap"] = {n: round(float(np.sqrt(np.mean([v[n] ** 2 for v in out["by_park"].values()]))), 3)
                                   for n in names}

    q = pd.read_csv(HERE.parent / "tree_refit_mlb/quotes.csv.gz")
    q = q[(q.hrs == 0) & (q.date > ruler.SPLIT) & (q.date < "2026-11-01")]
    f = load(sim, "full", 2026)
    hist = {int(p): f["hist"][i] for i, p in enumerate(f["game_pk"])}
    brier = {}
    for fam, kinds in (("winner", ["winner"]), ("total", ["total_8", "total_9", "total_10"])):
        x = q[q.kind.isin(kinds) & q.game_pk.isin(te.game_pk)]
        h, a = np.indices((pt.CAP + 1, pt.CAP + 1))
        ps = {}
        for n in ("declared", "no_park", "w179_5"):
            means = dict(zip(te.game_pk, zip(*preds[n])))
            dist = {pk: pt.tilt(hist[pk], *means[pk]) for pk in x.game_pk.unique()}
            ps[n] = np.array([dist[r.game_pk][h > a].sum() if r.kind == "winner"
                              else dist[r.game_pk][h + a >= int(r.kind[6:])].sum() for r in x.itertuples()])
        ps["kalshi_mid"] = ((x.bid + x.ask) / 2).to_numpy()
        brier[fam] = {"rows": len(x), **{n: round(float(((p - x.y) ** 2).mean()), 5) for n, p in ps.items()}}
    out["brier_after_0715"] = brier
    return out


def main(sim: Path, sim179: Path):
    tab = pd.read_csv(PRICE / "season_table_mlb.csv.gz")
    tab = tab[tab.game_date < "2026-11-01"].reset_index(drop=True)
    sched = schedule()
    real = score.outcomes(pd.read_parquet(score.T / "pa.parquet"))
    g, te, preds, eqs, _ = games(tab, sim, sched)
    res = {"games_2026": g, "equations": eqs, "home_win": home_rate(tab, sim, sched, eqs),
           "hitters_2026": hitters(sim, real), "adds_up_2026": adds_up(sim, real),
           "strikeouts": strikeouts(sim, real), "kalshi_third_use": kalshi(tab, sim, sim179, te, preds)}
    names = sched.drop_duplicates("venue_id", keep="last").set_index("venue_id").venue
    park = pd.concat([ch.park_effects(sched, y).assign(priced_season=y) for y in (2025, 2026, 2027)])
    park.insert(1, "venue", park.venue_id.map(names))
    park.to_csv(safe_out(HERE / "park_table.csv"), index=False, float_format="%.4f")
    safe_out(HERE / "results.json").write_text(json.dumps(res, indent=1))
    print(json.dumps({k: v for k, v in res.items() if k != "equations"}, indent=1))
    print({n: [e["margin"], e["total"]] for n, e in eqs.items()})


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
