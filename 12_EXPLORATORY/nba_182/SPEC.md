# W182.2 — NBA game price, February to April: sides and totals (SPEC, written before any code)

Challenger. Every term ships behind one new switch, OFF. BET TEST: none.

## Lead numbers (re-measured first, all reproduce)
From `nba_180/team_games.csv.gz`: shipped price RMSE 13.506 on 3,642 games (2022-23 to 2024-25). 2025-26, 896 games with a Kalshi
margin: shipped 14.624, with player worth 14.560, Kalshi 14.224.

## Expert sheet
- **Discipline:** NBA sides and totals pricing as a professional group does it: a power rating, an availability adjustment, then a total
  built from pace times efficiency with its own terms. Terms: shrinkage (how far a team's record is pulled to average), prior (last
  season), late scratch (a player who sits without being listed), pace (possessions a game), level shift (the same points added to
  every game), ruler (the market's number, used only to measure distance).
- **Method:** M2 (rating shrinkage that eases with games played; chance to play), M3 (distance to Kalshi, beside), M10 (one season
  out; the fit never sees the judged season; a plain level shift runs beside every fitted term). Rejected: a new team rating from
  scratch (the engine's rating stays; we correct its leftover), per-team home court or coaching dummies (30 settings, no hold), Kalshi
  as an input (never).
- **Evidence:** change in squared error against the shipped price, resampled by date, 95%, smallest visible gain printed; margin and
  total reported separately, Holm over the two.
- **Reference class:** this repo: the season-shift pieces took the margin from 13.57 to about 13.51; player worth -0.54 squared and did
  not clear; a "bottom eight" flag did not hold; on NFL, extra totals terms rarely beat a level shift.
- **Likely failures:** tonight's minutes leaking into the scratch or pace features; the strength term only repeating the form filter
  that already follows each team's misses (double count); late-season totals terms that are only the month's level.
- **Have:** our margin and total for 4 seasons, player box minutes, official reports 2023-26, schedule and scores, Kalshi margins (896)
  and total ladders (about 920 games). **Lack:** rest announcements not on the report, a dated transaction log, any published late
  scratch model.
- **Web search 12-25 (three queries):** nothing published gives a late-scratch formula or a late-season totals adjustment. Rest
  absences cluster on back-to-backs and late in the season (ESPN count of 2018-19, as summarised by CBS / ABC7). Forecasters regress
  the rating toward the mean and carry two ratings (Neil Paine's notes).

## Step 2 — good and bad teams
Describe first: our error (result minus price, from the favourite-rated side) by rating bucket and by record bucket.
**Declared term (one):** for each team, before the date, `p = (sum of this season's team-side misses of the shipped price + 10 x last
season's mean miss) / (games + 10 + 20)`; the term is `p_home - p_away`, one fitted weight. The weight on this season grows as games
are played; last season counts as 10 games and fades. 2022-23 has no prior season (prior 0).
Also listed, not judged: the 20 replaced by 10 and 40; win-share difference (the record); a stretch of our own margin that grows with
games played.

## Step 3 — who sits without being listed
Only players with rotation minutes (15+ a game over their last ten) who are NOT on the report with any status.
**Declared model (one):** logistic chance to sit, lightly penalised, on: back-to-back, age if the data carries it, minutes played in
the last 7 days, team eliminated or locked (standings before the date), returned from an absence within 14 days, month February-April.
Fit on other seasons. Term: `sum(p x rotation share) home minus away`, one fitted weight. It is an average over who plays: nobody is
named as out. **Cut, if time runs short:** the measured average share lost by month.

## Step 4 — the totals ruler
For each game take the last time step with three rungs, mid = (bid + ask) / 2, z = inverse normal of the chance of going over. One
spread of the total for all games (the median slope across games), then Kalshi's total = mean over rungs of (strike + spread x z).
Reported: our miss and Kalshi's by month, and the games where we are furthest apart. Never an input or a fit target.

## Step 5 — totals terms
Base = our shipped total (engine total plus the shipped form piece). Fit on the leftover, one season out over 2022-23 to 2024-25.
**Declared terms (one set, fitted together with an intercept):** the two teams' season-to-date possessions against the league, summed;
rotation share missing, both teams summed; number of teams on a back-to-back; February-April flag; size of our expected margin
(blowout minutes).
**Comparator:** the intercept alone (level shift). The terms count only if they beat it.

## Step 6 — judge once each
Margin: shipped + declared strength term + declared scratch term, fitted together, one season out, against `shipped_179_1`
(`new_players` beside). Total: declared set against the shipped total. All 3,642 games; February 1 on beside; 2025-26 beside, not
judged (read many times before). Pass: the upper end of the 95% interval below zero after Holm over margin and total.

## Step 7 — wire
One switch `PM_NBA_GOOD_TEAMS_TOTALS`, OFF, weights in a new file under `data/reference/`, OFF byte-identical test, ten games live
against offline. A term that did not pass is wired with its weight reported but the recommendation is to leave the switch off.
