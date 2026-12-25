"""W178.1 after the verdict: live-equals-offline, speed and memory, days to believe a change, the seven teams, what the total shift is.
Nothing here chooses a setting. Usage: python checks.py <NBA event store raw dir> [ESPN box.json]
"""
from __future__ import annotations

import json
import random
import sys
import time
import tracemalloc
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "src"))
import run as R                                                  # noqa: E402
from _fence import safe_out                                      # noqa: E402  (run put its folder on the path)
from prediction_market_bot.nba_engine import team_form as T      # noqa: E402

SEVEN = ("MIL", "MEM", "WAS", "SAC", "DAL", "BKN", "UTA")
DATES = ("2026-02-01", "2026-03-01", "2026-04-01")


def live_inputs(raw, table):
    """The event store's 2025-26 box, in the live stores' shape (parse_box player_rows, parse_attempts)."""
    p = pd.read_parquet(Path(raw) / "player_box/player_box_2026.parquet")
    p["gid"] = p.game_id.astype(int)
    day = dict(zip(table.game_id, table.date))
    rows, att = defaultdict(list), defaultdict(list)
    for r in p[p.gid.isin(table.game_id)].itertuples():
        mins = R.mmss(r.minutes)
        if mins > 0:
            key = (r.team_tricode, "%s %s" % (r.first_name, r.family_name))
            rows[key].append((day[r.gid], dict(min=mins, threes=float(r.three_pointers_made))))
            att[key].append((day[r.gid], float(r.three_pointers_attempted)))
    res = [dict(game_id=r.game_id, date=r.date, home=r.home, away=r.away, eng_margin=r.eng_margin, eng_total=r.eng_total,
                margin=r.margin, total=r.total) for r in table.itertuples()]
    return dict(residuals=res, player_rows=dict(rows), attempts=dict(att))


def equality(raw, table, offline):
    inputs = live_inputs(raw, table)
    names = [n for _, n in inputs["player_rows"]]
    picks = random.Random(20261224).sample(list(table.itertuples()), 50)
    gaps = []
    for g in picks:
        got = T.shift(g.home, g.away, g.date, g.date, inputs)
        want = offline[g.game_id]
        gaps.append(max(abs(got["margin"] - want[0]), abs(got["total"] - want[1])))
    last = table.iloc[-1]
    t0 = time.perf_counter()
    T.shift(last.home, last.away, last.date, last.date, inputs)
    secs = time.perf_counter() - t0
    tracemalloc.start()
    T.shift(last.home, last.away, last.date, last.date, inputs)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return dict(games=50, max_gap=round(max(gaps), 6), seconds_full_season=round(secs, 3), peak_mb_in_call=round(peak / 2**20, 1),
                player_rows=len(names))


def days_to_believe(table):
    """A true +2.5 offence, +2.5 defence step for each team in turn on 15 January, noise-free, on the real 2025-26 schedule."""
    L = T.LIVE
    out = {}
    for label, jump_date in (("no trade", None), ("with a trade jump", "2026-01-15")):
        games, days, raw_at = [], [], defaultdict(list)
        for team in sorted(set(table.home)):
            f = T.Filter(obs_var=L["obs_var"], deadline=T.deadline_for("2025-10-21"),
                         jumps={team: [jump_date]} if jump_date else {}, **L["settings"])
            n, first_half, first_day = 0, None, None
            for date, g in table.groupby("date", sort=True):
                rows = []
                for x in g.itertuples():
                    rh = ra = 0.0
                    if date >= "2026-01-15":
                        rh = 2.5 if x.home == team else (-2.5 if x.away == team else 0.0)     # own offence / opponent's defence
                        ra = 2.5 if x.away == team else (-2.5 if x.home == team else 0.0)
                    rows.append((x.game_id, x.home, x.away, rh, ra, 0.0, 0.0))
                f.update_date(date, rows)
                if date >= "2026-01-15" and team in set(g.home) | set(g.away):
                    n += 1
                    o, d = f.read(team, date)
                    raw_at[n].append(o + d)
                    if first_half is None and o + d >= 2.5:
                        first_half = n
                        first_day = (pd.Timestamp(date) - pd.Timestamp("2026-01-15")).days
            games.append(first_half)
            days.append(first_day)
        med = lambda v: None if any(x is None for x in v) else float(np.median(v))
        out[label] = dict(games_to_half_raw=med(games), days_to_half_raw=med(days),
                          raw_after_games={k: round(float(np.mean(raw_at[k])), 2) for k in (1, 3, 5, 10, 20)},
                          applied_after_games={k: round(float(np.mean(raw_at[k])) * L["beta_margin"], 2) for k in (1, 3, 5, 10, 20)})
    return out


