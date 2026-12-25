"""W181.3: player arms on top of 180.5's role_alone. One arm per call, so arms run side by side; the output is one row per skater-game.

    python3 players.py CACHE OUT.pkl '{"w":0.7}' N_DRAWS STEP SEASON [SEASON ...]

Arm keys (absent = role_alone as shipped): w season weight on past counts, back seasons of counts (2 = what the box keeps), m prior-size multiplier,
c concentration exponent, age slope per year under 27, rookie 1 = draft prior for young players with under 40 games, h_pp power-play half-life.
"""
import csv
import dataclasses
import glob
import json
import os
import pickle
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "nhl_player_180"))
sys.path.insert(0, str(HERE.parent))
sys.path.insert(0, str(HERE.parents[1] / "src"))
from _fence import safe_out  # noqa: E402
import evaluate as E  # noqa: E402
from prediction_market_bot.nhl_engine import player_layer_v1 as PL  # noqa: E402
from prediction_market_bot.nhl_engine.player_usage_nhl import position_priors, usage  # noqa: E402

ROLE_ALONE = {"split": 1, "pos": 1, "role": 1, "h": 4, "m_shooting_x": 0.5}
NEW_GAMES, NEW_AGE = 40, 25
BANDS = ((10, "top10"), (32, "round1"), (96, "rounds23"), (10**6, "later"))


def band(pick) -> str:
    return "later" if not pick else next(name for top, name in BANDS if int(pick) <= top)


def bio() -> dict:
    out = {}
    for r in csv.DictReader((HERE / "players.csv").open()):
        out[int(r["player_id"])] = (np.datetime64(r["birth_date"]) if r["birth_date"] else None,
                                    int(r["draft_overall"]) if r["draft_overall"] else None)
    return out


def history_tables():
    """{pid: (starts, season, cumulative [goals, shots, assists, toi_min, games] by row)}, {game_id: start}."""
    g = pd.concat([pd.read_parquet(f"{E.STORE}/games_{y}.parquet") for y in range(2021, 2027)])
    g = g[g.game_state.isin(["OFF", "FINAL"])]
    start = dict(zip(g.game_id.astype("int64"), pd.to_datetime(g.start_time_utc, utc=True).dt.tz_convert(None)))
    b = pd.concat([pd.read_parquet(f"{E.STORE}/box_players_{y}.parquet", columns=["game_id", "season", "player_id", "group", "toi_s", "goals",
                                                                                 "assists", "sog"]) for y in range(2021, 2027)])
    b = b[b["group"] != "goalies"]
    b = b.assign(start=b.game_id.astype("int64").map(start)).dropna(subset=["start"]).sort_values("start", kind="stable")
    out = {}
    for pid, x in b.groupby("player_id"):
        vals = np.column_stack([x.goals, x.sog, x.assists, x.toi_s / 60.0, np.ones(len(x))]).astype(float)
        out[int(pid)] = (x.start.to_numpy(), x.season.to_numpy(), vals)
    return out, start


def rookie_priors(tables, bios, groups, season: int) -> dict:
    """{(group, band): (sh_pct, shots_per_min, ast_per_min)} of young players' first NEW_GAMES games, from seasons before 2025-26
    (in-sample on the fit seasons, held out for the judge). Players already in 2021-22 are left out: their first games are not in the store."""
    last = 2025
    tot = defaultdict(lambda: np.zeros(5))
    for pid, (starts, seas, vals) in tables.items():
        born = bios.get(pid, (None, None))[0]
        if seas[0] == 2021 or born is None or (starts[0] - born) / np.timedelta64(365, "D") > NEW_AGE:
            continue
        first = (np.arange(len(seas)) < NEW_GAMES) & (seas < last)
        if first.any():
            tot[(groups[pid], band(bios[pid][1]))] += vals[first].sum(axis=0)
    return {k: (v[0] / v[1], v[1] / v[3], v[2] / v[3]) for k, v in tot.items() if v[1] > 0 and v[3] > 0}


def transform(rec, sd, arm, ctx):
    """Today's skaters of one side under ``arm``: counts, prior and an age factor. Nothing from the game itself."""
    tables, bios, start, rook = ctx
    cut = np.datetime64(start[rec["gid"]] - PL.FINAL_AFTER)
    back, w = int(arm.get("back", 2)), float(arm.get("w", 1.0))
    out, extra = [], {}
    for s in sd["skaters"]:
        pid = int(s.pid)
        starts, seas, vals = tables[pid]
        n = int(np.searchsorted(starts, cut, side="right"))
        age_back = rec["season"] - seas[:n]
        keep = age_back < back
        tot = (vals[:n][keep] * (w ** age_back[keep])[:, None]).sum(axis=0)
        born, pick = bios.get(pid, (None, None))
        age = float((cut - born) / np.timedelta64(365, "D")) if born is not None else 27.0
        games2 = int((age_back < 2).sum())
        new = games2 < NEW_GAMES and age <= NEW_AGE
        s2 = dataclasses.replace(s, goals=tot[0], shots=tot[1], assists=tot[2], toi_min=tot[3])
        if arm.get("m"):
            pass                                    # applied to the league sizes in frame()
        extra[pid] = dict(age=age, games2=games2, new=new, band=band(pick))
        out.append(s2)
    return out, extra


def patched_multipliers(c, age_slope, ages):
    base = PL.multipliers

    def mult(sk, lg):
        a, b = base(sk, lg)
        f = float(np.exp(age_slope * (27.0 - min(max(ages.get(int(sk.pid), 27.0), 19.0), 35.0))))
        return (a * f) ** c, (b * f) ** c
    return base, mult


