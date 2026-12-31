# W188.3 SPEC: football's ratings, starters and quarterback dates rebuild every week

## Expert sheet
- Discipline: football rating models run by a sportsbook trading desk. Terms: as-of (day a number was knowable), age limit (oldest file the price accepts), fail closed (keep the last good file and go red).
- Method: rebuild from public nflverse releases on a schedule (the existing `weekly.py`, unchanged maths), gate the output, commit only a passing file. Rejected: patching last week's ratings with a margin adjustment (a patch, and it drifts).
- Evidence: rebuild week 17 and compare every number with the file in git; three broken inputs refused in tests. Dome and cold: fit on 2016 to 2023 only, judged once on 2024 to 2026 (before 2026-11-01) against 13.17 and the close 12.91, 90% by week.
- Reference class: weekly power-rating jobs; a stale or half file is worse than none.
- Likely failures: (1) a source not yet updated reads as healthy (empty injuries = healthy team); (2) a date nobody published enters the dates file; (3) a result after an as-of leaks into ratings.
- Data: have nflverse history, Open-Meteo forecast, Muse replies in the private archive. Lack: a standing Muse job that dates NEW starter changes. Proxy: none; undated changes are listed, never dated by us.
- Search (10 min): nothing better on method. Cold alone barely moves totals, domes and wind matter (covers.com/nfl/how-temperature-impacts-nfl-games, 4for4.com/how-does-cold-weather-impact-nfl-scoring), so expect cold to fail.

## Rebuild: what it needs and when it is public
| Piece | Source | Public |
|---|---|---|
| results, lines, coming matchups | nflverse games.csv | nightly after games; a playoff round after the round before it |
| plays, team week stats, snaps | nflverse releases | by the next day; rechecked in week (stat corrections Wed/Thu) |
| injury designations | nflverse injuries | Wed to Fri practice reports; designations Fri |
| depth charts, rosters, players | nflverse | daily |
| wind, temperature | Open-Meteo forecast | 16 days ahead |
| dates of new starter changes | Muse reply rows | only when Muse is asked |

## Age limits against every football day left (dates of the playoff rounds are the league calendar, not yet in games.csv)
Limits: ratings and passers 9 days from the week's as-of (`MAX_STATE_AGE_DAYS`); who-is-out 7 days; store files 9 days (scan); quarterback dates none; schedule file: playoff rows added by hand.
"By hand" = the files of 12-25 as they are today. "With the job" = Tuesday and Friday runs, oldest possible age at kickoff.

| Day | Games | Ratings by hand (age) | With the job |
|---|---|---|---|
| 12-31, 01-02, 01-03 | week 17 | 6, 8, 9 days: last day is 01-03 | hand rebuild before 01-03 |
| 01-04 | week 17 | 10: refused | hand rebuild |
| 01-10 | week 18 | 16: refused | 2 (Fri) |
| 01-16 to 01-18 | wild card | refused | 1 to 3 |
| 01-23, 01-24 | divisional | refused | 1, 2 |
| 01-31 | conference | refused | 2 |
| 02-14 | Super Bowl | refused | 2 |

The who-is-out list (7 days) is rebuilt by the same runs, so it stays under 4 days. One missed run leaves 5 to 6 days (inside both limits); two missed in a row can break the 7-day limit, so the scan goes red at 5 days.

## Build
1. `.github/workflows/nfl_ratings_weekly.yml`, Tuesday and Friday, off unless repository variable `PM_NFL_WEEKLY_REBUILD=on`.
2. `12_EXPLORATORY/nfl_weekly_188/rebuild.py`: fetch into a temp folder, build into a temp folder, check, then replace. Checks: every scheduled game of the coming weeks present; 32 teams; finite numbers; no team's rating moves more than a set step in a week; who-is-out list filled and not older.
3. Quarterback dates: Muse reply rows give id, verdict, first date, starter only. CONFIRMED with a date flows in; everything else is listed.
4. Red: a ratings-age line in `scripts/nfl_store_staleness.py`, and the job itself fails.