def seven(table, sd):
    """Each team's rating against an average team, in margin points, and Kalshi's team view from its last 30 days of prices."""
    L = T.LIVE
    f = T.Filter(obs_var=L["obs_var"], deadline=T.deadline_for("2025-10-21"), jumps=sd["jumps"], **L["settings"])
    teams = sorted(set(table.home))
    snaps, todo = {}, list(DATES)
    for date in sorted(sd["dates"]) + ["9999"]:
        while todo and date >= todo[0]:
            v = {t: sum(f.read(t, todo[0])) for t in teams}
            mean = sum(v.values()) / len(v)
            snaps[todo.pop(0)] = {t: L["beta_margin"] * (v[t] - mean) for t in teams}
        if date == "9999":
            break
        f.update_date(date, sorted(sd["dates"][date], key=lambda x: str(x[0])))
    out = {}
    w = table[table.kalshi_margin.notna()]
    for day in DATES:
        lo = str((pd.Timestamp(day) - pd.Timedelta(days=30)).date())
        g = w[(w.date >= lo) & (w.date < day)]
        X = np.array([[(t == h) - (t == a) for t in teams] for h, a in zip(g.home, g.away)], float)
        k = np.linalg.lstsq(X, (g.kalshi_margin - g.eng_margin).to_numpy(), rcond=None)[0]
        for i, t in enumerate(teams):
            if t in SEVEN:
                out.setdefault(t, {})[day] = dict(ours=round(snaps[day][t], 1), kalshi=round(float(k[i]), 1), kalshi_games=len(g))
    return out


def total_level(d, seasons):
    """How much of the total improvement is only the league scoring above or below the engine this season (a running mean)."""
    level = {}
    for s, sd in seasons.items():
        g = sd["table"]
        by_day = (g.total - g.eng_total).groupby(g.date).agg(["sum", "count"])
        prior = (by_day["sum"].cumsum() - by_day["sum"]) / (by_day["count"].cumsum() - by_day["count"] + 30)
        level.update(dict(zip(g.game_id, g.date.map(prior.fillna(0.0)))))
    sh = pd.read_csv(HERE / "shift.csv.gz").set_index("game_id")
    x = d.set_index("game_id")
    res, lv, f = x.total - x.eng_total, pd.Series(level).reindex(x.index), sh.shift_total.reindex(x.index)
    pre = x.season.isin(R.PRE)
    return dict(residual_by_season={int(s): round(float(v), 2) for s, v in res.groupby(x.season).mean().items()},
                shift_by_season={int(s): round(float(v), 2) for s, v in f.groupby(x.season).mean().items()},
                change_league_level_only=round(float((((res - lv) ** 2) - res ** 2)[pre].mean()), 2),
                change_f_all=round(float((((res - f) ** 2) - res ** 2)[pre].mean()), 2),
                change_f_all_over_level=round(float((((res - f) ** 2) - (res - lv) ** 2)[pre].mean()), 2))


def espn_smoke(path):
    """The live stores' own parsers on a real ESPN box file, games before 2026-11-01 only: do the player rows join? No scores used."""
    from prediction_market_bot.pregame_shadow import nba_engine_props_c2_forecaster as C2
    from prediction_market_bot.pregame_shadow import nba_engine_props_forecaster as F
    box = {k: g for k, g in json.loads(Path(path).read_text()).items() if g["date"] < "2026-11-01"}
    games, rows = F.parse_box(box)
    res = [dict(game_id=k, date=g["date"], home=g["home"], away=g["away"]) for k, g in games.items()]
    threes, minutes = T._match(res, rows, C2.parse_attempts(box))
    total = sum(len(v) for v in rows.values())
    return dict(games=len(games), player_rows=total, joined_minutes=len(minutes), joined_attempts=len(threes))


def main(raw, box=None):
    d, seasons = R.load(raw)
    table = seasons[2026]["table"]
    sh = pd.read_csv(HERE / "shift.csv.gz").set_index("game_id")
    offline = {g: (sh.shift_margin[g], sh.shift_total[g]) for g in table.game_id}
    out = dict(equality=equality(raw, table, offline), days_to_believe=days_to_believe(table), seven=seven(table, seasons[2026]),
               total=total_level(d, seasons), jumps_2026={k: v for k, v in sorted(seasons[2026]["jumps"].items())})
    if box:
        out["espn_smoke"] = espn_smoke(box)
    safe_out("nba_team_form/checks.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(*sys.argv[1:])
