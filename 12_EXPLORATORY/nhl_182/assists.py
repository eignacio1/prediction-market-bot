"""W182.4 step 5: who gets the assist. Scorer weights and team goals are the shipped ones; only the assist weights change, through the layer's ``affinity``.

    python assists.py run CACHE N_DRAWS SEASON      # one season, every arm; CACHE = 181.3's inputs_/role_ pickles
    python assists.py score CACHE                    # choose on 2022-23..2024-25, judge 2025-26; writes assists_score.json and STARS.md
Env NHL_EVENTS_DIR. A fifth argument L or LG runs only those arms (the pickles assists_L_*, assists_LG_*).

Arms: base = the player layer as shipped with PM_NHL_PLAYER_USAGE=1. c* = the assist multiplier raised to c. onice / onice3 = assist weight is tonight's ice
share x how often goals are scored while he is on (even strength and power play apart) x his assists per on-ice goal that was not his own, shrunk (3 = three times
the prior sizes); neither knows who scored. L / L3 = who is on the ice for THIS scorer's goal: ice share x time with the scorer over chance (player_usage_nhl's
pair matrix, even strength and power play apart) x assists per on-ice goal not his own. LG / LG3 = L x his on-ice scoring rate (added after L failed). flat = base with each probability multiplied by one number fitted on the fit seasons.
"""
import dataclasses
import json
import os
import pickle
import sys
from math import erf
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
for p in (HERE.parent / "nhl_181", HERE.parent / "nhl_player_180", HERE.parent, HERE.parents[1] / "src"):
    sys.path.insert(0, str(p))
from _fence import safe_out  # noqa: E402
import evaluate as E  # noqa: E402
import players as P  # noqa: E402
import tables as TB  # noqa: E402
from prediction_market_bot.quant.inference import cluster_bootstrap  # noqa: E402
from prediction_market_bot.nhl_engine import player_layer_v1 as PL  # noqa: E402
from prediction_market_bot.nhl_engine.player_usage_nhl import one_game, position_priors, usage  # noqa: E402

POWERS = (1.15, 1.3, 1.5, 1.7)
SIZES = {"onice": 1.0, "onice3": 3.0}
LINE = {"L": 1.0, "L3": 3.0}
LINEGOAL = {"LG": 1.0, "LG3": 3.0}                      # L x how often goals are scored while he is on
M_EV_S, M_PP_S, M_IPP = 400 * 60.0, 60 * 60.0, 40.0        # prior sizes: even-strength seconds, power-play seconds, on-ice goals
ARMS = ("base",) + tuple(f"c{c}" for c in POWERS) + tuple(SIZES) + tuple(LINE) + tuple(LINEGOAL)
FIT = (2022, 2023, 2024)
STATS = ("assist1", "point1", "point2")
GROUPS = ("top30", "31-300", "rest")


