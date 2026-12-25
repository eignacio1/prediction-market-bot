"""W179.2 step 4 (SPEC.md). ``fit`` learns every coefficient on 2023-24 and 2024-25 and freezes FIT.json; ``judge``
scores 2025-26 with it. One multiplicative term per filter on the engine mean: log mu = log mu0 + b*x."""
from __future__ import annotations

import argparse
import collections
import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nba_shot_matchup"))
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
import run as R  # noqa: E402  (W177.6: loader, 4 h injury report, roles, priced points)
from prediction_market_bot.quant.multiplicity import holm  # noqa: E402
from prediction_market_bot.quant.variance import clustered_mean  # noqa: E402

SM, F = R.SM, R.F
STATS = ("points", "rebounds", "assists", "threes")
LINES = {"points": (10, 15, 20, 25), "rebounds": (4, 6, 8, 10), "assists": (2, 4, 6, 8), "threes": (1, 2, 3, 4)}
FIT, JUDGE = (2024, 2025), 2026
TEAM_K, SHOT_K, OFF_K = 20.0, 1500.0, 20.0          # fixed shrinkage: games, shots, games
RATE_K = (25, 50, 100, 200, 400, 800)               # minutes of prior on the rate; chosen on the fit seasons
TYPES = ("midrange", "spacer", "rim", "balanced", "unknown")


