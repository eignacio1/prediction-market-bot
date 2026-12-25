"""W180.1 steps 5-6: the player price, fitted on 2023-24 and 2024-25 (179.2's rows start at 2023-24) and judged once on
2025-26 against plain, C2 and S, then measured to Kalshi's mid on 179.2's quotes. Rule: SPEC.md.
Run from the repo root after walk.py: props.py <NBA_EVENTS>. Writes PROPS.json."""
from __future__ import annotations

import collections
import gzip
import json
import math
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE.parent / "nba_props_179"))
sys.path.insert(0, str(HERE.parent / "nba_props_path"))
import score as SC  # noqa: E402  (W179.2: rows, filters, lines)
import share_table as ST  # noqa: E402  (W176.4: families)
from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name  # noqa: E402
from prediction_market_bot.nba_engine import player_credit as PC  # noqa: E402,F401
from prediction_market_bot.nba_engine import props_v2 as V  # noqa: E402
from prediction_market_bot.nba_engine import shrunk_means as S  # noqa: E402
from prediction_market_bot.nba_engine.player_means import c2_means  # noqa: E402
from prediction_market_bot.pam.store import PamStore  # noqa: E402
from prediction_market_bot.quant.multiplicity import holm  # noqa: E402

R = SC.R
STATS, LINES, FIT, JUDGE = V.STATS, SC.LINES, (2024, 2025), 2026
ARMS = ("plain", "C2", "S", "v2")
OUT = HERE / "cache"
W = {"points": "points", "rebounds": "rebounds", "assists": "assists", "threes": "tpa"}   # W176.4 moves threes on attempts


def read_box(store: Path) -> pd.DataFrame:
    cols = ["game_id", "team_id", "team_tricode", "person_id", "first_name", "family_name", "minutes", "points",
            "rebounds_total", "assists", "three_pointers_made", "three_pointers_attempted", "field_goals_attempted",
            "free_throws_attempted", "turnovers"]
    seasons = (2023,) + FIT + (JUDGE,)
    box = pd.concat([pd.read_parquet(store / "player_box" / f"player_box_{s}.parquet", columns=cols).assign(season=s)
                     for s in seasons], ignore_index=True)
    return box