def on_ice_table(last_season: int):
    """{pid: (game starts, seasons, rows [ev goals on, ev seconds, pp goals on, pp seconds, on-ice goals not his own, assists])}, seasons to ``last_season``."""
    rows = []
    for y in range(2021, last_season + 1):
        g = pd.read_parquet(f"{E.STORE}/games_{y}.parquet", columns=["game_id", "start_time_utc", "game_state"])
        g = g[g.game_state.isin(["OFF", "FINAL"])]
        start = dict(zip(g.game_id.astype("int64"), pd.to_datetime(g.start_time_utc, utc=True).dt.tz_convert(None)))
        box = pd.read_parquet(f"{E.STORE}/box_players_{y}.parquet", columns=["game_id", "player_id", "group", "assists"])
        goalies = set(box.loc[box["group"] == "goalies", "player_id"].astype(int))
        assists = dict(zip(zip(box.game_id.astype(int), box.player_id.astype(int)), box.assists.astype(float)))
        sh = pd.read_parquet(f"{E.STORE}/shifts_{y}.parquet", columns=["game_id", "player_id", "team_id", "period", "start_s", "end_s"])
        sh = sh.dropna().drop_duplicates(["game_id", "player_id", "period", "start_s"])
        sh = sh[(sh.end_s > sh.start_s) & (sh.period <= 11)]
        ev = pd.read_parquet(f"{E.STORE}/events_{y}.parquet", columns=["game_id", "type", "period", "period_type", "time_in_period_s", "owner_team_id",
                                                                       "owner_is_home", "shooter_id", "away_goalie", "home_goalie", "away_skaters",
                                                                       "home_skaters"])
        ev = ev[(ev.type == "goal") & (ev.period_type != "SO")]
        goals = {int(k): v for k, v in ev.groupby("game_id")}
        for gid, s in sh.groupby("game_id", sort=False):
            gid = int(gid)
            r = one_game(s.period, s.start_s, s.end_s, s.player_id, s.team_id, goalies) if gid in start else None
            if r is None:
                continue
            on = {}
            if gid in goals:
                per, a, b, pid, team = (s[c].to_numpy() for c in ("period", "start_s", "end_s", "player_id", "team_id"))
                for x in goals[gid].itertuples():
                    who = (per == x.period) & (a < x.time_in_period_s) & (b >= x.time_in_period_s) & (team == x.owner_team_id)
                    mine, theirs = (x.home_skaters, x.away_skaters) if x.owner_is_home else (x.away_skaters, x.home_skaters)
                    both_in = x.home_goalie == 1 and x.away_goalie == 1
                    for p in set(pid[who].astype(int).tolist()) - goalies:
                        v = on.setdefault(p, [0.0, 0.0, 0.0])
                        v[0] += both_in and mine == theirs
                        v[1] += both_in and mine > theirs
                        v[2] += p != x.shooter_id
            for team, (pids, ev_s, pp_s, _a, _b) in r.items():
                for j, p in enumerate(pids.tolist()):
                    o = on.get(p, (0.0, 0.0, 0.0))
                    rows.append((p, start[gid], y, o[0], float(ev_s[j]), o[1], float(pp_s[j]), o[2], assists.get((gid, p), 0.0)))
        print("on ice", y, len(rows), flush=True)
    d = pd.DataFrame(rows, columns=["pid", "start", "season", "evg", "evs", "ppg", "pps", "notown", "a"]).sort_values("start", kind="stable")
    return {int(p): (x.start.to_numpy(), x.season.to_numpy(), x[["evg", "evs", "ppg", "pps", "notown", "a"]].to_numpy(float)) for p, x in d.groupby("pid")}


def league_on_ice(table, season: int, groups: dict):
    """Means of the seasons before ``season``: even-strength and power-play goals per on-ice second, assists per on-ice goal not his own by position."""
    tot = {g: np.zeros(6) for g in ("forwards", "defense")}
    for pid, (_s, seas, vals) in table.items():
        g = groups.get(pid)
        if g in tot:
            tot[g] += vals[seas < season].sum(axis=0)
    both = tot["forwards"] + tot["defense"]
    return both[0] / both[1], both[2] / both[3], {g: v[5] / v[4] for g, v in tot.items()}


def on_ice_weights(sk, pos, table, means, cut, season: int, size: float):
    """(even-strength, power-play) assist weights of one side, per skater, and his assists per on-ice goal not his own."""
    ev_rate, pp_rate, ipp = means
    q_ev, q_pp, owns = np.zeros(len(sk)), np.zeros(len(sk)), np.zeros(len(sk))
    for i, s in enumerate(sk):
        pid = int(s.pid)
        tot = np.zeros(6)
        if pid in table:
            starts, seas, vals = table[pid]
            n = int(np.searchsorted(starts, cut, side="right"))
            tot = vals[:n][season - seas[:n] < 2].sum(axis=0)
        mine = ipp["defense" if pos[pid] == "D" else "forwards"]
        owns[i] = own = (tot[5] + M_IPP * size * mine) / (tot[4] + M_IPP * size)
        q_ev[i] = (tot[0] + M_EV_S * size * ev_rate) / (tot[1] + M_EV_S * size) / ev_rate * own
        q_pp[i] = (tot[2] + M_PP_S * size * pp_rate) / (tot[3] + M_PP_S * size) / pp_rate * own
    return q_ev, q_pp, owns


