"""W179.4 step 2: the Week 18 slate priced with PM_NFL_SEASON_STAKES off and on. A demonstration, not a price:
Week 18 has no posted lines yet (every game gets the placeholder below), no weather, no matchup book, no injuries,
and the stakes table is a temp copy whose results date is moved to WEEK18_RUN so the 8-day age rule passes.
  PYTHONPATH=src python3 12_EXPLORATORY/nfl_price_179/week18_slate.py <passyds_cache dir> [out.md]
"""
from __future__ import annotations

import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _fence import safe_out  # noqa: E402

from prediction_market_bot.nfl_engine import board_v3 as B3  # noqa: E402
from prediction_market_bot.nfl_engine import draws_adapter as A  # noqa: E402
from prediction_market_bot.nfl_engine import player_layer as PL  # noqa: E402
from prediction_market_bot.nfl_engine import season_stakes_nfl as SS  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
LINE, TOTAL = 0.0, 44.5            # placeholders: no Week 18 line is posted
WEEK18_RUN = "2027-01-05"          # the Tuesday before Week 18, when the real table would be rebuilt
AS_OF = datetime(2027, 1, 10, 15, tzinfo=timezone.utc)
N, SEED = 20000, 20261201
# Yards and counts are priced as P(stat >= N); N is the player's median with the switch off (at least 1). TD is P(1+).
STATS = ("PASSYDS", "PASSTDS", "RSHYDS", "RECYDS", "REC", "TD")


def draws(game, roster, stamps):
    cond = B3.GameConditions(weather=B3.WeatherContext("none", str(game["roof"] or "outdoors")))
    g = A.nfl_game_draws(cond, LINE, TOTAL, game["home"], game["away"], roster, f"2026_18_{game['away']}_{game['home']}", AS_OF, n=N, seed=SEED, stamps=stamps)
    return SS.scale_passing(g)


def main() -> None:
    cache = Path(sys.argv[1])
    sched = pd.read_csv(ROOT / "src/prediction_market_bot/decision_trees/filter_data/nfl_schedule.csv")
    week = sched[(sched.season == 2026) & (sched.week == 18)]
    doc = json.loads((SS.FOLDER / "stakes_2026.json").read_text())
    states = {t: max(v["state_probs"].items(), key=lambda kv: kv[1])[0] for t, v in doc["weeks"]["18"]["teams"].items()}
    scratch = tempfile.TemporaryDirectory(dir=safe_out(Path(__file__).resolve().parent))  # removed when the run ends
    tmp = Path(scratch.name)
    safe_out(tmp / "stakes_2026.json").write_text(json.dumps({**doc, "results_before": WEEK18_RUN}))

    layer = PL.load_frozen(ROOT / "models")
    wk = PL.load_week_stats(cache, range(2018, 2027), columns=PL.RUNTIME_COLS)
    roster = A.roster_asof(layer, wk, 2026, 18)
    names = {r["pid"]: r["name"] for recs in roster.by_key.values() for r in recs}

    games, props = [], []
    for _, game in week.iterrows():
        h, a = game["home"], game["away"]
        if not any(states.get(SS.code(t)) in ("LOCKED_BYE", "LOCKED", "BYE", "ALIVE") for t in (h, a)):
            continue
        os.environ["PM_NFL_SEASON_STAKES"] = "0"
        r_off, s_off = SS.apply_weekly(roster, AS_OF, h, a, folder=tmp)
        off = draws(game, r_off, s_off)
        os.environ["PM_NFL_SEASON_STAKES"] = "1"
        r_on, s_on = SS.apply_weekly(roster, AS_OF, h, a, folder=tmp)
        on = draws(game, r_on, s_on)
        if "season_stakes" not in s_on or str(s_on["season_stakes"]).startswith("not_applied"):
            raise SystemExit(f"{a}@{h}: hook did not apply: {s_on}")
        games.append((f"{a} @ {h}", states.get(SS.code(h)), states.get(SS.code(a)), int((np.asarray(off.home) != np.asarray(on.home)).sum()
                     + (np.asarray(off.away) != np.asarray(on.away)).sum())))
        for key in sorted(set(off.players) & set(on.players)):
            side, pid, stat = key
            if stat not in STATS:
                continue
            x, y = np.asarray(off.players[key]), np.asarray(on.players[key])
            strike = 1 if stat == "TD" else max(1, int(np.median(x)))
            p0, p1 = float((x >= strike).mean()), float((y >= strike).mean())
            team = h if side == "home" else a
            props.append((abs(p1 - p0), names.get(pid, pid), team, states.get(SS.code(team)), stat, strike, p0, p1, float(x.mean()), float(y.mean())))

    out = ["# Week 18 slate, season-stakes switch off and on (demonstration, not a price)", "",
           f"Placeholder line {LINE:g}, total {TOTAL:g} for every game; table from results before {doc['results_before']}, redated to {WEEK18_RUN}; "
           f"{N:,} draws, seed {SEED}. Rerun after the real Week 17 results and lines.", "",
           "With one placeholder line and no matchup terms every team's passing volume is the same, so quarterbacks look alike with the switch off.", "",
           "| Game | Home plays for | Away plays for | Scores changed by the switch |", "|---|---|---|---|"]
    out += [f"| {g} | {hs} | {as_} | {d} |" for g, hs, as_, d in games]
    out += ["", f"{len(props)} props compared in {len(games)} games. The ten that move most:", "",
            "| Player | Team | State | Prop | Chance off | Chance on | Mean off | Mean on |", "|---|---|---|---|---|---|---|---|"]
    for _, name, team, state, stat, strike, p0, p1, m0, m1 in sorted(props, reverse=True)[:10]:
        out.append(f"| {name} | {team} | {state} | {stat} {strike}+ | {p0:.1%} | {p1:.1%} | {m0:.1f} | {m1:.1f} |")
    text = "\n".join(out) + "\n"
    if len(sys.argv) > 2:
        safe_out(Path(sys.argv[2]).resolve()).write_text(text)
    print(text)


if __name__ == "__main__":
    main()
