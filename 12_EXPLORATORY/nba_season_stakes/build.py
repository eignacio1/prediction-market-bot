"""Offline states for 2022-23..2025-26 from the event store, through the SAME code the live function uses. Writes ``states.csv.gz``
(one row per game of season_table.csv.gz, no score columns) and prints the step-3 list. Run from the repo root with PYTHONPATH=src."""
import sys
from pathlib import Path

import pandas as pd

from prediction_market_bot.nba_engine import season_stakes as SS

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from _fence import safe_out  # noqa: E402
RAW = Path("exp_output/NBA_EVENTS/raw")
TABLE = HERE.parent / "nba_joined_run" / "season_table.csv.gz"


def _read(kind, season):
    return pd.read_parquet(RAW / kind / f"{kind}_{season}.parquet")


def box(season):
    """({team: [(date, {name: minutes})]}, {name: (total_minutes, games)}, results) for one season's regular games."""
    sch = _read("schedule", season)
    sch = sch[sch.season_type.isin(["regular-season", "nba-cup"])]
    day = {g: str(d)[:10] for g, d in zip(sch.game_id, sch.game_date)}
    results = [(str(r.game_date)[:10], r.home_team_abbreviation, r.away_team_abbreviation, float(r.home_pts), float(r.away_pts))
               for r in sch[sch.season_type == "regular-season"].itertuples() if pd.notna(r.home_pts)]
    pb = _read("player_box", season)
    pb = pb[pb.game_id.isin(day)]
    floor, totals = {}, {}
    for gid, team, first, last, mins in zip(pb.game_id, pb.team_tricode, pb.first_name, pb.family_name, pb.minutes):
        if not isinstance(mins, str) or ":" not in mins:
            continue
        m, s = mins.split(":")[:2]
        v = float(m) + float(s) / 60.0
        if v <= 0:
            continue
        n = SS.norm_name(f"{first} {last}")
        floor.setdefault(team, {}).setdefault(day[gid], {})[n] = v
        t = totals.setdefault(n, [0.0, 0])
        t[0] += v
        t[1] += 1
    return {t: sorted(v.items()) for t, v in floor.items()}, {n: tuple(t) for n, t in totals.items()}, results


def seasons(years=(2023, 2024, 2025, 2026)):
    out = {}
    for y in years:
        _, prev, _ = box(y - 1)
        floor, _, results = box(y)
        out[y] = SS.Season(y, results, floor, prev)
    return out


def states():
    tab = pd.read_csv(TABLE, dtype={"game_id": str})
    ss = seasons()
    cache, rows = {}, []

    def state(y, team, day):
        if (team, day) not in cache:
            cache[(team, day)] = ss[y].state(team, day)
        return cache[(team, day)]

    for r in tab.itertuples():
        h, a = state(r.season, r.home, r.date), state(r.season, r.away, r.date)
        rows.append(dict(game_id=r.game_id, season=r.season, date=r.date, home=r.home, away=r.away,
                         home_state=h["state"], away_state=a["state"], home_played=h["w"] + h["l"], away_played=a["w"] + a["l"],
                         home_share=h["share"], home_base=h["base"], away_share=a["share"], away_base=a["base"]))
    return pd.DataFrame(rows), ss, cache


def rookie_share(season, team, day):
    """(last ten games, before the deadline): share of floor time to players with no minutes the season before (includes players who
    missed that whole season). Descriptive only; no state reads it. Two-way status has no free dated source."""
    games = [(d, g) for d, g in season.floor[team] if d < day]

    def share(gs):
        total = sum(sum(g.values()) for g in gs)
        return sum(m for g in gs for n, m in g.items() if n not in season.prev) / total

    return share([g for _, g in games[-SS.LAST_N:]]), share([g for d, g in games if d < season.deadline])


def entries(ss, cache):
    """First date each team entered SHUT DOWN or SAFE, with what the definition saw."""
    seen = {}
    for (team, day), s in sorted(cache.items(), key=lambda kv: kv[0][1]):
        if s["state"] in (SS.SHUT, SS.SAFE):
            seen.setdefault((SS.season_of(day), s["state"], team), (day, s))
    lines = []
    for (y, st, team), (day, s) in sorted(seen.items(), key=lambda kv: (kv[0][0], kv[0][1], kv[1][0])):
        n = sum(1 for (t, d), v in cache.items() if t == team and SS.season_of(d) == y and v["state"] == st)
        extra = (f"five {100 * s['share']:.0f}% from {100 * s['base']:.0f}% [{', '.join(s['five'])}] back {s['back']:g}"
                 f" rookies {100 * rookie_share(ss[y], team, day)[0]:.0f}% from {100 * rookie_share(ss[y], team, day)[1]:.0f}%"
                 if st == SS.SHUT else f"seed {s['seed']}")
        lines.append(f"{y} {st:9s} {team} {day} {s['w']}-{s['l']} games_in_state={n} {extra}")
    return lines


if __name__ == "__main__":
    df, ss, cache = states()
    df.to_csv(safe_out("nba_season_stakes/states.csv.gz"), index=False)
    text = "\n".join(entries(ss, cache))
    print(text)
    for y, g in df.groupby("season"):
        both = pd.concat([g.home_state, g.away_state])
        late = g[(g.home_played + g.away_played) / 2 >= 50]
        print(y, both.value_counts().to_dict(), "games with a state:", int(((g.home_state != SS.PLAYING) | (g.away_state != SS.PLAYING)).sum()),
              "late games:", len(late))
    if "--write-list" in sys.argv:
        safe_out("nba_season_stakes/entries.txt").write_text(text + "\n")