def run(cache: str, n: int, season: int, only: tuple = ARMS, tag: str = ""):
    games, box = E.load(cache)
    tables, start = P.history_tables()
    bios = P.bio()
    groups = {}
    for y in range(2021, 2027):
        b = pd.read_parquet(f"{E.STORE}/box_players_{y}.parquet", columns=["player_id", "group"])
        groups.update(zip(b.player_id.astype(int), b["group"]))
    on = on_ice_table(season)
    means = league_on_ice(on, season, groups)
    print("means", means, flush=True)
    priors = position_priors(box[box.season >= season - 1], season)
    rook = P.rookie_priors(tables, bios, groups, season)
    v = dict(P.ROLE_ALONE)
    rows = []
    for i_rec, rec in enumerate(pickle.load(open(f"{cache}/inputs_{season}.pkl", "rb"))):
        rec["priors"] = priors
        goals = E.team_goals(rec, n)
        cut = np.datetime64(start[rec["gid"]] - PL.FINAL_AFTER)
        for side in ("home", "away"):
            sd = dict(rec["sides"][side])
            sk, extra = P.transform(rec, sd, {}, (tables, bios, start, rook))
            lg = E.league_with_usage(rec["league"], {k + "_x": v.get(k + "_x", 1.0) for k in ("m_shooting", "m_volume", "m_assist")})
            ready = []
            for s in sk:
                pid = int(s.pid)
                prior = priors.get("defense" if sd["pos"][pid] == "D" else "forwards")
                if extra[pid]["new"]:
                    prior = rook.get((groups[pid], extra[pid]["band"]), prior)
                ready.append(dataclasses.replace(s, prior=prior))
            u = usage([int(s.pid) for s in ready], sd["history"], games, half_life=v["h"], g=1.0)
            sk = [dataclasses.replace(s, ev_share=float(u["ev"][i]), pp_share=float(u["pp"][i]) if u["pp"] is not None else s.pp_share)
                  for i, s in enumerate(ready)]
            mult = np.array([PL.multipliers(s, lg) for s in sk])[:, 1]
            K = len(sk)
            aff = {"base": None}
            for name, size in LINE.items():
                own = on_ice_weights(sk, sd["pos"], on, means, cut, season, size)[2]
                aff[name] = (u["aff_ev"] * (own / mult), u["aff_pp"] * (own / mult))
            for c in POWERS:
                a = np.tile(mult ** (c - 1.0), (K, 1))
                aff[f"c{c}"] = (a, a)
            for name, size in SIZES.items():
                q = on_ice_weights(sk, sd["pos"], on, means, cut, season, size)[:2]
                aff[name] = tuple(np.tile(x / mult, (K, 1)) for x in q)
            for name, size in LINEGOAL.items():
                q_ev, q_pp, _o = on_ice_weights(sk, sd["pos"], on, means, cut, season, size)
                aff[name] = (u["aff_ev"] * (q_ev / mult), u["aff_pp"] * (q_pp / mult))
            reg, ot = goals[side]
            seed = [rec["gid"], side == "home"]
            out = {}
            for name in only:
                a = PL.allocate_side(reg, sk, lg, lg.pp_goal_share, np.random.default_rng(seed), 0.0, aff[name])
                o = PL.allocate_ot(ot, sk, lg, np.random.default_rng(seed + [175]), aff[name])
                out[name] = {s.pid: (a[s.pid]["goals"] + o[s.pid]["goals"], a[s.pid]["assists"] + o[s.pid]["assists"]) for s in sk}
            for s in sk:
                pid = int(s.pid)
                got = sd["actual"].get(pid)
                if got is None:
                    continue
                r = dict(season=season, gid=rec["gid"], pid=pid, goals=got["goals"], assists=got["assists"])
                for name in only:
                    gd, ad = out[name][s.pid]
                    pts = gd + ad
                    r.update({f"assist1_{name}": (ad >= 1).mean(), f"point1_{name}": (pts >= 1).mean(), f"point2_{name}": (pts >= 2).mean(),
                              f"ea_{name}": ad.mean(), f"eg_{name}": gd.mean()})
                rows.append(r)
        if i_rec % 200 == 0:
            print(season, i_rec, flush=True)
    path = safe_out(HERE / "out" / f"assists{tag}_{season}.pkl")
    path.parent.mkdir(exist_ok=True)
    pd.DataFrame(rows).to_pickle(path)


def outcome(d, stat):
    return {"assist1": d.assists >= 1, "point1": d.goals + d.assists >= 1, "point2": d.goals + d.assists >= 2}[stat].to_numpy()


def row_loss(d, p, stat):
    q, y = np.clip(np.asarray(p, float), 2e-4, 1 - 2e-4), outcome(d, stat)
    return -np.where(y, np.log(q), np.log1p(-q))