def build(store: Path):
    shots, box, sch, codes = R.load(store)
    outs = R.pretip_outs(store)
    off = pd.concat([pd.read_parquet(f, columns=["game_id", "official_id"])
                     for f in sorted((store / "officials").glob("*.parquet"))])
    crews = {str(g): sorted(set(v)) for g, v in off.groupby(off.game_id.astype(str)).official_id}
    home, away = dict(zip(sch.game_id, sch.home_team_id)), dict(zip(sch.game_id, sch.away_team_id))
    shot_by_game = collections.defaultdict(list)
    for r in shots[["game_id", "team_id", "person_id", "zone", "make"]].itertuples(index=False):
        shot_by_game[r.game_id].append(r)
    names = box.drop_duplicates("person_id", keep="last").set_index("person_id").name.to_dict()

    defence, officials, player_zones = {}, {}, {}   # per season; a read adds the previous season to this one
    role_rate, rows = {}, []
    for season in (2023,) + FIT + (JUDGE,):
        defence[season] = collections.defaultdict(collections.Counter)
        officials[season] = collections.defaultdict(list)
        player_zones[season] = collections.defaultdict(collections.Counter)
        ro_prev = R.roles(box, f"{season - 1}-09-01") if season > 2023 else {}
        hist = collections.defaultdict(lambda: collections.defaultdict(list))
        scored, allowed = collections.defaultdict(list), collections.defaultdict(list)
        totals, n_tot = collections.Counter(), 0
        cur = box[box.season == season]
        for date, day in cur.groupby("date", sort=True):
            print(season, date, end="\r", file=sys.stderr)
            prev = defence.get(season - 1, {})
            league = collections.Counter()
            for c in list(prev.values()) + list(defence[season].values()):
                league.update(c)
            ro = R.roles(box, date)
            for (gid, team), g in day.groupby(["game_id", "team_id"], sort=True):
                if season == 2023:
                    break
                h = hist[team]
                mean = lambda p, c: float(np.mean([r[c] for r in h[p]]))
                ros = [(mean(p, "min"), p) for p, v in h.items() if len(v) >= 4 and mean(p, "min") >= 10]
                ros = [p for _, p in sorted(ros, key=lambda x: (-x[0], x[1]))[:10]]
                if not ros or not league["games"]:
                    continue
                opp = away[gid] if home[gid] == team else home[gid]
                actual = {r.person_id: r for r in g.itertuples()}
                base = {s: [mean(p, s) for p in ros] for s in STATS}
                base["points"] = R.priced_points(base["points"], scored[team], allowed[opp], home[gid] == team)
                ros_names = [names[p] for p in ros]
                game_outs = outs.get(str(gid), frozenset())
                is_out = {p: R.listed_out(n, game_outs, ros_names) for p, n in zip(ros, ros_names)}
                smin = {p: mean(p, "min") for p in ros}
                vac = sum(smin[p] for p in ros if is_out[p])
                avail = sum(smin[p] for p in ros if not is_out[p])

                # (b) the opponent: previous season + this season's earlier days, shrunk to the league
                d = collections.Counter(prev.get(opp, {}))
                d.update(defence[season].get(opp, {}))
                lg = lambda num, den: league[num] / league[den]
                per = lambda num, den, k: (d[num] + k * lg(num, den)) / (d[den] + k) / lg(num, den)
                x_opp = {"points": math.log(per("xpts", "fga", SHOT_K)),
                         "threes": math.log(per("tpa", "games", TEAM_K)),
                         "rebounds": math.log(per("miss", "games", TEAM_K)),
                         "assists": math.log(per("ast", "fgm", TEAM_K * 40))}
                # (d) the crew
                crew = crews.get(str(gid), [])
                x_crew = {}
                for s in STATS:
                    vals = []
                    for o in crew:
                        v = [r[s] for r in officials.get(season - 1, {}).get(o, [])] + [r[s] for r in officials[season].get(o, [])]
                        vals.append(sum(v) / (len(v) + OFF_K))
                    x_crew[s] = float(np.mean(vals)) if vals else 0.0

                for i, p in enumerate(ros):
                    a = actual.get(p)
                    if is_out[p] or a is None:
                        continue
                    share = smin[p] / avail
                    role = ro.get(p) or "F"
                    same = sum(smin[q] for q in ros if is_out[q] and (ro.get(q) or "F") == role)
                    z = collections.Counter(player_zones.get(season - 1, {}).get(p, {}))   # (c)
                    z.update(player_zones[season].get(p, {}))
                    mins = [r["min"] for r in h[p]]
                    row = dict(season=season, game=gid, date=date, player=p, min=a.min, role=role,
                               type=SM.diet_type(z), f1=smin[p], f2=float(np.mean(mins[-5:])), f3=vac * share, f4=same,
                               vacated=vac, sum_min=float(sum(mins)))
                    for j, s in enumerate(STATS):
                        row[f"y_{s}"] = float((a.points, a.rebounds_total, a.assists, a.three_pointers_made)[j])
                        row[f"mu0_{s}"] = float(base[s][i])
                        row[f"sum_{s}"] = float(sum(r[s] for r in h[p]))
                        row[f"role_{s}"] = role_rate.get(season - 1, {}).get((role, s), 0.0)
                        row[f"xopp_{s}"] = x_opp[s]
                        row[f"xcrew_{s}"] = x_crew[s]
                    rows.append(row)

            # after the day: everything tonight joins the past
            for gid, g in day.groupby("game_id", sort=True):
                tot = {"points": g.points.sum(), "rebounds": g.rebounds_total.sum(), "assists": g.assists.sum(),
                       "threes": g.three_pointers_made.sum()}
                if n_tot:
                    res = {s: math.log(max(tot[s], 1) / (totals[s] / n_tot)) for s in STATS}
                    for o in crews.get(str(gid), []):
                        officials[season][o].append(res)
                totals.update(tot)
                n_tot += 1
                sh = shot_by_game.get(gid, [])
                for t in (home[gid], away[gid]):
                    theirs = [s for s in sh if s.team_id != t]          # shots taken against t
                    c = defence[season][t]
                    c["games"] += 1
                    c["fga"] += len(theirs)
                    c["fgm"] += sum(s.make for s in theirs)
                    c["xpts"] += sum(s.make * (3 if s.zone in ("corner3", "above_break3") else 2) for s in theirs)
                    c["tpa"] += sum(s.zone in ("corner3", "above_break3") for s in theirs)
                    c["miss"] += sum(1 - s.make for s in sh)
                    c["ast"] += g.assists[g.team_id != t].sum()
                for s in sh:
                    player_zones[season][s.person_id][s.zone] += 1
            for (gid, team), v in day.groupby(["game_id", "team_id"]).points.sum().items():
                scored[team].append(float(v))
                allowed[away[gid] if home[gid] == team else home[gid]].append(float(v))
            for r in day.itertuples():
                hist[r.team_id][r.person_id].append(
                    {"min": r.min, "points": float(r.points), "rebounds": float(r.rebounds_total),
                     "assists": float(r.assists), "threes": float(r.three_pointers_made)})
        g = cur.assign(role=cur.person_id.map(R.roles(box, f"{season}-09-01")).fillna("F")).groupby("role")[
            ["points", "rebounds_total", "assists", "three_pointers_made", "min"]].sum()
        col = dict(zip(STATS, ("points", "rebounds_total", "assists", "three_pointers_made")))
        role_rate[season] = {(ro_, s): float(g.loc[ro_, col[s]] / g.loc[ro_, "min"]) for ro_ in g.index for s in STATS}
        del ro_prev
    return pd.DataFrame(rows)


