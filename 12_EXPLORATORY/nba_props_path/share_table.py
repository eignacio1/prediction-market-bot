"""W176.4 step 2: who takes the shots when a starter sits (SPEC.md). `fit` writes SHARE_TABLE.json from 2024-25 only;
`judge` reads it and scores 2025-26 once. usage: PYTHONPATH=src python3 share_table.py fit|judge"""
from __future__ import annotations

import json
import math
import sys
from collections import defaultdict, deque
from pathlib import Path

import pandas as pd

from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name
from prediction_market_bot.decision_trees.pam_splits import MIN_TOP, NBA_FAMILIES
from prediction_market_bot.pam import nba_pit_archetype as A, nba_pit_profile as P
from prediction_market_bot.pam.store import PamStore, resolve_as_of
from prediction_market_bot.quant.inference import cluster_bootstrap

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402
REPO = HERE.parents[1]
RAW = REPO / "exp_output/NBA_EVENTS/raw"
TABLE = HERE / "SHARE_TABLE.json"
STATS = ("points", "rebounds", "assists", "threes")
C2 = {"points": 1.0, "rebounds": 0.26, "assists": 0.31, "threes": 0.27}
TRAIL, MIN_TRAIL = 10, 5
STAR_USG, STAR_MIN, RECENT = 24.0, 24.0, 5
PSEUDO = 200.0


def rd(t, s):
    return pd.read_parquet(RAW / t / f"{t}_{s}.parquet")


def minutes(x) -> float:
    x = str(x)
    if ":" in x:
        m, s = x.split(":")[:2]
        return int(m) + int(s) / 60
    try:
        return float(x)
    except ValueError:
        return 0.0


def season_box(season: int) -> pd.DataFrame:
    """Regular-season box rows with game date, minutes and the player's name key."""
    sch = rd("schedule", season)
    sch = sch[sch["season_type"] == "regular-season"][["game_id", "game_date"]]
    b = rd("player_box", season).merge(sch, on="game_id")
    b["min"] = b["minutes"].map(minutes)
    b["date"] = b["game_date"].astype(str).str[:10]
    b["name"] = [norm_name(f"{a} {c}") for a, c in zip(b["first_name"], b["family_name"])]
    return b


def trailing(hist) -> dict | None:
    """Per-game means and usage rate over a player's last played games for one team; None under MIN_TRAIL games."""
    if len(hist) < MIN_TRAIL:
        return None
    n = len(hist)
    s = {k: sum(h[k] for h in hist) for k in ("min", "points", "rebounds", "assists", "threes", "tpa", "use", "team_use", "team_min")}
    out = {k: s[k] / n for k in ("min", "points", "rebounds", "assists", "threes", "tpa")}
    out["usg"] = 100 * s["use"] * (s["team_min"] / 5) / max(s["min"] * s["team_use"], 1e-9)
    return out


def walk(box: pd.DataFrame):
    """Yield (game_id, date, team, missing {pid: trailing}, teammates [(pid, name, trailing, actual)]) per team-game,
    every value from games strictly before this one."""
    hist = defaultdict(lambda: deque(maxlen=TRAIL))     # (team, pid) -> played games
    recent = defaultdict(lambda: deque(maxlen=RECENT))  # team -> sets of pids that played
    names = {}
    for (date, gid), game in box.groupby(["date", "game_id"], sort=True):
        for team, g in game.groupby("team_tricode"):
            played = g[g["min"] > 0]
            ids = set(int(p) for p in played["person_id"])
            seen = set().union(*recent[team]) if recent[team] else set()
            missing = {}
            for pid in seen - ids:
                t = trailing(hist[(team, pid)])
                if t and t["usg"] >= STAR_USG and t["min"] >= STAR_MIN:
                    missing[pid] = dict(t, name=names[pid])
            mates = []
            for r in played.itertuples():
                pid = int(r.person_id)
                t = trailing(hist[(team, pid)])
                if t:
                    mates.append((pid, r.name, t, {"points": float(r.points), "rebounds": float(r.rebounds_total),
                                                   "assists": float(r.assists), "threes": float(r.three_pointers_made)}))
            yield gid, date, team, missing, mates
        for team, g in game.groupby("team_tricode"):
            played = g[g["min"] > 0]
            use = played["field_goals_attempted"] + 0.44 * played["free_throws_attempted"] + played["turnovers"]
            tu, tm = float(use.sum()), float(played["min"].sum())
            for r, u in zip(played.itertuples(), use):
                pid = int(r.person_id)
                names[pid] = r.name
                hist[(team, pid)].append({"min": r.min, "points": float(r.points), "rebounds": float(r.rebounds_total),
                                          "assists": float(r.assists), "threes": float(r.three_pointers_made),
                                          "tpa": float(r.three_pointers_attempted), "use": float(u), "team_use": tu,
                                          "team_min": tm})
            recent[team].append(set(int(p) for p in played["person_id"]))


