"""Steps 4 and 5 (player): the simulated game today (v3), with the usage table (u) and with the passer on top (new), 2025 and 2026
before November. The receiver noise ``kappa`` is chosen on 2023 weeks 5, 9, 13 and 17 for a passer / top-receiver link near .36.
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_passer_181/sim_study.py <data_dir> <scratch_table_dir>"""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from common import HERE, B, load
import passing as PS
import picks as P
from _fence import safe_out

DATA, TABLES = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(HERE.parent / "nfl_player_179"))
sys.path.append(str(HERE.parent / "nfl_sim_180"))
sys.argv = ["study", str(DATA)]
import study as S  # noqa: E402
import build_table as BT  # noqa: E402
from prediction_market_bot.nfl_engine import board_v3 as B3  # noqa: E402
from prediction_market_bot.nfl_engine import draws_adapter as DA  # noqa: E402
from prediction_market_bot.nfl_engine import passer as PQ  # noqa: E402
from prediction_market_bot.nfl_engine import v3_players as VP  # noqa: E402
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext  # noqa: E402

N, SEED, TARGET = 2000, 20261201, 0.36
STATS = dict(RECYDS="recyd", REC="rec", PASSYDS="passyd", PASSATT="passatt")


def link(players: dict, side: str):
    qb = [a for (s, _, st), a in players.items() if s == side and st == "PASSYDS"]
    wr = [a for (s, _, st), a in players.items() if s == side and st == "RECYDS"]
    if not qb or not wr:
        return None
    q, w = max(qb, key=np.mean), max(wr, key=np.mean)
    return float(np.corrcoef(q, w)[0, 1]) if q.std() > 0 and w.std() > 0 else None


def with_passer(roster, team: str, pid: str, game: tuple):
    """The team's slots with the named starter as the passer."""
    ts = VP.team_slots(roster, team, game)
    code = next((c for (_, c), recs in roster.by_key.items() for r in recs if r["pid"] == pid), pid)
    ts.qb = {"pid": pid, "code": code, "rates": {}}
    return ts


def run(d: dict, games, seasons_weeks) -> tuple:
    """For each game yields (game row, {version: players}, {side: (pid, att, yards)})."""
    cond = B3.GameConditions(WeatherContext(source="none"))
    for (season, week), wk in games.groupby(["season", "week"]):
        if (int(season), int(week)) not in seasons_weeks:
            continue
        S.build_table(d["F"], d["stats"], int(season), int(week))
        BT.add_volume(d["F"], int(season), int(week), S.PU.TABLE_DIR / f"usage_{int(season)}.json")
        roster = DA.roster_asof(d["layer"], d["stats"], int(season), int(week))
        for gm in wk.itertuples():
            out, mean = {}, {}
            args = (cond, float(gm.spread_line), float(gm.total_line), gm.home_team, gm.away_team, roster, "g",
                    datetime(2026, 1, 1, tzinfo=timezone.utc))
            os.environ["PM_NFL_SIM_V4"] = "off"
            os.environ[S.PU.SWITCH] = "0"
            out["v3"] = DA.nfl_game_draws(*args, n=N, seed=SEED, contract_cls=dict)["players"]
            os.environ[S.PU.SWITCH] = "1"
            out["u"] = DA.nfl_game_draws(*args, n=N, seed=SEED, contract_cls=dict)["players"]
            slots = []
            for side, sign in (("home", 1.0), ("away", -1.0)):
                team = getattr(gm, f"{side}_team")
                row = d["x"].loc[(gm.game_id, B.SS.code(team))]
                slots.append(with_passer(roster, team, row.named, (sign * float(gm.spread_line), float(gm.total_line))))
                mean[side] = (row.named, float(row.att_hat), float(row.yards_hat))
            out["new"] = DA.nfl_game_draws(*args, n=N, seed=SEED, contract_cls=dict, slots=tuple(slots))["players"]
            yield gm, out, mean
        print(season, week, flush=True)


def moved(players: dict, mean: dict, kappa: float) -> dict:
    for side, (pid, att, yards) in mean.items():
        players = PQ.apply_passing(players, side, pid, att, yards, kappa, SEED)
    return players


