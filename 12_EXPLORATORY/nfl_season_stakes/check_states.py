"""W178.6: states against what happened. Run after fit.py: PYTHONPATH=src python3 12_EXPLORATORY/nfl_season_stakes/check_states.py"""
import pandas as pd

from fit import HERE, SEASONS, SS, schedule, safe_out, season_games

sched, ts = schedule(), pd.read_csv(HERE / "team_states.csv")
lines, bad = [], 0
for season in SEASONS:
    games = season_games(sched, season)
    played, _ = SS.split_games(games, "9999", 99)
    tb = SS._Table(played)
    post = sched[(sched.season == season) & (sched.game_type != "REG")]
    real = {SS.code(t) for t in list(post.home_team) + list(post.away_team)}
    final = {}
    for conf in SS.CONFS:
        final.update(SS.seeds(tb, conf, SS.n_seeds(season))[0])
    computed = {t for t, s in final.items() if s}
    if computed != real:
        bad += 1
        lines.append(f"{season}: final playoff field differs; computed only {sorted(computed - real)}, real only {sorted(real - computed)}")
    for r in ts[ts.season == season].itertuples():
        seed = final[r.team]
        wrong = (r.state == "OUT" and r.team in real) or (r.state == "LOCKED_BYE" and seed not in SS.bye_seeds(season)) or (r.state == "LOCKED" and r.team not in real)
        if wrong:
            bad += 1
            lines.append(f"{season} w{r.week} {r.team} {r.state} but final seed {seed}")
    if season >= 2024:
        for week, g in ts[ts.season == season].groupby("week"):
            lines.append(f"{season} week {week}: " + " | ".join(
                f"{st}: " + " ".join(f"{t}({final[t] or '-'})" for t in sorted(x.team)) for st, x in g.groupby("state")))
lines.append(f"contradictions with what happened: {bad}")
safe_out(HERE / "STATES_CHECK.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