def role(mins: float) -> str:
    return "starter" if mins >= 28 else "rotation" if mins >= 18 else "bench"


def family(records_by_pid, pid, date) -> str:
    rec = resolve_as_of(records_by_pid.get(str(pid), []), "nba", str(pid), date)
    if rec is None:
        return "unknown"
    top = max(rec.archetypes, key=lambda a: a.weight)
    return NBA_FAMILIES.get(top.id, "unknown") if top.weight >= MIN_TOP else "unknown"


def records_2025():
    """2024-25 monthly families, rebuilt with the fit of scripts/pam_pit_archetype_build.py (seasons 2022-2025)."""
    load = lambda s: P.game_table(rd("pbp", s), rd("possessions", s), rd("player_box", s), rd("schedule", s))
    games = pd.concat([load(s) for s in (2022, 2023, 2024, 2025)], ignore_index=True)
    params = A.fit(pd.concat([P.profile_as_of(games, s, f"{s}-07-01", min_poss=1500) for s in (2022, 2023, 2024, 2025)]))
    out = defaultdict(list)
    snaps = ["2024-11-01", "2024-12-01", "2025-01-01", "2025-02-01", "2025-03-01", "2025-04-01", "2025-07-01"]
    for d, until in zip(snaps, snaps[1:]):
        for pid, a in A.assign(P.profile_as_of(games, 2025, d, min_poss=800.0), params).iterrows():
            top, w = max(a["weights"].items(), key=lambda kv: kv[1])
            out[str(int(pid))].append((d, until, NBA_FAMILIES.get(top, "unknown") if w >= MIN_TOP else "unknown"))
    return out


def family_2025(recs, pid, date) -> str:
    return next((f for d, until, f in recs.get(str(pid), []) if d <= date < until), "unknown")


def rows(season: int, fam):
    """One row per teammate per stat: base, C2 share of the vacated amount (x), actual, cell labels."""
    for gid, date, team, missing, mates in walk(season_box(season)):
        for stat in STATS:
            w = "tpa" if stat == "threes" else stat          # EXP-047-C2 moves threes on attempts
            active = sum(t[w] for _, _, t, _ in mates)
            gone = sum(m[w] for m in missing.values())
            if active <= 0:
                continue
            for pid, name, t, actual in mates:
                yield {"gid": gid, "date": date, "team": team, "pid": pid, "stat": stat, "out": bool(missing),
                       "fam": fam(pid, date), "role": role(t["min"]), "base": t[stat], "y": actual[stat],
                       "x": t[stat] * gone / active}


def fit_cells(df: pd.DataFrame) -> dict:
    out = {"version": "w176.4-v1", "fit_season": "2024-25", "star_usg": STAR_USG, "star_min": STAR_MIN, "stats": {}}
    for stat in STATS:
        d = df[df["stat"] == stat]
        o, n = d[d["out"]], d[~d["out"]]
        drift_all = float(n["r"].mean())
        k_all = float((o["r"].sum() - drift_all * len(o)) / o["x"].sum())
        cells = {}
        for (f, rl), c in d.groupby(["fam", "role"]):
            co, cn = c[c["out"]], c[~c["out"]]
            drift = float((cn["r"].sum() + PSEUDO * drift_all) / (len(cn) + PSEUDO))
            raw = float((co["r"].sum() - drift * len(co)) / co["x"].sum()) if co["x"].sum() > 0 else k_all
            k = (len(co) * raw + PSEUDO * k_all) / (len(co) + PSEUDO)
            cells[f"{f}|{rl}"] = {"k": round(k, 3), "k_raw": round(raw, 3), "drift": round(drift, 3), "n_out": int(len(co)),
                                  "n_no_out": int(len(cn))}
        out["stats"][stat] = {"k": round(k_all, 3), "drift": round(drift_all, 3), "cells": cells, "n_out": int(len(o)),
                              "n_no_out": int(len(n))}
    return out


