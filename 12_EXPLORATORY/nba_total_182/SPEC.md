# W182.7: the NBA total as possessions x points per possession

Written before any new code or score (the pilot re-run the block asks for came first: 18.403 and 18.479 came back).

## Expert sheet
- Discipline: head of NBA totals. Terms: possessions; pace (per 48); offensive / defensive rating; rim / mid / three / free-throw rate; second chance; turnover rate; league environment; overtime tail.
- The model the specialist starts from, and the one built: total = possessions x (home points per possession + away points per possession). Possessions = league level + each team's pace effect + tonight's players. Points per possession = assembled from parts (turnovers, offensive rebounds, shot mix at rim / mid / three, make rate, free throws) for this offence against that defence, make rates shrunk toward league because they are mostly luck.
- Method: M2 (availability and minutes into both pace and efficiency), M1 (shrinkage; a spread that varies by game), M10 (walk forward; choices on 2021-22 and fitting seasons), M12 (replay equals offline). Rejected: a line fitted to the leftover of the old total (182.2, made it worse); it stays only as the shipped comparator.
- Layer rule: a layer is kept only if it lowers 2021-22 error AND the pooled leave-one-season-out error. A failed layer gets one change, then stops.
- Evidence: change in squared total error, resampled by date, 95%. Smallest gain 3,642 games can show is about 2.1.
- Spread: width per game from expected possessions and three-point share if that helps log score, else one width; over-chance checked at every half point 200-250.
- Reference class: the pilot (-2.80 against shipped), who-plays (40% of the margin gap), referees on props (nothing).
- Likely failures: scoring level lags a rule or emphasis change (autumn, mid-season); absence counted twice (ratings already hold a long absence); box-score minutes of tonight leaking into "expected minutes"; a pace effect from players too small to see and fitted as noise.
- Have: possessions with five-man lineups and shot detail 2016-2026, player box, official injury reports 2022-23 on, Kalshi totals 863 games. Lack: tracking data, reliable injury reports before 2022-23, a dated transaction log.

Web search 12-25 (two queries): nothing better than the above. Public descriptions multiply efficiency by pace ([SBR](https://www.sportsbookreview.com/forum/handicapper-think-tank/494054-nba-possession-formula-nba-totals), [FiveThirtyEight](https://fivethirtyeight.com/methodology/how-our-nba-predictions-work/)); one study sums free throws, twos and threes separately with a negative binomial ([Attard et al. 2023](https://www.scitepress.org/Papers/2023/121591/121591.pdf)). Nothing found on absences and pace or on the variance of totals.

## Judging
Judged seasons 2022-23 to 2024-25 (3,642 games), opened once at the end: full model (blend with shipped, share fitted on the other judged seasons, the pilot's way) against the pilot blend and the shipped total. 2025-26 and from 1 February beside. They have been opened twice before; they are not fresh.

## Fixed before the judged seasons were opened
- Development seasons 2017-18 to 2021-22 (never judged); 2021-22 is the named check. No injury report exists there, so "who plays" is fitted on who actually played (an upper bound). Judged seasons use the report four hours before the tip.
- Model judged: team pace and points per possession (ridge), league level over 30 days, overtime allowance, who plays (five-man player effects), the model's own recent miss on the level. Dropped by the layer rule: building from parts (4 versions and a half-and-half blend), rest (both, then pace only).
- Spread: a normal plus an overtime component; width varies with expected possessions.

## After the judge (12-25)
The plan said the judged seasons are opened once. They were opened twice: a name-matching bug in the research minutes (numeric ids stripped to nothing, so no "Out" mark matched in the fitting seasons) was found by the offline-against-live check after the first opening. Both runs are in `JUDGE_FIRST_RUN.json` and `JUDGE.json`; the second is the result. Model and diagnosis table: `RESULT_W182_7.md`.
