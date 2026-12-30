# W186.2 SPEC: hockey knows who is out from the league's own games, and prices pairs under the new last five minutes

**Last reviewed:** 2026-12-29. Written before any code, pull or score in this folder. Measure: DEPTH D4 (NHL). Challenger only, default OFF.

## Expert sheet
1. Discipline: hockey availability and value pricing. Terms: state (played last / missed one / missed two or more / not yet dressed), chance of dressing p, missing value v, base (what the team's ratings already hold).
2. Method: empirical chance of dressing by state, carried into the price as expected missing value. Rejected: calling every man who missed the last game out (the pilot has him back 27% of the time).
3. Evidence: fitted on three seasons, judged on the fourth, all four in turn; log loss by family, 95% interval by date; calibration of p in groups of 200+.
4. Reference class: W179.3 (who did not play, winner gain small: margin sq err -0.0146 [-0.0324,+0.0032]). The honest number here is smaller still.
5. Failure modes: (a) "who played tonight" leaking into the state or the value; (b) a base defined on a different set from today's expectation, so a healthy team looks short or the reverse; (c) a traded or sent-down man counted out for his old team.
6. Have: box scores 2021-22 to 2025-26 and 2026-27 to 11-01. Lack: past injury reports (four days of the old page's files, 12-26 to 12-29), reasons for absence. Search 12-29: no published next-game return rate found
   (https://mghnasiri.github.io/projects/nhl-hockey/faq.html scales by recent ice time; https://thescore.com/nhl/news/2841484 prices an absence by win probability moved).

## The chance
- Known skater of a team at game g: dressed for it in its previous 40 games and not for another team since; or, before his first game this season, dressed for it in the last 40 of last season (and for no team since).
- State at g, from games before g only: played the team's last game; missed exactly the last one; missed two or more; not yet dressed this season. Traded: not the old team's man; the new team's once he dresses for it; before that he is nobody's (declared gap).
- p = share of that state who dressed, over skaters with positive value in the vintage, on the three fit seasons. 2026-27 (to 11-01) is shown only. Goalies are tabled apart and not used by the skater shift.
- Calibration groups, fixed: state; state x F/D; state x upper or lower half of positive value. Within 3 points or 2 standard errors, whichever is wider, every group of 200+.

## What the price does with it
- Expected missing E = sum (1 - p_i) * min(v_i, skater cap). x = E - base. base = decayed mean (half-life 40 games) of the value that was actually absent among known skaters in the team's earlier games.
- Same margin and total weights form as W179.3, refitted per arm on the fit seasons together with the form weight. Never the shipped `LIVE` weights (fitted on all four).

## Arms (goals, spreads, winners; 2022-23 to 2025-26, regular season)
1. unknown: no absences (today, with no file). 2. **last-game chance (the one judged version)**. 3. who really played (ceiling: actual absent value - base). 4. old injury file: its four days have no game in the store, so it is reported n/a.
- Listed, not judged: finer miss buckets (2-4, 5-9, 10+); W179.3's clean set.
- Families: winner; goal spreads; game totals; team totals. Log loss, bootstrap by date, 4,000 draws, seed 20261224.
- **Bar:** arm 2's point change against arm 1 is at or below zero in every family, AND it keeps at least half of arm 3's gain (all families summed), intervals shown, AND the calibration above. If arm 3 gains nothing there is nothing to keep.
  Fail: every row says absences unknown. Either way the switch ships OFF.
- NBA, one reported line from its box files (dropped first if time is short).

## Goalie
The board reads the day's goalie file, under either source name; the row says which goalie, from which file, how old. A game with none says so.

## Pairs on the end-game draws
The 184.2 refused kinds, measured as 181.3 did: the link in the draws against history on 2025-26, in cents. A kind inside the realised 90% range is allowed on the end-game model id with the usage layer; the rest stay refused with the reason on the row.

## One slate
A real December slate through the server's runner, dry, low-memory switch on: every line, player and pair before and after, peak memory under 300 MB.
