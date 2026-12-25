"""W180.3 step 6: one playoff game priced end to end with every line, and the time and memory of a full slate.
The matchup and its spread and total are an EXAMPLE (the 2026 playoff games are not set); rates use games through 2026 week 9.
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_sim_180/sheet.py <data_dir> <scratch_table_dir> <off|on> [sheet|slate]"""
from __future__ import annotations

import os
import resource
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ARGS = sys.argv[1:]
sys.path.insert(0, str(HERE.parent / "nfl_player_179"))
sys.path.append(str(HERE.parent))
sys.argv = ["study", ARGS[0]]
from _fence import safe_out  # noqa: E402
import study as S  # noqa: E402
sys.path.insert(0, str(HERE))
import build_table as BT  # noqa: E402
from prediction_market_bot.board_draws import producers as PR  # noqa: E402
from prediction_market_bot.nfl_engine import board_v3 as B3  # noqa: E402
from prediction_market_bot.nfl_engine import draws_adapter as DA  # noqa: E402
from prediction_market_bot.nfl_engine.weather_factor import WeatherContext  # noqa: E402

SEASON, WEEK = 2026, 9
HOME, AWAY, LINE, TOTAL = "KC", "BUF", 2.5, 46.5
AS_OF = datetime(2026, 12, 25, tzinfo=timezone.utc)


def main():
    switch, mode = ARGS[2], ARGS[3] if len(ARGS) > 3 else "sheet"
    stats, T, g, report = S.load()
    TW = S.team_weeks(T, g, report)
    F = S.Fit(stats, T, g, report, TW, S.actual_map(g), S.old_table(stats, g, T, report))
    S.PU.TABLE_DIR = Path(ARGS[1]).resolve()
    S.build_table(F, stats, SEASON, WEEK)
    BT.add_volume(F, SEASON, WEEK, S.PU.TABLE_DIR / f"usage_{SEASON}.json")
    roster = DA.roster_asof(S.PL.load_frozen(S.ROOT / "models"), stats, SEASON, WEEK)
    os.environ[S.PU.SWITCH], os.environ["PM_NFL_SIM_V4"] = "1", switch
    cond = B3.GameConditions(WeatherContext(source="none"))
    games = S.read("games.csv")
    slate = games[(games.season == SEASON) & (games.week == WEEK) & games.spread_line.notna()]
    if mode == "slate":
        t0 = time.time()
        for gm in slate.itertuples():
            DA.nfl_game_draws(cond, float(gm.spread_line), float(gm.total_line), gm.home_team, gm.away_team, roster, gm.game_id,
                              AS_OF, n=PR.N_DRAWS["nfl"], contract_cls=dict)
        peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        peak /= 1 if sys.platform != "darwin" else 1024      # macOS reports bytes, Linux kB
        print(f"switch {switch}: {len(slate)} games, {PR.N_DRAWS['nfl']} draws, {time.time() - t0:.1f} s, "
              f"process peak {peak / 1024:.0f} MB")
        return
    d = DA.nfl_game_draws(cond, LINE, TOTAL, HOME, AWAY, roster, "example_playoff", AS_OF, n=100_000, contract_cls=dict)
    h, a = d["home"].astype(int), d["away"].astype(int)
    rng = np.random.default_rng(int(d["seed"]) + 19)         # the playoff rule of producers._no_tie: every tie gets a winner
    side, pts, tied = rng.random(len(h)), np.where(rng.random(len(h)) < B3.OT_FG, 3, 7), h == a
    h = h + np.where(tied & (side < 0.5), pts, 0)
    a = a + np.where(tied & (side >= 0.5), pts, 0)
    m, t = h - a, h + a
    pc = lambda x: f"{np.mean(x):.1%}"
    md = [f"# Example playoff game: {AWAY} at {HOME}, {HOME} -{LINE:g}, total {TOTAL:g} (PM_NFL_SIM_V4={switch})", "",
          f"Example matchup and market numbers; player rates through {SEASON} week {WEEK - 1}. Model `{d['model_id']}`, 100,000 draws.",
          "", "## Moneyline and winning margin", f"- {HOME} wins {pc(m > 0)}, {AWAY} wins {pc(m < 0)}",
          "- margin by exactly: " + ", ".join(f"{k}: {pc(np.abs(m) == k)}" for k in (1, 2, 3, 4, 6, 7, 10, 14)), "",
          "## Spreads (chance the team wins by more than the number)", "| number | " + HOME + " | " + AWAY + " |", "|---|---|---|"]
    md += [f"| {x:g} | {pc(m > x)} | {pc(-m > x)} |" for x in (-6.5, -3.5, -2.5, -1.5, 1.5, 2.5, 3.5, 6.5, 7.5, 10.5, 13.5, 16.5)]
    md += ["", "## Game total", "| over | chance |", "|---|---|"]
    md += [f"| {x:g} | {pc(t > x)} |" for x in (37.5, 40.5, 43.5, 46.5, 49.5, 52.5, 55.5)]
    md += ["", "## Team totals", "| over | " + HOME + " | " + AWAY + " |", "|---|---|---|"]
    md += [f"| {x:g} | {pc(h > x)} | {pc(a > x)} |" for x in (13.5, 17.5, 20.5, 23.5, 27.5, 30.5)]
    md += ["", "## Players", "| team | player | stat | mean | line (nearest half) | over |", "|---|---|---|---|---|---|"]
    codes = dict(kv.rsplit("=", 1) for kv in d["inputs_stamp"].get("player_codes", "").split(";") if "=" in kv)
    top = {}
    for (side_, pid, stat), v in d["players"].items():
        if stat in ("PASSYDS", "RECYDS", "RSHYDS", "REC"):
            top.setdefault((side_, stat), []).append((float(v.mean()), pid, v))
    for (side_, stat), rows in sorted(top.items()):
        for mean, pid, v in sorted(rows, key=lambda x: -x[0])[:{"PASSYDS": 1, "RECYDS": 3, "RSHYDS": 2, "REC": 3}[stat]]:
            line = np.floor(np.median(v)) + 0.5
            md.append(f"| {HOME if side_ == 'home' else AWAY} | {codes.get(side_ + ':' + pid, pid)} | {stat} | {mean:.1f} | {line:g} | {pc(v > line)} |")
    wr = max(top[("home", "RECYDS")], key=lambda x: x[0])
    qb = max(top[("home", "PASSYDS")], key=lambda x: x[0])
    legs = {f"{HOME} wins": m > 0, f"over {TOTAL:g}": t > TOTAL, f"{HOME} passer over {np.floor(np.median(qb[2])) + 0.5:g}":
            qb[2] > np.floor(np.median(qb[2])) + 0.5, f"{HOME} top receiver over {np.floor(np.median(wr[2])) + 0.5:g}":
            wr[2] > np.floor(np.median(wr[2])) + 0.5}
    joint = np.ones(len(h), bool)
    for v in legs.values():
        joint &= v
    md += ["", "## One four-leg parlay", "- legs: " + "; ".join(f"{k} {pc(v)}" for k, v in legs.items()),
           f"- all four together {joint.mean():.1%}; legs multiplied {np.prod([v.mean() for v in legs.values()]):.1%}",
           "- the passer-receiver link in these draws (about .49 for the top receiver) is stronger than in life (.36): treat a parlay with both legs as too high"]
    safe_out(HERE / f"PLAYOFF_SHEET_{switch}.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


main()