def walk(box: pd.DataFrame, rbox: pd.DataFrame, sch, outs: dict, who: dict, fams, rows: pd.DataFrame) -> pd.DataFrame:
    """One record per scored row: the comparators' means and everything v2 needs, from earlier dates only."""
    extra = box.set_index(["game_id", "person_id"])[["team_id", "team_tricode", "first_name", "family_name",
                                                     "field_goals_attempted", "free_throws_attempted", "turnovers"]]
    b = rbox.drop(columns=[c for c in ("team_id", "first_name", "family_name", "field_goals_attempted") if c in rbox]).join(
        extra, on=["game_id", "person_id"])
    b["key_name"] = [norm_name(f"{a} {c}") for a, c in zip(b.first_name, b.family_name)]
    b["use"] = b.field_goals_attempted + 0.44 * b.free_throws_attempted + b.turnovers
    home, away = dict(zip(sch.game_id, sch.home_team_id)), dict(zip(sch.game_id, sch.away_team_id))
    names = rbox.drop_duplicates("person_id", keep="last").set_index("person_id").name.to_dict()
    want = collections.defaultdict(dict)
    for i, r in enumerate(rows.itertuples()):
        want[(r.season, r.game)][r.player] = i
    recs: list = [None] * len(rows)
    totals: dict = {}
    for season, cur in b.sort_values(["season", "date"]).groupby("season", sort=True):
        prev = totals.get(season - 1, {})
        league = S.league_band_rates(prev) if prev else {}
        hist = collections.defaultdict(lambda: collections.defaultdict(list))
        recent = collections.defaultdict(lambda: collections.deque(maxlen=5))
        scored, allowed = collections.defaultdict(list), collections.defaultdict(list)
        for date, day in cur.groupby("date", sort=True):
            print(season, date, end="\r", file=sys.stderr)
            roles_now = R.roles(rbox, date)
            for (gid, team), g in day.groupby(["game_id", "team_id"], sort=True):
                mine = want.get((season, gid), {})
                here = [p for p in g.person_id if p in mine]
                if not here:
                    continue
                h = hist[team]
                mean = lambda p, c: float(np.mean([r[c] for r in h[p]]))
                ros = [(mean(p, "min"), p) for p, v in h.items() if len(v) >= 4 and mean(p, "min") >= 10]
                ros = [p for _, p in sorted(ros, key=lambda x: (-x[0], x[1]))[:10]]
                opp = away[gid] if home[gid] == team else home[gid]
                at_home = home[gid] == team
                ros_names = [names[p] for p in ros]
                game_outs = outs.get(str(gid), frozenset())
                pp = [0.0 if R.listed_out(n, game_outs, ros_names) else 1.0 for n in ros_names]
                att = [mean(p, "tpa") for p in ros]
                price = lambda w: R.priced_points(w, scored[team], allowed[opp], at_home)
                base = {s: [mean(p, s) for p in ros] for s in STATS}
                shrunk = {s: list(v) for s, v in base.items()}
                for i, p in enumerate(ros):
                    mu = S.shrunk_mu(h[p], prev.get(p), league)
                    if mu is not None:
                        for s in STATS:
                            shrunk[s][i] = mu[s]
                arm = {"plain": base, "C2": c2_means(base, pp, att, R.C2.LAMBDA), "S": c2_means(shrunk, pp, att, R.C2.LAMBDA)}
                arm = {a: dict(v, points=price(v["points"])) for a, v in arm.items()}

                tri = g.team_tricode.iloc[0]
                entry = who.get((str(gid).lstrip("0"), tri, 240))
                players = entry["players"] if entry else {}
                key_of = {p: h[p][-1]["name"] for p in h}
                used = {key_of[p]: V.usage([(r["min"], r["use"], r["tm"], r["tu"]) for r in h[p]]) for p in h}
                lately = set().union(*recent[team]) if recent[team] else set()
                stars = V.missing_stars(players, used, lately) if players else set()
                roles_by_name = {key_of[p]: roles_now.get(p) for p in h if roles_now.get(p)}
                min_if = (V.minutes_without_stars(players, stars, roles_by_name) if stars
                          else {n: r["min_if"] for n, r in players.items()})
                trail = {p: {c: float(np.mean([r[c] for r in h[p][-10:]])) for c in ("min", "points", "rebounds", "assists",
                                                                                   "threes", "tpa")}
                         for p in h if len(h[p]) >= 5}
                pid_of = {n: p for p, n in key_of.items()}
                star_ids = [pid_of[n] for n in stars if pid_of.get(n) in trail]
                kept = [p for p, q in zip(ros, pp) if q == 1.0 and p in trail and p not in star_ids]

                for p in here:
                    i = mine[p]
                    if p not in ros:
                        continue
                    name = g.key_name[g.person_id == p].iloc[0]
                    rows_p = h[p]
                    M = float(sum(r["min"] for r in rows_p))
                    pv = prev.get(p)
                    band = S.band(pv["min"] / pv["games"]) if pv and pv["games"] else S.band(M / len(rows_p))
                    lg = league.get(band) or {s: float(np.mean([v[s] for v in league.values()])) for s in STATS}
                    r = players.get(name) or players.get(key_of[p])
                    nm = name if name in players else key_of[p]
                    rec = dict(found=r is not None, games_n=len(rows_p), stars=len(star_ids), name=names[p])
                    if r is not None:
                        rec.update(min_if=min_if[nm], last5=r["last5"], season_min=r["season"], vac_now=r["vacated"],
                                   walk_min=r["min_if"])
                    else:
                        last5 = float(np.mean([x["min"] for x in rows_p[-5:]]))
                        rec.update(min_if=M / len(rows_p), last5=last5, season_min=M / len(rows_p),
                                   vac_now=float(rows.vacated.iat[i]), walk_min=M / len(rows_p))
                    fam = fams(season, p, date)
                    for s in STATS:
                        for a, v in arm.items():
                            rec[f"{a}_{s}"] = float(v[s][ros.index(p)])
                        rec[f"rate_{s}"] = V.rate(M, sum(x[s] for x in rows_p), s, pv, lg[s])
                        inc = 0.0
                        if star_ids and p in kept:
                            w = W[s]
                            inc = V.star_increment(SHARES, s, fam, trail[p]["min"], trail[p][w],
                                                   sum(trail[q][w] for q in kept), sum(trail[q][w] for q in star_ids))
                        rec[f"inc_{s}"] = inc
                    recs[i] = rec
            # after the day
            for (gid, team), g in day.groupby(["game_id", "team_id"], sort=True):
                tm, tu = float(g["min"].sum()), float(g.use.sum())
                for r in g.itertuples():
                    hist[team][r.person_id].append(dict(
                        min=r.min, points=float(r.points), rebounds=float(r.rebounds_total), assists=float(r.assists),
                        threes=float(r.three_pointers_made), tpa=float(r.three_pointers_attempted), use=float(r.use),
                        tm=tm, tu=tu, name=r.key_name))
                recent[team].append(set(g.key_name))
            for (gid, team), v in day.groupby(["game_id", "team_id"]).points.sum().items():
                scored[team].append(float(v))
                allowed[away[gid] if home[gid] == team else home[gid]].append(float(v))
        t = cur.groupby("person_id").agg(min=("min", "sum"), games=("game_id", "size"), points=("points", "sum"),
                                         rebounds=("rebounds_total", "sum"), assists=("assists", "sum"),
                                         threes=("three_pointers_made", "sum"))
        totals[season] = t.to_dict("index")
    missing = sum(r is None for r in recs)
    if missing:
        raise SystemExit(f"{missing} of {len(recs)} rows not rebuilt: the roster rule differs from score.build")
    return pd.concat([rows.reset_index(drop=True), pd.DataFrame(recs)], axis=1)


