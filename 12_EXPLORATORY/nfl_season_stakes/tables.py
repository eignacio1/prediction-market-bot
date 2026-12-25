"""W178.6 step 5: Week 17 and Week 18 tables. RERUN EVERY MONDAY after that night's game, with the store refreshed:
  PYTHONPATH=src:12_EXPLORATORY/nfl_season_stakes python3 12_EXPLORATORY/nfl_season_stakes/tables.py --results-before YYYY-MM-DD
(the date is the Tuesday). Writes stakes_<season>.json (read by the draws hook) and TABLES_<season>.md. Unplayed games are coin flips."""
from __future__ import annotations

import argparse
import json
import random
from collections import Counter

import pandas as pd

from fit import HERE, SS, STORE, schedule, safe_out, season_games

OUTER, INNER = 400, 600
SHORT = {"LOCKED_BYE": "bye locked", "LOCKED": "seed locked", "BYE": "bye in play", "ALIVE": "playing for place/seed", "OUT": "eliminated", "UNKNOWN": "unknown"}


def probabilities(games: list, season: int, week: int, before: str) -> tuple:
    """({team: {state at that week's kickoff: chance}}, {team: chance it has clinched by then})."""
    played, open_games = SS.split_games(games, before, 99)
    later = {(SS.code(g["home_team"]), SS.code(g["away_team"])) for g in games if int(g["week"]) >= week}
    between = [g for g in open_games if g not in later]
    target = [g for g in open_games if g in later]
    rng = random.Random(SS.SEED + week)
    n, count, clinch = (OUTER if between else 1), Counter(), Counter()
    for _ in range(n):
        done = played + [(h, a, float(rng.getrandbits(1))) for h, a in between]
        got: set = set()
        for team, state in SS.states(done, target, season, samples=INNER if between else SS.SAMPLES, clinched=got).items():
            count[(team, state)] += 1
        clinch.update(got)
    probs: dict = {t: {} for t in SS.DIV}
    for (team, state), c in count.items():
        probs[team][state] = round(c / n, 4)
    return probs, {t: clinch[t] / n for t in SS.DIV}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--season", type=int, default=2026)
    ap.add_argument("--results-before", required=True)
    args = ap.parse_args()
    season, before = args.season, args.results_before
    games = season_games(schedule(), season)
    last = max(int(g["week"]) for g in games)
    sn = pd.read_parquet(STORE / "snaps" / f"snaps_{season}.parquet")
    sn = sn[sn.game_type == "REG"].assign(team=lambda d: d.team.map(SS.code))
    done_weeks = [int(g["week"]) for g in games if str(g["gameday"]) < before and pd.notna(g["home_score"])]
    cutoff = min(last - 1, max(done_weeks) + 1)
    missing = set(range(1, cutoff)) - set(int(w) for w in sn.week.unique())
    if missing:
        raise SystemExit(f"snap file is missing weeks {sorted(missing)}: refresh the store first")
    starting = {t: SS.starters(g.to_dict("records"), cutoff) for t, g in sn.groupby("team")}
    table = SS.load_snap_table()
    doc = {"results_before": before, "season": season, "snaps_through_week": cutoff - 1, "weeks": {}}
    md = [f"# NFL {season}: what each team is playing for", "",
          f"**Rerun every Monday.** Results before {before}; starters from snaps through week {cutoff - 1}. Games not yet played are coin flips.",
          "Each cell is the share of usual snaps: **if he plays** / counting the chance he sits (chance he sits). Props use the first number.",
          "No team had its seed locked going into the week before last in 2016-2025, so any 'locked' chance in that week uses the all-team rate: no history.", ""]
    for week in (last - 1, last):
        days = sorted(str(g["gameday"]) for g in games if int(g["week"]) == week)
        probs, clinch = probabilities(games, season, week, before)
        slot = "last" if week == last else "penultimate"
        teams = {}
        md += [f"## Week {week} ({days[0]} to {days[-1]})", "",
               "| Team (QB) | Playing for (chance at kickoff) | In playoffs already | QB | RB | WR | TE |", "|---|---|---|---|---|---|---|"]
        order = ["LOCKED_BYE", "LOCKED", "BYE", "ALIVE", "UNKNOWN", "OUT"]
        for team in sorted(SS.DIV, key=lambda t: ([-probs[t].get(s, 0.0) for s in order], t)):
            factors = {pos: SS.mix_factors(table, slot, probs[team], pos) for pos in SS.USUAL_MIN}
            players = [{"name": p["name"], "pos": p["pos"], "usual": round(p["usual"], 3), "expected": round(factors[p["pos"]][0], 3),
                        "if_plays": round(factors[p["pos"]][1], 3)} for p in starting.get(team, [])]
            teams[team] = {"state_probs": probs[team], "clinched": round(clinch[team], 3), "players": players,
                           "why": SS.sentence(team, probs[team], factors)}
            shown = ", ".join(f"{SHORT[s]} {p:.0%}" for s, p in sorted(probs[team].items(), key=lambda kv: -kv[1]) if p >= 0.01)
            qb = next((p["name"] for p in players if p["pos"] == "QB"), "no settled QB")
            cells = [f"{factors[pos][1]:.0%} / {factors[pos][0]:.0%} ({1 - factors[pos][0] / factors[pos][1]:.0%})" for pos in SS.USUAL_MIN]
            md.append(f"| {team} ({qb}) | {shown} | {clinch[team]:.0%} | " + " | ".join(cells) + " |")
        doc["weeks"][str(week)] = {"first_day": days[0], "last_day": days[-1], "teams": teams}
        md.append("")
    safe_out(HERE / f"stakes_{season}.json").write_text(json.dumps(doc, separators=(",", ":")))
    safe_out(HERE / f"TABLES_{season}.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
