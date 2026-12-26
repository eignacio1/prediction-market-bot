"""Wave 180's `props.walk` with six lines changed, so that every listed player is priced, played or not.

Changed from nba_180/props.py: the wanted players are the listed ones on their latest team (Wave 180 took players with a
box row in the game, which looks ahead), a row with no price is kept empty instead of stopping the run, and `listed_out`
is recorded. SHARES is set by the caller (price.py). No result is used here."""
from __future__ import annotations

import collections
import sys

import numpy as np
import pandas as pd
from props import R, S, STATS, V, W, c2_means, norm_name  # price.py puts these folders on sys.path

SHARES: dict = {}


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
        want[(r.season, r.game)][r.player] = (i, r.team_id)
    recs: list = [{} for _ in range(len(rows))]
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
                here = [p for p, v in mine.items() if v[1] == team and p in hist[team]]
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
                    i = mine[p][0]
                    if p not in ros:
                        continue
                    rows_p = h[p]
                    name = rows_p[-1]["name"]
                    M = float(sum(r["min"] for r in rows_p))
                    pv = prev.get(p)
                    band = S.band(pv["min"] / pv["games"]) if pv and pv["games"] else S.band(M / len(rows_p))
                    lg = league.get(band) or {s: float(np.mean([v[s] for v in league.values()])) for s in STATS}
                    r = players.get(name) or players.get(key_of[p])
                    nm = name if name in players else key_of[p]
                    rec = dict(listed_out=pp[ros.index(p)] == 0.0, found=r is not None, games_n=len(rows_p), stars=len(star_ids), name=names[p])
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