def families(store: Path):
    ST.RAW = store
    old = ST.records_2025()
    by_pid = collections.defaultdict(list)
    for r in PamStore(ROOT / "qualitative_data" / "pam_pit").load("nba"):
        by_pid[r.player_id].append(r)

    def get(season, pid, date):
        if season == 2025:
            return ST.family_2025(old, pid, date)
        return ST.family(by_pid, pid, date) if season == JUDGE else "unknown"
    return get


def nb_r(y, m, c=0.0) -> float:
    """1 + 1/r = sum((y-m)^2 - m + m^2) / sum(m^2 (1+c))."""
    one = float((((y - m) ** 2) - m + m ** 2).sum() / (m ** 2 * (1 + c)).sum())
    return 1.0 / max(one - 1.0, 1e-6)


def probs(mu, r, lines) -> np.ndarray:
    r = np.broadcast_to(r, mu.shape)
    return np.array([[V.at_least(m, s, n) for n in lines] for m, s in zip(mu, r)])


def main(store: Path) -> None:
    cache = OUT / "rows179.pkl"
    if cache.exists():
        rows = pd.read_pickle(cache)
    else:
        rows = SC.build(store)
        rows.to_pickle(safe_out(cache))
    walked = OUT / "walked.pkl"
    if walked.exists():
        d = pd.read_pickle(walked)
    else:
        shots, rbox, sch, _codes = R.load(store)
        minutes = pickle.loads((OUT / "minutes.pkl").read_bytes())
        d = walk(read_box(store), rbox, sch, R.pretip_outs(store), minutes["who"], families(store), rows)
        if d.columns.duplicated().any():
            raise SystemExit(f"duplicate columns {list(d.columns[d.columns.duplicated()])}")
        d.to_pickle(safe_out(walked))
    coefs = json.loads((HERE.parent / "nba_props_179" / "FIT.json").read_text())
    fit, judge = d.season.isin(FIT).to_numpy(), (d.season == JUDGE).to_numpy()

    X = np.column_stack([np.ones(len(d)), (d.last5 - d.season_min).abs(), d.vac_now, (d.games_n < 10).astype(float)])
    miss = (d["min"] - d.min_if).abs().to_numpy()
    sd_coef = np.linalg.lstsq(X[fit], miss[fit], rcond=None)[0]
    d["sd_min"] = [V.sd_minutes(sd_coef, a, b, c, n) for a, b, c, n in zip(d.season_min, d.last5, d.vac_now, d.games_n)]
    c = (d.sd_min / d.min_if.clip(lower=1.0)).to_numpy() ** 2

    base_gap = (d.walk_min - d.min_if)[d.found & (d.stars == 0)].abs()
    out = {"rows_fit": int(fit.sum()), "rows_judge": int(judge.sum()), "games_judge": int(d.game[judge].nunique()),
           "rows_name_not_in_minutes": int((~d.found).sum()), "rows_with_a_missing_star": int((d.stars[judge] > 0).sum()),
           "sd_coef": [round(float(v), 5) for v in sd_coef], "no_star_minutes_differ_max": round(float(base_gap.max()), 6),
           "minutes_mae_judge": {"season_mean": round(float((d["min"] - d.f1).abs()[judge].mean()), 3),
                                 "v2": round(float(miss[judge].mean()), 3)}, "r": {}, "stats": {}}
    P = {}
    games = d.game[judge].tolist()
    for s in STATS:
        y = d[f"y_{s}"].to_numpy(float)
        mu = {a: np.maximum(d[f"{a}_{s}"].to_numpy(float), 0.05) for a in ARMS[:3]}
        mu["v2"] = np.array([V.mean(rt, m, coefs[s]["b_b"], x, inc) for rt, m, x, inc in
                             zip(d[f"rate_{s}"], d.min_if, d[f"xopp_{s}"], d[f"inc_{s}"])])
        d[f"v2_{s}"] = mu["v2"]
        r = {a: nb_r(y[fit], mu[a][fit]) for a in ARMS[:3]}
        r["v2"] = nb_r(y[fit], mu["v2"][fit], c[fit])
        out["r"][s] = {a: round(v, 3) for a, v in r.items()}
        size = {a: r[a] for a in ARMS[:3]}
        P[s] = {a: probs(mu[a][judge], size[a], LINES[s]) for a in ARMS[:3]}
        sizes = np.array([V.size(r["v2"], sd, m) for sd, m in zip(d.sd_min[judge], d.min_if[judge])])
        P[s]["v2"] = probs(mu["v2"][judge], sizes, LINES[s])
        hit = y[judge][:, None] >= np.array(LINES[s])[None, :]
        loss = {a: -np.where(hit, np.log(p), np.log1p(-p)).mean(axis=1) for a, p in P[s].items()}
        best = min(ARMS[:3], key=lambda a: loss[a].mean())
        cell = SC.cell(loss["v2"] - loss[best], games)
        out["stats"][s] = {"logloss": {a: round(float(v.mean()), 5) for a, v in loss.items()}, "best_other": best,
                           "v2_minus_best": {k: round(float(v), 6) for k, v in cell.items()}}
    for s, adj in zip(STATS, holm([out["stats"][s]["v2_minus_best"]["p"] for s in STATS])):
        row = out["stats"][s]
        row["p_holm"] = round(float(adj["p_adj"]), 6)
        row["passes"] = bool(adj["reject"] and row["v2_minus_best"]["mean"] < 0)
    out["stats_passed"] = sum(out["stats"][s]["passes"] for s in STATS)

    # the sharp ruler: Kalshi's last pre-game mid on 179.2's quotes
    q = json.loads(gzip.open(HERE.parent / "nba_props_179" / "quotes.json.gz", "rt").read())["quotes"]
    j = d[judge].reset_index(drop=True)
    gaps, per, miss_rows, bad = collections.defaultdict(list), collections.defaultdict(lambda: collections.defaultdict(list)), [], 0
    for x in q:
        i, s, line = x["row"], x["stat"], int(x["strike"] + 0.5)
        surname = norm_name(j.name[i]).split()[-1].replace(" ", "").upper()
        if str(j.game.iat[i]) != str(x["game"]) or surname[:4] not in x["ticker"].replace("-", "").upper():
            bad += 1
            continue
        mid = (x["bid"] + x["ask"]) / 2
        ps = {}
        for a in ARMS:
            if a == "v2":
                size = V.size(out["r"][s]["v2"], j.sd_min.iat[i], j.min_if.iat[i])
            else:
                size = out["r"][s][a]
            ps[a] = V.at_least(float(j[f"{a}_{s}"].iat[i]), size, line)
            gaps[a].append((ps[a] - mid) ** 2)
            per[s][a].append((ps[a] - mid) ** 2)
        miss_rows.append(dict(player=j.name[i], date=str(j.date.iat[i])[:10], stat=s, line=line, v2=round(ps["v2"], 3),
                              kalshi=round(mid, 3), happened=bool(j[f"y_{s}"].iat[i] >= line),
                              minutes_said=round(float(j.min_if.iat[i]), 1), minutes_played=round(float(j["min"].iat[i]), 1)))
    out["kalshi"] = {"quotes": len(miss_rows), "quotes_not_matched": bad,
                     "rms": {a: round(float(np.sqrt(np.mean(v))), 4) for a, v in gaps.items()},
                     "rms_by_stat": {s: {a: round(float(np.sqrt(np.mean(v))), 4) for a, v in per[s].items()} for s in STATS},
                     "five_biggest_misses": sorted(miss_rows, key=lambda m: -abs(m["v2"] - m["kalshi"]))[:5]}
    d.to_pickle(safe_out(OUT / "rows180.pkl"))
    safe_out(HERE / "PROPS.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    SHARES = json.loads((HERE.parent / "nba_props_path" / "SHARE_TABLE.json").read_text())
    main(Path(sys.argv[1]))