# ----- price and score -----

def p_over(mu: np.ndarray, r: float, stat: str) -> np.ndarray:
    return np.stack([R.nb_tail(mu, r, line) for line in LINES[stat]], axis=1)


def logloss(d: pd.DataFrame, stat: str, mu: np.ndarray, r: float) -> np.ndarray:
    p = p_over(mu, r, stat)
    hit = d[f"y_{stat}"].to_numpy()[:, None] >= np.array(LINES[stat])[None, :]
    return -np.where(hit, np.log(p), np.log1p(-p)).mean(axis=1)


def best_b(d, stat, mu, x, r, lo=-4.0, hi=4.0) -> float:
    """Golden-section on the judged score itself (one dimension, convex enough in b)."""
    f = lambda b: logloss(d, stat, mu * np.exp(b * x), r).mean()
    g = (5 ** 0.5 - 1) / 2
    a, b = lo, hi
    for _ in range(40):
        c1, c2 = b - g * (b - a), a + g * (b - a)
        a, b = (a, c2) if f(c1) < f(c2) else (c1, b)
    return float((a + b) / 2)


def minutes(d, coef) -> np.ndarray:
    X = np.column_stack([np.ones(len(d)), d.f1, d.f2, d.f3, d.f4])
    return np.clip(X @ np.array(coef), 1.0, 44.0)


def x_minutes(d, stat, exp_min, k) -> np.ndarray:
    rate = (d[f"sum_{stat}"] + k * d[f"role_{stat}"]) / (d.sum_min + k)
    return np.log(np.maximum(rate * exp_min, 0.05) / np.maximum(d[f"mu0_{stat}"], 0.05)).to_numpy()


def arms(d, fit) -> dict:
    """{stat: {arm: mean}} for B0, B1 (minutes) and B1 + each other filter."""
    em = minutes(d, fit["minutes"])
    out = {}
    for s in STATS:
        f = fit[s]
        mu0 = np.maximum(d[f"mu0_{s}"].to_numpy(), 0.05)
        mu1 = mu0 * np.exp(f["b_a"] * x_minutes(d, s, em, f["k"]))
        c = np.exp(d["type"].map(f["b_type"]).to_numpy() + d.role.map(f["b_role"]).fillna(0).to_numpy())
        out[s] = {"B0": mu0, "a": mu1, "b": mu1 * np.exp(f["b_b"] * d[f"xopp_{s}"].to_numpy()), "c": mu1 * c,
                  "d": mu1 * np.exp(f["b_d"] * d[f"xcrew_{s}"].to_numpy()),
                  "b_vs0": mu0 * np.exp(f["b0_b"] * d[f"xopp_{s}"].to_numpy()),
                  "d_vs0": mu0 * np.exp(f["b0_d"] * d[f"xcrew_{s}"].to_numpy())}
    return out


def do_fit(d: pd.DataFrame) -> dict:
    d = d[d.season.isin(FIT)].reset_index(drop=True)
    X = np.column_stack([np.ones(len(d)), d.f1, d.f2, d.f3, d.f4])
    coef = np.linalg.lstsq(X, d["min"].to_numpy(), rcond=None)[0]
    fit = {"minutes": [float(c) for c in coef], "rows": int(len(d))}
    em = minutes(d, fit["minutes"])
    for s in STATS:
        mu0 = np.maximum(d[f"mu0_{s}"].to_numpy(), 0.05)
        y = d[f"y_{s}"].to_numpy()
        r = float((mu0 ** 2).sum() / max(((y - mu0) ** 2 - mu0).sum(), 1e-9))
        sse = {}
        for k in RATE_K:
            rate = (d[f"sum_{s}"] + k * d[f"role_{s}"]) / (d.sum_min + k)
            sse[k] = float(((y - rate * em) ** 2).sum())
        k = min(sse, key=sse.get)
        x = x_minutes(d, s, em, k)
        b_a = best_b(d, s, mu0, x, r)
        mu1 = mu0 * np.exp(b_a * x)
        xo, xc = d[f"xopp_{s}"].to_numpy(), d[f"xcrew_{s}"].to_numpy()
        b_type, b_role = {t: 0.0 for t in TYPES}, {t: 0.0 for t in SM.ROLES}
        for _ in range(3):                                      # coordinate steps over the dummies
            for col, table, other, other_col in (("type", b_type, b_role, "role"), ("role", b_role, b_type, "type")):
                base = mu1 * np.exp(d[other_col].map(other).fillna(0).to_numpy())
                for key in table:
                    m = (d[col] == key).to_numpy()
                    if m.sum() > 100:
                        table[key] = best_b(d[m], s, base[m], np.ones(m.sum()), r, -1.0, 1.0)
        fit[s] = {"r": r, "k": k, "b_a": b_a, "b_b": best_b(d, s, mu1, xo, r), "b_d": best_b(d, s, mu1, xc, r),
                  "b0_b": best_b(d, s, mu0, xo, r), "b0_d": best_b(d, s, mu0, xc, r), "b_type": b_type, "b_role": b_role}
    return fit