def main() -> None:
    data = load(DATA)[0]
    src = PQ.Sources(DATA, data.games, B.SS.code)
    P.Named(data, src)
    pg = pd.read_pickle(HERE / "_cache" / "passer_games.pkl")
    named = {}
    for r in data.games[data.games.season.isin((2023, 2025, 2026)) & (data.games.gameday < B.SEAL)].itertuples():
        for side in ("home", "away"):
            team = getattr(r, f"{side}_team")
            q = data.starter(team, r.day, r.season, r.week, r.kick)[0]
            if q:
                named[(r.game_id, team)] = q
    x, _ = PS.walk(pg, data.games, named)
    coefs = json.loads((HERE / "passing_model.json").read_text())["coefs"]
    x["att_hat"], x["yards_hat"] = PS.predict(coefs, x)

    stats, T, g, report = S.load()
    A = S.actual_map(g)
    F = S.Fit(stats, T, g, report, S.team_weeks(T, g, report), A, S.old_table(stats, g, T, report))
    d = dict(F=F, stats=stats, layer=S.PL.load_frozen(S.ROOT / "models"), x=x.set_index(["game_id", "team"]))
    S.PU.TABLE_DIR = TABLES.resolve()
    games = S.read("games.csv")
    games = games[(games.game_type == "REG") & (games.gameday < S.CUT) & games.spread_line.notna()]

    links: dict = {}
    for gm, out, mean in run(d, games, {(2023, w) for w in (5, 9, 13, 17)}):
        for kappa in (0.0, 1.0, 2.0, 4.0, 8.0, 16.0):
            p = moved(out["new"], mean, kappa)
            for side in ("home", "away"):
                c = link(p, side)
                if c is not None:
                    links.setdefault(kappa, []).append(c)
    chosen = {k: float(np.mean(v)) for k, v in links.items()}
    kappa = min(chosen, key=lambda k: abs(chosen[k] - TARGET))

    rows, starters, corr = [], [], {v: [] for v in ("v3", "u", "new")}
    weeks = {(int(s), int(w)) for s, w in games[games.season.isin((2025, 2026))][["season", "week"]].itertuples(index=False)}
    for gm, out, mean in run(d, games, weeks):
        out["new"] = moved(out["new"], mean, kappa)
        season, week = int(gm.season), int(gm.week)
        for side in ("home", "away"):
            team, actual = getattr(gm, f"{side}_team"), getattr(gm, f"{side}_qb_id")
            prev = src.last_starter(B.SS.code(team), data.games.set_index("game_id").day[gm.game_id])
            row = dict(game=gm.game_id, season=season, side=side, change=prev != actual)
            row.update({f"named_{v}": (side, actual, "PASSYDS") in out[v] for v in out})
            starters.append(row)
            for v in out:
                c = link(out[v], side)
                if c is not None:
                    corr[v].append(c)
        for key in set().union(*[set(o) for o in out.values()]):
            side, pid, stat = key
            act = A.get((season, week, getattr(gm, f"{side}_team"), pid))
            if stat not in STATS or act is None:
                continue
            actual = getattr(act, STATS[stat], None)
            if stat == "PASSATT":
                r = x[(x.game_id == gm.game_id) & (x.pid == pid)]
                actual = float(r.qb_att.iloc[0]) if len(r) else None
            if actual is None:
                continue
            rows.append(dict(game=gm.game_id, season=season, side=side, pid=pid, stat=STATS[stat], actual=actual,
                             qb=pid == getattr(gm, f"{side}_qb_id"),
                             **{v: out[v][key].mean() if key in out[v] else np.nan for v in out}))
    r, st = pd.DataFrame(rows), pd.DataFrame(starters)
    r = r.merge(st[["game", "side", "change"]], on=["game", "side"])
    res = {"kappa": kappa, "link_2023": chosen, "link_2025_26": {v: float(np.mean(c)) for v, c in corr.items()},
           "team_games": len(st), "starter_named": {v: int(st[f"named_{v}"].sum()) for v in ("v3", "u", "new")}, "stats": {}}
    cuts = {"passyd": r[(r.stat == "passyd") & r.qb], "passyd_change": r[(r.stat == "passyd") & r.qb & r.change],
            "passatt": r[(r.stat == "passatt") & r.qb], "recyd": r[r.stat == "recyd"], "recyd_change": r[(r.stat == "recyd") & r.change],
            "rec": r[r.stat == "rec"]}
    for name, y in cuts.items():
        b = y.dropna(subset=["v3", "u", "new"])
        one = {"rows": len(b), "games": int(b.game.nunique())}
        for v in ("v3", "u", "new"):
            one["sq_" + v] = float(((b[v] - b.actual) ** 2).mean())
            one["lean_" + v] = float((b[v] - b.actual).mean())
        for base in ("v3", "u"):
            diff = (b["new"] - b.actual) ** 2 - (b[base] - b.actual) ** 2
            est, lo, hi, p = S.boot(diff.to_numpy(), b.game.to_numpy())
            one[f"new_minus_{base}"] = dict(diff=est, lo=lo, hi=hi, p=p)
        res["stats"][name] = one
    safe_out(HERE / "sim_results.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(res, indent=1))


main()
