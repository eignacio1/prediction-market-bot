"""W186.3: every player-game of the named seasons with the board's own steps, from earlier dates only and with no injury report
(the board's "Unreported" case): shrunk rate, expected minutes, the price's opponent term, the form weights, the second
opponent weight. Cached in _raw/. PYTHONPATH=src python walk.py <NBA_EVENTS raw> <end years...>"""
from __future__ import annotations

import collections
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "src"), str(ROOT / "12_EXPLORATORY"), str(ROOT / "12_EXPLORATORY" / "per_minute_184")]
import fit as F  # noqa: E402
import tonight as T  # noqa: E402
from _fence import safe_out  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name  # noqa: E402
from prediction_market_bot.nba_engine import player_credit as PC  # noqa: E402
from prediction_market_bot.nba_engine import props_v2 as V  # noqa: E402
from prediction_market_bot.nba_engine import shot_volume as SV  # noqa: E402
from prediction_market_bot.pregame_shadow.nba_engine_props_v2_forecaster import opponent_terms  # noqa: E402

STATS = SV.STATS
CONSTS = json.loads((ROOT / "data" / "reference" / "nba_props_v2_2025_26.json").read_text())


def minutes_and_opponent(b: pd.DataFrame, raw: Path) -> pd.DataFrame:
    """min_if (player_credit with no report), xopp per stat, season means per game, last five points, usage."""
    sch = pd.concat([pd.read_parquet(raw / "schedule" / f"schedule_{s}.parquet", columns=["game_id", "home_team_id",
                     "away_team_id"]) for s in sorted(b.season.unique())])
    other = {}
    for g, h, a in zip(sch.game_id, sch.home_team_id, sch.away_team_id):
        other[(g, h)], other[(g, a)] = a, h
    rates = json.loads((ROOT / "12_EXPLORATORY/nba_who_plays/prior_2026.json").read_text())["rates"]
    n = len(b)
    cols = {c: np.full(n, np.nan) for c in ("min_if", "usg", "u_min", "s_min", "l5_min", "games", "l5_pts")}
    cols.update({f"{p}_{s}": np.full(n, np.nan) for p in ("xopp", "savg") for s in STATS})
    pos = {c: i for i, c in enumerate(b.index)}
    roles = collections.defaultdict(collections.Counter)
    last_team, history, prior, season = {}, collections.defaultdict(list), {}, None
    totals_def: dict = {}
    for (s, date), day in b.groupby(["season", "date"], sort=True):
        if s != season:
            prior = collections.defaultdict(dict)
            for (ss, name), rows in history.items():
                if ss == s - 1:
                    prior[last_team[name]][name] = sum(r["min"] for r in rows) / len(rows)
            season, team_games = s, collections.defaultdict(list)
            defence = totals_def.setdefault(s, collections.defaultdict(collections.Counter))
            prev_def = totals_def.get(s - 1, {})
        role = {name: max(sorted(c), key=c.get) for name, c in roles.items() if c}
        sides = list(day.groupby(["game_id", "team_id"], sort=True))
        for (gid, team), g in sides:
            have = team_games[team]
            gone = {name for name, t in last_team.items() if t != team}
            here = {name for x in have for name in x} | (set(prior.get(team, {})) if len(have) < PC.N_ROT else set())
            arrived = {name: [r["min"] for r in history[(s, name)] if r["team"] != team] for name in here
                       if last_team.get(name) == team and any(r["team"] != team for r in history.get((s, name), []))}
            got = PC.tonight_minutes(have, prior.get(team, {}), None, None, rates, gone - set(arrived), arrived, role)
            opp = other.get((gid, team))
            x = (opponent_terms(prev_def, defence, opp, CONSTS["shot_k"], CONSTS["team_k"])
                 if prev_def.get(opp) else {k: 0.0 for k in STATS})
            for idx, name in zip(g.index, g.key_name):
                i, h = pos[idx], history.get((s, name), [])
                if name in got:
                    cols["min_if"][i] = got[name]["min_if"]
                for k in STATS:
                    cols[f"xopp_{k}"][i] = x[k]
                if h:
                    cols["games"][i] = len(h)
                    cols["s_min"][i] = np.mean([r["min"] for r in h])
                    cols["l5_min"][i] = np.mean([r["min"] for r in h[-5:]])
                    cols["l5_pts"][i] = np.mean([r["points"] for r in h[-5:]])
                    for k in STATS:
                        cols[f"savg_{k}"][i] = np.mean([r[k] for r in h])
                    u = V.usage([(r["min"], r["use"], r["tm"], r["tu"]) for r in h])
                    if u:
                        cols["usg"][i], cols["u_min"][i] = u
        for (gid, team), g in sides:
            tm, use = float(g["min"].sum()), g.field_goals_attempted + 0.44 * g.free_throws_attempted + g.turnovers
            tu = float(use.sum())
            miss = float(day[day.game_id == gid].miss.sum())
            c = defence[other.get((gid, team))]
            c["games"] += 1
            c["fga"] += g.field_goals_attempted.sum()
            c["fgm"] += g.field_goals_made.sum()
            c["xpts"] += 2 * g.field_goals_made.sum() + g.three_pointers_made.sum()
            c["tpa"] += g.three_pointers_attempted.sum()
            c["ast"] += g.assists.sum()
            c["miss"] += miss
            for r, u in zip(g.itertuples(), use):
                history[(s, r.key_name)].append(dict(team=team, min=r.min, points=r.points, rebounds=r.rebounds_total,
                                                     assists=r.assists, threes=r.three_pointers_made, use=u, tm=tm, tu=tu))
                last_team[r.key_name] = team
                if r.position in ("G", "F", "C"):
                    roles[r.key_name][r.position] += 1
            team_games[team].append(dict(zip(g.key_name, g["min"])))
    return b.assign(**cols)


