# W179.4 SPEC - football: Week 18, the playoffs, and the shape around the line (written 2026-12-24, before any score)

## Expert sheet
Role: an NFL originator who also prices derivatives. I reject a playoff price that fails on the first Saturday, and one bell curve for a 3-point game and a 14-point game.
- Terms: **dispersion ratio** D = mean over games of (outcome - board mean)^2 / board variance. D = 1 means the board's spread of outcomes is right; above 1 the board is too narrow. **Key number** = an exact winning margin of 3, 6, 7, 10 or 14.
- Method (M1, M6): the closing spread and total are the centre; the board's joint score distribution is scored against the final score. Proper score for any fix: ranked probability score (RPS) on margin and total. Rejected: testing our line against the close (W77.2, W85); a normal curve as the board (nfelo, https://www.nfeloapp.com/analysis/margin-probabilities-from-nfl-spreads/, shows it misses the key numbers).
- Toolbox: `quant/multiplicity.py` holm; one row per game, so no within-game clustering.
- Search 12-24: key numbers have weakened since the extra-point move (https://www.covers.com/nfl/key-numbers); nothing published on variance by favourite size or low total. Overtime: playoffs cannot tie; since 2025 both teams get the ball in both seasons (https://operations.nfl.com/the-rules/nfl-overtime-rules).
- Reference class: the board as it is. A second board (`board_v2`, empirical kernel, earlier seasons only) is reported beside it, not judged.
- Failure modes here: choosing a situation after looking; game-time wind read as a forecast; a backup-quarterback flag that uses later games; fitting a playoff effect from 13 games a year.
- Data: nflverse games file (closing spread and total, final score, starting QB, roof, wind). Lack: forecast wind, opening lines.

## Step 4 - the shape test
- **Judged board (one):** `board_v3` neutral draws (200,000, seed 20261201), tilted per game so the median margin and total are the closing spread and total, as `draws_adapter` does. Weather and matchup shifts are not scored (no point-in-time forecasts back to 2016). Its play-level parameters were fitted on 2013-2025, so those seasons are in-sample for the simulator; 2026 is reported separately.
- **Games:** 2016 to 2026-10-31, regular season and playoffs, both lines and a final score present.
- **Five primary tests, Holm together at 5%:**

| Test | Games | Primary score |
|---|---|---|
| overall | all | D of margin |
| S1 big favourite | abs(spread) >= 10 | D of margin |
| S2 low total | total < 40 | D of total |
| S3 backup quarterback | either starter is not that team's most frequent starter in its earlier games that season (3+ earlier games) | D of margin |
| S4 wind | outdoor or open roof, wind >= 15 mph | D of total |

- A test **fails** only if Holm p < 0.05 **and** the standard deviation is off by 5% or more (abs(sqrt(D) - 1) >= 0.05).
- p from the game-level standard error of the squared standardised residual.
- **Secondary (reported; own Holm family of five):** exact margins 3, 6, 7, 10, 14, expected against seen. Described only: team totals, blowout rate (margin 17+), favourite-underdog points correlation, D for the measure each situation is not judged on.
- **Fix (step 5)** goes to the failing test with the largest abs(ln sqrt(D)). The multiplier is fitted leaving one season out, and is kept only if held-out RPS improves overall in that group AND in at least 6 of the 11 seasons. A key number fixes only if no dispersion test fails. Nothing fails = no `shape_v4.py`.

## Week 18
Both W178.6 hooks, behind `PM_NFL_SEASON_STAKES` (OFF). Off must give identical draws.

## Playoffs
- Schedule rows are added as the league sets them, by the same build script that writes the regular season, from the nflverse games file.
- **Price:** the centre is the market's, so home field and rest are already in the line. One structural change: a playoff game cannot tie. Long history (playoffs 1999 to January 2026) is checked for margin D only; it changes nothing unless it clears abs(sqrt(D) - 1) >= 0.10 at p < 0.01.
