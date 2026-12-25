# W180.4 SPEC — one baseball simulation for March (written 2026-12-25, before any code, pull or score)

## Expert sheet
Discipline: head of baseball simulation. Terms: PA by lineup spot, removal hazard, times through order, home advantage, park factor, log5.
Chosen: one PA-level Monte Carlo; corrections enter where they act (trips = removal chance per later trip; home = PA odds; park = game total). Rejected: a level shift on each price (kept only as the comparator: it cannot keep hitters adding to the team).
Evidence: fit on 2024-25, judge 2026, date-clustered 95%, one declared version. Reference: MLB glossary / SABR on starters pulled earlier; Savant park factors (home vs road, by hand); BP schedule-adjusted park regression.
Links: https://www.mlb.com/glossary/miscellaneous/third-time-through-the-order-penalty · https://sabr.org/journal/article/balancing-starter-and-bullpen-workloads-in-a-seven-game-postseason-series/ · https://www.baseballprospectus.com/news/article/64534/an-updated-system-of-park-factors-and-volatility/ · https://baseballsavant.mlb.com/leaderboard/statcast-park-factors
Failure modes here: (1) look-ahead through full-season park/removal fits; (2) counting a park or home edge twice (hitters' own records carry both); (3) fixing trips and runners separately so one undoes the other.
Data: have PA, pitches, lineups as played 2024-26, scores by schedule route. Lack weather, posted lineups, roof state. Proxy: park = runs with team strength removed.

## Declared version (the only one judged)
1. Base-running: the measured transition table (W179.5), extended to keep each batter's PA, hits, total bases, HR, K. Table and league rates for season Y from seasons before Y (2024: itself, warm-up).
2. Trips: a starter is removed before his 2nd..6th trip with a chance by (trip, batting spot group, home/away, score margin), counted from real 2024-25 games. After removal the slot keeps batting (team runs unchanged), but the starter gets no more stats. Home does not bat in the 9th when ahead.
3. Home field: per PA class, rate when home bats / rate when away bats, innings 1-8 only (the 9th is selected on score), from seasons before the judged one; split evenly in log odds between the two sides. No tuning knob.
4. Park (game totals only): per season 2015..Y-1, runs by a team in a game = league + offence(team) + defence(opponent) + home + park(venue); ridge on the team terms. Park estimates pooled over seasons of the same venue build, shrunk by between-park over total variance. New venue id or a listed rebuild restarts it.
5. Game prices: W179.5's declared least squares (expected margin and total + moving rating + starter K change), fit 2025, plus the park term in the total equation. The draws are exponentially tilted to the two fitted means, so every game and team price comes from one distribution. Hitter prices come from the untilted draws.

## Judged once, on 2026 (regular season)
- Games: margin SE + total SE, against (a) W179.5's version and (b) a plain level shift of the engine as it is. 95% by date.
- Hitters (starting nine): hits 1+ and 2+, total bases 2+, HR 1+, K 1+: bias and log loss against the engine as it is and against a logit level shift fitted on 2024-25. 95% by date.
- Kalshi: distance in runs by park, total Brier before and after. 2026 quotes are a THIRD use: description only, never a fit or a verdict.
- Bar: home win rate inside sampling error in 2024, 2025, 2026; hits and total bases bias inside sampling error in 2026; the challenger prices one slate end to end.
- A piece that does not help results stays out. Any other version tried is listed in RESULT with its number.
- Step 1 (reproduction, 300 games of 2026, seed fixed) is a diagnostic, not a judged version.

## Not touched
Frozen engine files (import only), EXP-MLBENGINE-SPLIT-2027, T4M-PROJ. No install, no order, Kelly 0. No outcome on or after 2026-11-01.
