# W181.2 NFL quarterback: SPEC (written before any code, pull or score)

## Expert sheet
- Discipline: quarterback valuation at a sportsbook; hierarchical (shrinkage) sports modelling. Terms: expected starter; passer change = starter differs from the team's last game; known change = last starter Out/Doubtful, or a returning starter off the report, on the final injury report; value = points a game against the average passer.
- Chosen: start chance per candidate (logit on report status, practice status, started last week, depth rank, returning starter, dead team); value = EPA a dropback shrunk to a draft/age/experience prior fit on what such passers did; volume then rate inside one simulation. Rejected: fitting anything to closing-line moves (market is never an input, W85).
- Evidence: fit to 2021, choose 2022-23, judge 2024 to Oct 2026 (already judged once in 180.2), paired error against 180.2, 95% by week; distance to the close beside it, not the verdict.
- Reference class: the close; 180.2 rating; public quarterback ratings that start from draft position with decay (nfeloqb, 538 QB VALUE). No published start-chance model found from injury and practice data.
- Failure 1, look-ahead: depth charts or injury rows stamped after kickoff; the night-game date leak; a missing row read as "healthy".
- Failure 2, prior from survivors: backups who kept playing were the good ones, so the prior is the pooled EPA of their first dropbacks, weighted by dropbacks actually had.
- Failure 3, double count: the passer inside team offence and again in the quarterback term; receivers' share and the passer's yards drawn apart, or tied too tightly (.50 against .36).
- Data: nflverse pbp, injuries, snap counts, depth charts, players. Lack: news timing (proxy: final report); practice by day (proxy: final practice status).

## Declared version (one is judged; every other tried is listed in the result with its number)
1. Start chance: logistic, fit 2016-2021; features above plus week 1. The named starter is the highest chance, normalised within team-game.
2. Value: 180.2's form (half-life, shrinkage weight from 180.2's grid) with the prior by draft round bucket, age and prior dropbacks. Rating uses the named starter's value; choose seasons pick the prior dropback weight only.
3. Team without its starter: mean change in runs, sacks and plays when the backup plays, fit 2016-2021, shrunk to zero.
4. Passing: attempts from the game's shape; yards an attempt = passer (shrunk) + opponent; sacks and scrambles out of dropbacks; receivers share the passer's yards, correlation target .36.
5. Comparators: 180.2 rating, plain last-starter rule, the close, a level shift, today's simulated game.
Bar: rating = wrong-starter rate clearly under 12.2% and all-game margin error no worse; player = passing yards clearly better, receiving yards no worse. The 147 are reported, not a pass.
Seal: no outcome of a game on or after 2026-11-01 fits, chooses or judges.
