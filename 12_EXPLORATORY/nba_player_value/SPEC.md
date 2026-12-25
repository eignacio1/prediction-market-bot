# W178.3: what an absent player is worth (SPEC, written before any pull or score)

2026-12-24. GG-2180, GG-2181. Measure: DEPTH D4. Offline and OFF: no order, no switch, Kelly 0.

## Expert sheet
- Discipline: player impact ratings (RAPM, box plus-minus, prior-informed hybrids) and injury adjustment of an NBA line.
- Terms: value = points per 100 possessions above average, offence O and defence D; replacement = what fills the minutes.
- Chosen: ridge RAPM on stints, shrunk toward a box-score value (not toward zero). Rejected: raw on/off plus-minus (teammates confound it; W92.3 found an on/off lineup rating added nothing).
- Evidence: each value uses only games before the date; weights leave the judged season out; date-clustered 95% interval.
- Reference class: EPM and LEBRON (box prior plus RAPM). Sources below; none gave a head-to-head accuracy table, so none is claimed.
- Likely failures here: (1) double counting the minutes `eng_margin` already removes; (2) a value that leaks the judged game or season; (3) thin samples making a role player look like a star.
- Have: stints and box scores from 2020-21, injury reports 2022-23 on. Lack: tracking data, rest-or-injury intent. Proxy: the report 60 minutes before tip.

Sources (searched 2026-12-24): https://kevindewandeler.substack.com/p/introducing-rapm-eu (box prior versus zero prior),
https://www.espn.com/nba/story/_/id/44093220/introducing-best-nba-metric-yet-net-points-amazing-early-findings,
https://www.aol.com/news/best-advanced-statistic-basketball-nba-120938416.html (EPM, DARKO as executives rank them).

## Value (declared)
- Data: stints (`nba_lineups.build_stints`, clean games), two rows per stint (each side on offence), points per 100, weighted by possessions.
- Model: O and D per player; margin value v = O + D (D positive = prevents points); scoring value s = O - D.
- Box value: per-100 box rates regressed (minutes-weighted) on zero-prior RAPM, fitted on 2020-21 and 2021-22 only. No plus-minus among the inputs.
- Shrinkage, two places: the box value is pulled to replacement by minutes, m/(m+500); RAPM is ridge-pulled to that box value.
  The ridge strength is picked on 2021-22 stints fitted from 2020-21 (grid 500, 1000, 2000, 4000, 8000 possessions). No judged season is used.
- Time: earlier seasons weighted 0.5 per season back, plus this season up to the day before the game.
- Replacement r: minutes-weighted mean value of players outside their team's top 9 in minutes, 2020-21 and 2021-22. An unknown player is worth r.

## Shift (declared, the one version judged)
- Out tonight: probability of playing below 0.5 on the last report 60 minutes before tip (Out, Doubtful), names matched with 177.1's matcher.
- Per team, over its players out, with their last-10 minutes m: V = sum (m/48)(v - r), M = sum m/48. A player absent ten straight games is in neither.
- x = pace/100 * (V_away - V_home), z = M_away - M_home. Target: margin - eng_margin. Least squares on [x, z], no intercept.
  The z term lets the fit give back what the engine takes for minutes alone, so a role player and a star can price apart.
- Weights leave one season out among 2022-23, 2023-24, 2024-25; 2025-26 is fitted on those three and labelled seen before.
- Totals: same on total - eng_total with scoring value s and both teams added. Reported, not required.
- Judged by the wave's pass rule on all 3,642 games (bootstrap 4,000 draws, seed 20261224). Also: games with a top-40 value player out
  (top 40 as of the date among players with 1,000 weighted minutes), squared error with and without.
- Other versions are listed in the result with their numbers and are not judged.
