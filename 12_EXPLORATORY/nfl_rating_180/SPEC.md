# W180.2: NFL game rating (one margin, one total). Written before any new code or score (2026-12-25)

## Expert sheet
- Discipline: football power ratings (opponent-adjusted efficiency, QB-separated). Terms: rating = expected points against an average team on a neutral field; QB value = shrunk EPA per dropback; unit = OL, SK, DL, BK, CB.
- Method: walk-forward weighted ridge (M2) plus a shrunk QB value and one added term per absence/context. Rejected: Bayesian state-space (Glickman-Stern, https://iggysiegel.github.io/NFL/): same information, no sampler budget, harder to run live off server.
- Also read: Elo QB adjustment (https://fivethirtyeight.com/methodology/how-our-nfl-predictions-work), FPI carryover inputs (https://global.espn.com/blog/statsinfo/post/_/id/123048/a-guide-to-nfl-fpi), PFF career-prior QB shrinkage (https://pff.com/news/nfl-week-1-quarterback-rankings-2021). Nothing found from 2025 that replaces this.
- Evidence: M1 squared error on results, 95% interval by week (cluster bootstrap), walk forward, known before kickoff. Close = ruler only. MDE printed before judging.
- Reference class: all NFL games 2016-2026 (nflverse), about 272 a season.
- Failure modes here: (1) the QB who played leaking in as the expected starter; (2) counting an absence the rating already holds; (3) choosing many variants and reporting the best.
- Have: pbp, games.csv, injuries, snaps, draft. Lack: timestamped injury reports, pre-season roster/coach ratings (proxy: fitted carryover), historical forecasts (proxy: observed wind, so the wind term is an upper bound).

## What a sharp rating holds that ours does not, in expected points (guess, before measuring)
1. The expected quarterback's own value: 3 to 7 points in the games where he changes.
2. Last season carried over and shrunk (September): 1 to 3.
3. Starters out other than the QB (W77.2: the close moves .67 of our term): 0.5 to 1.5.
4. Garbage time and turnover luck weighted down: 0.3 to 1.
5. Wind on totals: 1 to 4 in the few windy games, about 0.2 on average.
6. Byes and short weeks: under 1. 7. Home edge that changes by season: under 0.5. 8. Weeks 17 and 18 stakes: large, rare.

## The one version to be judged
- Observation per team-game: points scored blended with EPA-based points; plays with win probability outside [w, 1-w] down-weighted; turnover EPA scaled down.
- Ridge offence and defence per team, fitted on games before the target week; time decay plus an extra discount per season crossed; home edge one value per season, shrunk to the earlier seasons'; neutral site 0.
- QB: shrunk EPA per dropback with a prior by draft status (first round rookie against other/backup). The team's observation is credited net of the passers used; the expected starter is added back.
- Expected starter: EXP-037's projected starter (last completed game's starter); if the final report lists him Out or Doubtful, the team's most recent other starter not Out, else the backup prior. The error rate is listed.
- Added terms, sign written now; a term whose 2016-2021 fit has the other sign is set to 0:
  own OL, SK out: own points DOWN. Opponent DL, BK, CB out: own points UP. Short week (rest < 6): road margin DOWN. Off a bye: own margin UP.
  Wind over 10 mph: total DOWN. Week 17/18, team locked or eliminated against a team with something at stake: its margin DOWN.
- Fit 2016-2021 (2016 and 2017 warm up), choose the settings on 2022-2023, judge 2024, 2025 and 2026 games before 2026-11-01. No result on or after 2026-11-01 fits, chooses or judges anything.

## Pass rule
Margin squared error below the plain lead's (240 day half-life, teams only) on the judge games, 95% by week clear of zero; otherwise "not proven", logged only.
Beside it, never a pass: total error, EXP-037's frozen model on the same games, distance to the close before and after, the twenty largest differences.
