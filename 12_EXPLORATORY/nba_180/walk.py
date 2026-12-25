"""W180.1: walk the box history and ask ``player_credit.tonight_minutes`` for every team-game, with only what was known
before tip. Writes nba_180/cache/minutes.pkl. Run: walk.py <NBA_EVENTS>."""
from __future__ import annotations

import collections
import json
import pickle
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(HERE.parent / "nba_availability"))
import run_w93_1 as W  # noqa: E402
from prediction_market_bot.c1_signal_ingestion import nba_availability as A  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_injury_reports import norm_name  # noqa: E402
from prediction_market_bot.c1_signal_ingestion.nba_point_in_time import tip_table  # noqa: E402
from prediction_market_bot.nba_engine import player_credit as PC  # noqa: E402

SEASONS = (2023, 2024, 2025, 2026)
LEADS = (60, 240)          # minutes before tip: the team side reads the late report, the props the 179.2 hour
OUT = HERE / "cache" / "minutes.pkl"


def read_box(store: Path) -> pd.DataFrame:
    box = pd.concat([pd.read_parquet(store / "player_box" / f"player_box_{s}.parquet",
                                     columns=["game_id", "team_tricode", "person_id", "first_name", "family_name",
                                              "position", "minutes"]).assign(season=s)
                     for s in (2022,) + SEASONS], ignore_index=True)
    sch = pd.concat([pd.read_parquet(store / "schedule" / f"schedule_{s}.parquet", columns=["game_id", "game_date"])
                     for s in (2022,) + SEASONS], ignore_index=True).drop_duplicates("game_id")
    box = box.merge(sch, on="game_id")
    box["date"] = box.game_date.astype(str).str[:10]
    m = box.minutes.fillna("").astype(str).str.extract(r"^(\d+):(\d+)").astype(float)
    box["min"] = (m[0] + m[1] / 60).fillna(0.0)
    box["name"] = [norm_name(f"{a} {b}") for a, b in zip(box.first_name, box.family_name)]
    return box[box["min"] > 0]


def reports(store: Path) -> dict:
    """{(game_id without leading zeros, lead): {name: status}}; a game with no usable report is absent."""
    rd = lambda k: pd.concat([pd.read_parquet(f) for f in sorted((store / k).glob("*.parquet"))], ignore_index=True)
    sched = rd("schedule")
    sched["game_id"] = sched.game_id.astype(str)
    tips = tip_table(sched, rd("espn_schedule"))
    if "game_id" in tips.columns:
        tips = tips.drop_duplicates("game_id").set_index("game_id")
    inj, out = W.load_inj(), {}
    for gid, tip in tips.tip_earliest.items():
        day = tip.tz_convert(A.ET).date()
        for lead in LEADS:
            ts, rep = A.last_report_before_tip(inj.get(day, {}), day, tip.to_pydatetime(), lead)
            if ts is not None:
                out[(str(gid).lstrip("0"), lead)] = rep
    return out


def main(store: Path) -> None:
    box = read_box(store)
    rates = json.loads((ROOT / "12_EXPLORATORY/nba_who_plays/prior_2026.json").read_text())["rates"]
    rep = reports(store)
    games, done, who = [], [], {}
    team_games = collections.defaultdict(list)     # (season, team) -> [{name: minutes}]
    last_team: dict = {}                           # name -> team of his latest game, any season
    history = collections.defaultdict(list)        # (season, name) -> [(team, minutes)]
    roles = collections.defaultdict(collections.Counter)
    prior: dict = {}                               # team -> {name: last season's minutes per game}
    season = None
    for (s, date), day in box.groupby(["season", "date"], sort=True):
        if s != season:
            prior = collections.defaultdict(dict)
            for (ss, n), rows in history.items():
                if ss == s - 1:
                    prior[last_team[n]][n] = sum(m for _t, m in rows) / len(rows)
            season = s
        print(s, date, end="\r", file=sys.stderr)
        tonight = {(g, t): dict(zip(d.name, d["min"])) for (g, t), d in day.groupby(["game_id", "team_tricode"])}
        if s in SEASONS:
            role = {n: max(sorted(c), key=c.get) for n, c in roles.items() if c}
            for (gid, team) in tonight:
                key = str(gid).lstrip("0")
                have = team_games[(s, team)]
                gone = {n for n, t in last_team.items() if t != team}
                here = {n for g in have for n in g} | (set(prior.get(team, {})) if len(have) < PC.N_ROT else set())
                arrived = {n: [m for t, m in history[(s, n)] if t != team] for n in here
                           if last_team.get(n) == team and any(t != team for t, _m in history.get((s, n), []))}
                for lead in LEADS:
                    got = PC.tonight_minutes(have, prior.get(team, {}), rep.get((key, lead)), None, rates, gone - set(arrived),
                                             arrived, role)
                    who[(key, team, lead)] = dict(n_games=len(have), players=got, report=(key, lead) in rep)
        for (gid, team), mins in tonight.items():
            team_games[(s, team)].append(mins)
            for n, m in mins.items():
                last_team[n] = team
                history[(s, n)].append((team, m))
        for r in day[day.position.isin(["G", "F", "C"])].itertuples():
            roles[r.name][r.position] += 1
        for (gid, team), mins in tonight.items():
            done.append((s, date, str(gid).lstrip("0"), team, mins))
    with open(safe_out(OUT), "wb") as f:
        pickle.dump(dict(who=who, played=done, reports=rep), f)
    print("\nteam-games", len(who) // len(LEADS), "with a report at 60", sum(v["report"] for k, v in who.items() if k[2] == 60))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
