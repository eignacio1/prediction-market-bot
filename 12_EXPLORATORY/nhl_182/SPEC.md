# W182.4 SPEC: NHL totals, periods and star assists (challenger, everything OFF)

Written 2026-12-25, before any code, pull or score of this block. BET TEST: none. Moves DEPTH D4 (NHL).

## Expert sheet

1. Discipline: hockey score modelling (joint team goals, late-game states) and player point allocation.
2. Terms: regulation joint table, marginal tail (P over a line), empty-net state, marginal-preserving re-weight, on-ice goal share, assist share while on ice (assist IPP).
3. Chosen: one spread correction on the regulation (home, away) table with each game's mean total and its home / tie / away probabilities held. Rejected: a new bivariate count law or a minute-by-minute simulator, which moves the winner and needs refitting every price.
4. Evidence: log loss against results on 2025-26, pooled over lines, 90% by game, corrected together; Kalshi beside, never an input or the verdict.
5. Reference class: NHL goals-per-game tallies are near negative binomial (UBC 1990 thesis); score-state effects are driven by the leader sitting back (hockeyviz.com/txt/scoreSeq); individual point percentage is the on-ice definition of player involvement. No published total-tail correction or star assist allocation method found (one search each, 2026-12-25); nothing better than METHODS M2 / M6.
6. Failure modes: (a) right mean, wrong tails; (b) assists allocated by ice time alone, or a star gain paid for by the middle of the lineup; (c) a goalie worth read off games where he was not yet known to start.
7. Data: have event store 2021-2026 (box, shifts, events); lack assisters by event and tonight's lines; proxy: box assists and shift overlap with goal times.

## Fit and judge
Fit and every choice: 2022-23..2024-25. Judge once: 2025-26 regular season (read several times before; said in the result). No game after 2026-11-06.

## Totals and spread
- Table first: P(over 3.5..8.5) and team totals (over 1.5..4.5), real against shipped against 181.3's shape, by season.
- Arms: S0 shipped; S1 181.3 shape; S2 = S1 + weights exp(d * (total - game mean)^2) on the joint table, one d for all games; S3 = S1 + end-game goals (leader by 1 or 2 adds an empty-net goal with a measured rate, taken back out of the base rate).
- Declared version: lowest fit-season log loss pooled over total lines. Constraints for any arm: each game's mean total held, winner price held (within simulation error).
- Periods: the three period links of the declared version against the realised 90% range, 2025-26.

## Goalie and rest (rest is cut first if short)
On top of the declared price, by offset Poisson regression on goals allowed: the actual starter's shrunk saves above expected, starter also started the day before, backup start (under half of the last 20). Separate: 3+ days of rest. Kept only if the fit seasons improve; judged with the rest. Winner moving: then it goes to totals only.

## Assists
Baseline: the player layer under PM_NHL_PLAYER_USAGE as shipped (W181.3 young priors included).
- Arm C: concentration exponent on the assist multiplier only, in {1.15, 1.3, 1.5, 1.7}.
- Arm L: assist weight = share of team goals the skater is on the ice for x his assists per such goal not his own, even strength and power play apart, each shrunk to position.
- Comparator: one flat multiplier on the assist probability (a plain level shift).
- Declared: lowest fit-season assist + point log loss. Reported for top 30, middle and bottom separately; a gain for stars bought by a loss for the rest is said.

## Pass rule
Totals clearly better (90% upper bound below zero after correction) with the winner unchanged; or assists and points clearly better. Reported separately. Wired OFF either way only for what passes.