def fit() -> None:
    recs = records_2025()
    df = pd.DataFrame(rows(2025, lambda pid, d: family_2025(recs, pid, d)))
    df["r"] = df["y"] - df["base"]
    out = fit_cells(df)
    # negative-binomial dispersion for points: Var = mu + mu^2 / r, by moments on the fit season
    d = df[df["stat"] == "points"].copy()
    d["mu"] = predict(out, d).clip(lower=0.5)
    excess = float((((d["y"] - d["mu"]) ** 2) - d["mu"]).sum())
    out["points_r"] = round(float((d["mu"] ** 2).sum()) / excess, 2) if excess > 0 else 1e6
    safe_out(TABLE).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    for stat in STATS:
        s = out["stats"][stat]
        print(stat, "pooled k", s["k"], "drift", s["drift"], "n_out", s["n_out"], "n_no_out", s["n_no_out"])
    print("points_r", out["points_r"])


def predict(table: dict, d: pd.DataFrame) -> pd.Series:
    vals = []
    for r in d.itertuples():
        s = table["stats"][r.stat]
        c = s["cells"].get(f"{r.fam}|{r.role}", {"k": s["k"], "drift": s["drift"]})
        vals.append(max(r.base + c["drift"] + c["k"] * r.x, 0.0))
    return pd.Series(vals, index=d.index)


def judge() -> None:
    table = json.loads(TABLE.read_text())
    store = PamStore(REPO / "qualitative_data" / "pam_pit")
    by_pid = defaultdict(list)
    for r in store.load("nba"):
        by_pid[r.player_id].append(r)
    df = pd.DataFrame(rows(2026, lambda pid, d: family(by_pid, pid, d)))
    df["new"] = predict(table, df)
    df["c2"] = df["base"] + df["stat"].map(C2) * df["x"]
    drift = df["stat"].map({s: table["stats"][s]["drift"] for s in STATS})
    df["c2d"] = (df["c2"] + drift).clip(lower=0.0)
    pooled = df["stat"].map({s: table["stats"][s]["k"] for s in STATS})   # added after the first look: what the cells add
    df["pooled"] = (df["base"] + drift + pooled * df["x"]).clip(lower=0.0)
    one = lambda pid, d: "all"                                             # also after the first look: role without PAM
    ft = pd.DataFrame(rows(2025, one))
    ft["r"] = ft["y"] - ft["base"]
    rl = df.assign(fam="all")
    df["role_only"] = predict(fit_cells(ft), rl)
    res = {"judge_season": "2025-26", "stats": {}}
    for stat in STATS:
        o = df[(df["stat"] == stat) & df["out"]].copy()
        entry = {"rows": int(len(o)), "games": int(o["gid"].nunique()), "team_games": int(o[["gid", "team"]].drop_duplicates().shape[0])}
        for col in ("base", "c2", "c2d", "pooled", "role_only", "new"):
            entry[f"mse_{col}"] = round(float(((o[col] - o["y"]) ** 2).mean()), 3)
            entry[f"bias_{col}"] = round(float((o["y"] - o[col]).mean()), 3)
        for other in ("c2", "c2d", "pooled", "role_only"):
            diff = (o["new"] - o["y"]) ** 2 - (o[other] - o["y"]) ** 2
            by = defaultdict(list)
            for g, v in zip(o["gid"], diff):
                by[g].append(float(v))
            m, lo, hi = cluster_bootstrap(by)
            entry[f"new_minus_{other}"] = [round(m, 3), round(lo, 3), round(hi, 3)]
        res["stats"][stat] = entry
        print(stat, entry)
    safe_out(HERE / "results_share.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    {"fit": fit, "judge": judge}[sys.argv[1]]()