def frame(cache, arm, n, step, seasons):
    games, box = E.load(cache)
    tables, start = history_tables()
    bios = bio()
    groups = {}
    for y in range(2021, 2027):
        b = pd.read_parquet(f"{E.STORE}/box_players_{y}.parquet", columns=["player_id", "group"])
        groups.update(zip(b.player_id.astype(int), b["group"]))
    v = dict(ROLE_ALONE)
    if arm.get("m"):
        for k in ("m_shooting_x", "m_volume_x", "m_assist_x"):
            v[k] = v.get(k, 1.0) * arm["m"]
    rows = []
    for season in seasons:
        priors = position_priors(box[box.season >= season - 1], season)
        rook = rookie_priors(tables, bios, groups, season) if arm.get("rookie") else {}
        ctx = (tables, bios, start, rook)
        for rec in pickle.load(open(f"{cache}/inputs_{season}.pkl", "rb"))[::step]:
            rec["priors"] = priors
            goals = E.team_goals(rec, n)
            for side in ("home", "away"):
                sd = dict(rec["sides"][side])
                sk, extra = transform(rec, sd, arm, ctx)
                sd["skaters"] = sk
                rec2 = dict(rec, sides={**rec["sides"], side: sd})
                base_mult, mult = patched_multipliers(float(arm.get("c", 1.0)), float(arm.get("age", 0.0)), {p: x["age"] for p, x in extra.items()})
                PL.multipliers = mult
                try:
                    lg_sk, al, lg = run_side_arm(rec2, side, v, arm, games, goals, n, rook, extra, groups)
                finally:
                    PL.multipliers = base_mult
                actual_game = games.get(rec["gid"], {}).get(sd["team"])
                at = {} if actual_game is None else {int(p): j for j, p in enumerate(actual_game[0])}
                for s in lg_sk:
                    pid = int(s.pid)
                    a = sd["actual"].get(pid)
                    if a is None:
                        continue
                    gd, ad = al[s.pid]["goals"], al[s.pid]["assists"]
                    pts = gd + ad
                    r = dict(season=season, date=rec["date"], gid=rec["gid"], team=sd["team"], pid=pid, pos=sd["pos"][pid], toi10=sd["toi10"][pid],
                             p_g1=(gd >= 1).mean(), p_a1=(ad >= 1).mean(), p_p1=(pts >= 1).mean(), p_p2=(pts >= 2).mean(),
                             e_g=gd.mean(), e_a=ad.mean(), e_ppshare=s.pp_share, e_evshare=s.ev_share,
                             goals=a["goals"], assists=a["assists"], toi=a["toi"], **extra[pid])
                    j = at.get(pid)
                    if j is not None:
                        r["ev_sec"], r["pp_sec"] = float(actual_game[1][j]), float(actual_game[2][j])
                        r["team_pp_sec"] = float(actual_game[2].sum()) / 5.0
                    rows.append(r)
    return pd.DataFrame(rows)


def run_side_arm(rec, side, v, arm, games, goals, n, rook, extra, groups):
    """``evaluate.run_side`` with the arm's prior and power-play half-life."""
    sd = rec["sides"][side]
    lg = rec["league"]
    sizes = {k + "_x": v.get(k + "_x", 1.0) for k in ("m_shooting", "m_volume", "m_assist")}
    lg = E.league_with_usage(lg, sizes)
    sk = []
    for s in sd["skaters"]:
        pid = int(s.pid)
        group = "defense" if sd["pos"][pid] == "D" else "forwards"
        prior = rec["priors"].get(group)
        if rook and extra[pid]["new"]:
            prior = rook.get((groups[pid], extra[pid]["band"]), prior)
        sk.append(dataclasses.replace(s, prior=prior))
    pids = [int(s.pid) for s in sk]
    u = usage(pids, sd["history"], games, half_life=v["h"], g=1.0)
    if arm.get("h_pp"):
        u["pp"] = usage(pids, sd["history"], games, half_life=arm["h_pp"], g=1.0)["pp"]
    sk = [dataclasses.replace(s, ev_share=float(u["ev"][i]), pp_share=float(u["pp"][i]) if u["pp"] is not None else s.pp_share)
          for i, s in enumerate(sk)]
    reg, ot = goals[side]
    seed = [rec["gid"], side == "home"]
    a = PL.allocate_side(reg, sk, lg, lg.pp_goal_share, np.random.default_rng(seed))
    o = PL.allocate_ot(ot, sk, lg, np.random.default_rng(seed + [175]))
    return sk, {s.pid: {k: a[s.pid][k] + o[s.pid][k] for k in ("goals", "assists")} for s in sk}, lg


STATS = {"goal1": ("p_g1", lambda d: d.goals >= 1), "assist1": ("p_a1", lambda d: d.assists >= 1),
         "point1": ("p_p1", lambda d: d.goals + d.assists >= 1), "point2": ("p_p2", lambda d: d.goals + d.assists >= 2)}


def loss(d) -> dict:
    out = {}
    for k, (p, y) in STATS.items():
        q, t = np.clip(d[p].to_numpy(), 2e-4, 1 - 2e-4), y(d).to_numpy()
        out[k] = float(-np.where(t, np.log(q), np.log1p(-q)).mean())
    return out


if __name__ == "__main__":
    cache, out, spec, n, step = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
    d = frame(cache, json.loads(spec), n, step, [int(x) for x in sys.argv[6:]])
    d.to_pickle(safe_out(Path(out).resolve()))
    x = loss(d)
    print(spec, " ".join(f"{k}={1000 * x[k]:.3f}" for k in x), f"sum={1000 * sum(x.values()):.3f}", len(d), flush=True)