def cell(diff: np.ndarray, games) -> dict:
    c = clustered_mean(diff.tolist(), games)
    mean, se = c["mean"], c["se"]
    return {"mean": mean, "se": se, "lo90": mean - 1.645 * se, "hi90": mean + 1.645 * se,
            "p": math.erfc(abs(mean / se) / math.sqrt(2)) if se > 0 else 1.0, "mde": 2.8 * se}


def do_judge(d: pd.DataFrame, fit: dict) -> dict:
    d = d[d.season == JUDGE].reset_index(drop=True)
    mus = arms(d, fit)
    loss = {s: {a: logloss(d, s, mu, fit[s]["r"]) for a, mu in mus[s].items()} for s in STATS}
    games = d.game.tolist()
    em = minutes(d, fit["minutes"])
    out = {"rows": int(len(d)), "games": int(d.game.nunique()),
           "rows_with_a_teammate_out": int((d.vacated > 0).sum()),
           "minutes_mae": {"season_mean": float(np.abs(d["min"] - d.f1).mean()), "expected": float(np.abs(d["min"] - em).mean())},
           "B0_logloss": {s: float(loss[s]["B0"].mean()) for s in STATS}, "filters": {}}
    for arm, base in (("a", "B0"), ("b", "a"), ("c", "a"), ("d", "a")):
        diff = {s: loss[s][arm] - loss[s][base] for s in STATS}
        out["filters"][arm] = {"primary": cell(sum(diff.values()) / len(STATS), games),
                               "per_stat": {s: cell(diff[s], games) for s in STATS}}
    for row, adj in zip(out["filters"].values(), holm([v["primary"]["p"] for v in out["filters"].values()])):
        row["holm"] = adj
        row["earned"] = bool(adj["reject"] and row["primary"]["mean"] < 0)
    out["a_teammate_out_rows"] = cell(sum(loss[s]["a"] - loss[s]["B0"] for s in STATS)[d.vacated > 0] / 4,
                                      d.game[d.vacated > 0].tolist())
    out["against_B0_report_only"] = {a: cell(sum(loss[s][a] - loss[s]["B0"] for s in STATS) / 4, games)
                                     for a in ("b_vs0", "d_vs0")}
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("step", choices=["fit", "judge"])
    ap.add_argument("--store", required=True)
    ap.add_argument("--cache", required=True, help="player-game rows, built once")
    ap.add_argument("--commit", default="")
    a = ap.parse_args()
    cache = Path(a.cache)
    if cache.exists():
        d = pd.read_pickle(cache)
    else:
        d = build(Path(a.store))
        try:
            d.to_pickle(safe_out(cache))
        except PermissionError:  # outside 12_EXPLORATORY: rebuild next run, write nothing there
            pass
    stamp = {"command": f"score.py {a.step}", "commit": a.commit,
             "rows_sha256": hashlib.sha256(pd.util.hash_pandas_object(d, index=False).values.tobytes()).hexdigest()[:16]}
    if a.step == "fit":
        out, path = do_fit(d), HERE / "FIT.json"
    else:
        out, path = do_judge(d, json.loads((HERE / "FIT.json").read_text())), HERE / "JUDGE.json"
    safe_out(path).write_text(json.dumps({**stamp, **out}, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
