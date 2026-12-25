# DRAFT — H-NBA-SHIFTS-1: do the season pieces bring our margin closer to the result?

**Status: DRAFT. Not frozen, no test row, nothing reads it.** The window freezes it (or not) once it has fitted the weights. W178.4, 2026-12-24.

## Question
February to April 2027: is the engine with who-plays and the season shifts closer to the final margin than the same engine without them?

## Arms (same game, same inputs, paired)
- **without:** `means["plain"]` in the nightly score's `games.jsonl`.
- **with:** `means["ours"]` (who plays plus the weighted sum of form, stakes, value), priced from the board built before the last hour.
- Reported beside it, never the verdict: `who`, each `+piece`, Kalshi's mid, spread / winner / total Brier.

## Endpoint
Per game `d = |margin − with| − |margin − without|`, in points of home margin. Below zero favours the pieces. One game, one row.

## Test
Mean `d` < 0, one-sided, alpha 0.05, one look. A game is one unit (one row per game, so no further clustering); a night-clustered interval is
printed beside it as a check.

## Frozen before the first row (to be filled by the window)
- the three weights in `data/reference/season_shift_weights.json`, its commit hash, and the hashes of the three `shift.csv.gz` builds;
- `PM_NBA_WHO_PLAYS` and `PM_NBA_SEASON_SHIFTS` on, both installs green, from games of 2027-02-01. No refit inside the window.

## Size
2025-26, engine with coefficients fitted before the season, who-plays as of an hour before tip, pilot `l25` standing in for the season pieces
(none of the three real ones existed when this was written). February to April, 476 games:

| difference measured | mean, points | sd of `d` | games for 80% power |
|---|---|---|---|
| who plays + l25 against plain | −0.74 | 3.40 | 130 |
| the same, if only half the gain repeats | −0.37 | 3.40 | 521 |
| the size of who plays alone | −0.48 | 3.40 | 309 |
| l25 on top of who plays (one season piece) | −0.26 | 1.78 | 294 |

With 450 scored games the smallest gap seen 80% of the time is **0.40 points** for the whole stack and 0.21 for one piece on top of who plays.
The primary is the whole stack. It does not say which piece did the work.

The 2025-26 figures are not a clean holdout for who plays (its form was chosen on that season) and are used for size only.

## Read date
**2027-04-19**, after the regular season's last day. Play-in and playoff games are excluded.

## Missing games
A game is in if both means were written before tip and it has a final score. Games missing, with the reason, are counted in the result. More than
10% of scheduled games missing: the look is reported as not readable, not as a pass or a fail.

## What each result does
- Pass: the window may keep the switches on and pre-register the price question (spread Brier against Kalshi). No sizing changes; Kelly stays 0.
- Not passed: that hypothesis closes, parked for R&D. The pieces and the nightly score keep running or not as the window decides.