def build(raw: Path, years) -> pd.DataFrame:
    b = F.box(raw, tuple(range(min(years) - 1, max(years) + 1)))
    b["key_name"] = [norm_name(f"{a} {c}") for a, c in zip(b.first_name, b.family_name)]
    b["turnovers"] = pd.to_numeric(b.turnovers, errors="coerce").fillna(0.0)
    b = b.rename(columns={"min": "min"})
    d = T.terms(F.walk(b), raw)
    d = minutes_and_opponent(d, raw)
    d = d[d.season.isin(years) & d[f"rate_points"].notna() & d.min_if.notna() & d.games.ge(4)].copy()
    for s in STATS:
        c = SV.COEF[s]
        d[f"form_{s}"] = c["a"] * d[f"d5_{s}_{c['k']}"] + c["b"] * d[f"d10_{s}_{c['k']}"]
        d[f"opp2_{s}"] = c.get("opp", 0.0) * d[f"opp_{s}"]
        d[f"y_{s}"] = d[F.COL[s]]
        d[f"x1_{s}"] = np.exp(CONSTS["b_b"][s] * d[f"xopp_{s}"])
        d = d.drop(columns=[f"d{w}_{s}_{k}" for w in SV.WINDOWS for k in F.KS if k != c["k"]])
    keep = ["season", "game_id", "date", "person_id", "key_name", "min", "min_if", "usg", "u_min", "s_min", "l5_min",
            "games", "l5_pts"]
    keep += [f"{p}_{s}" for p in ("y", "savg", "rate", "x1", "form", "opp2", "vac") for s in STATS]
    keep += [f"d{w}_{s}_{SV.COEF[s]['k']}" for w in SV.WINDOWS for s in STATS]
    return d[keep].reset_index(drop=True)


if __name__ == "__main__":
    raw, years = Path(sys.argv[1]), tuple(int(a) for a in sys.argv[2:])
    out = safe_out(HERE / "_raw" / f"walk_{'_'.join(map(str, years))}.pkl")
    d = build(raw, years)
    d.to_pickle(out)
    print(len(d), d.season.value_counts().to_dict())