def score():
    key = ["season", "gid", "pid"]
    d, *extra = (pd.concat([pd.read_pickle(HERE / "out" / f"assists{t}_{y}.pkl") for y in FIT + (2025,)], ignore_index=True) for t in ("", "_L", "_LG"))
    for more in extra:
        new = [c for c in more.columns if c not in d.columns]
        assert len(d) == len(more) and np.allclose(d.sort_values(key).point1_base, more.sort_values(key).point1_base)    # same draws
        d = d.merge(more[key + new], on=key, how="left", validate="1:1")
    d = d.merge(TB.prior_ppg(), on=["pid", "season"], how="left")
    d["grp"] = np.where(d["rank"] <= 30, "top30", np.where(d["rank"] <= 300, "31-300", "rest"))
    fit = d.season.isin(FIT).to_numpy()
    flat = {}
    for stat in STATS:
        grid = np.arange(0.90, 1.1501, 0.005)
        flat[stat] = float(grid[np.argmin([row_loss(d[fit], k * d.loc[fit, f"{stat}_base"], stat).mean() for k in grid])])
        d[f"{stat}_flat"] = flat[stat] * d[f"{stat}_base"]
    d["ea_flat"] = flat["assist1"] * d["ea_base"]
    arms = ARMS + ("flat",)
    fit_loss = {a: {s: float(row_loss(d[fit], d.loc[fit, f"{s}_{a}"], s).mean()) for s in STATS} for a in arms}
    total = {a: sum(v.values()) for a, v in fit_loss.items()}
    declared = min((a for a in arms if a != "base"), key=total.get)
    model_declared = min((a for a in ARMS if a != "base"), key=total.get)
    t = d[d.season == 2025]
    res = dict(flat=flat, fit_log_loss=fit_loss, declared=declared, model_declared=model_declared, n_rows=len(t), n_games=int(t.gid.nunique()), judge={},
               stars={})
    for arm in dict.fromkeys((model_declared, "flat", declared)):
        for stat in STATS:
            diff = row_loss(t, t[f"{stat}_{arm}"], stat) - row_loss(t, t[f"{stat}_base"], stat)
            by = pd.Series(diff).groupby(t.gid.to_numpy())
            mean, lo, hi = cluster_bootstrap({int(k): v.tolist() for k, v in by}, alpha=0.10)
            tot = by.sum().to_numpy()
            se = float(np.std(tot, ddof=1) * np.sqrt(len(tot)) / len(diff))
            res["judge"][f"{arm}:{stat}"] = dict(diff_x1000=1000 * mean, lo90=1000 * lo, hi90=1000 * hi, p_one=0.5 * (1 + erf(mean / se / 2 ** 0.5)))
        if arm != "flat" or model_declared != arm:
            for stat in STATS:                                     # the arm against the plain level shift
                diff = row_loss(t, t[f"{stat}_{model_declared}"], stat) - row_loss(t, t[f"{stat}_flat"], stat)
                mean, lo, hi = cluster_bootstrap({int(k): v.tolist() for k, v in pd.Series(diff).groupby(t.gid.to_numpy())}, alpha=0.10)
                res["judge"][f"{model_declared}_vs_flat:{stat}"] = dict(diff_x1000=1000 * mean, lo90=1000 * lo, hi90=1000 * hi)
    for name, part in (("fit", d[fit]), ("2025-26", t)):
        for grp in GROUPS:
            x = part[part.grp == grp]
            cell = dict(n=len(x), assists_real=float(x.assists.mean()), points_real=float((x.goals + x.assists).mean()),
                        p1_real=float(outcome(x, "point1").mean()), p2_real=float(outcome(x, "point2").mean()), a1_real=float(outcome(x, "assist1").mean()))
            for arm in arms:
                cell[arm] = dict(assists=float(x[f"ea_{arm}"].mean()), a1=float(x[f"assist1_{arm}"].mean()), p1=float(x[f"point1_{arm}"].mean()),
                                 p2=float(x[f"point2_{arm}"].mean()), loss_x1000=float(1000 * sum(row_loss(x, x[f"{s}_{arm}"], s).mean() for s in STATS)))
            res["stars"][f"{name}:{grp}"] = cell
    print(json.dumps(res, indent=1))
    safe_out(HERE / "assists_score.json").write_text(json.dumps(res, indent=1))
    md = ["# Assists and points by last season's points-per-game rank (probabilities in %, assists per game)", ""]
    for key, c in res["stars"].items():
        md += [f"## {key} (n = {c['n']})", "", "| arm | assists | P(1+ assist) | P(1+ point) | P(2+ points) | log loss x1000 (sum) |", "|---|---|---|---|---|---|",
               f"| real | {c['assists_real']:.3f} | {100 * c['a1_real']:.1f} | {100 * c['p1_real']:.1f} | {100 * c['p2_real']:.1f} | |"]
        md += [f"| {a} | {c[a]['assists']:.3f} | {100 * c[a]['a1']:.1f} | {100 * c[a]['p1']:.1f} | {100 * c[a]['p2']:.1f} | {c[a]['loss_x1000']:.2f} |" for a in arms]
        md.append("")
    safe_out(HERE / "STARS.md").write_text("\n".join(md))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        which = sys.argv[5] if len(sys.argv) > 5 else ""
        only = {"L": ("base",) + tuple(LINE), "LG": ("base",) + tuple(LINEGOAL)}.get(which, ARMS)
        run(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), only, f"_{which}" if which else "")
    else:
        score()
