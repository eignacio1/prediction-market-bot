# W185.5: each night's results move the worth the trees read (S-22, S-24)

Written 2026-12-28, before any code or replay of this block. Changes after a look are dated amendments at the bottom.

## Expert sheet

- **Discipline:** head of model risk at a market maker (online updating under a safety floor). Rejects: a number that chases last week; an update nobody can trace to its nights.
- **Terms:** night = one US-Eastern game date on which an arm has a settled game; net = $ a contract after fee, held to settlement; CUSUM = running sum of evidence against an arm, never below zero.
- **Method:** capped-prior discounted mean for the worth, Page CUSUM for off and on (M4, M11). Rejected: a bandit that picks arms by sampling (it explores with orders and cannot be traced to a written rule).
- **Evidence:** the replay is a paired comparison (M5), frozen against moving, same opportunities; planted arms over 100 seeded runs.
- **Reference class:** W183.4 (results back), W183.6 (costs), W184.3 (resting).
- **Likely failures here:** (1) many rungs of one game counted as independent; (2) a looked-at-every-night test with a fixed-sample threshold; (3) a sealed row or a demo fill moving a worth.
- **Have:** settled shadow rows with each arm's price, a season of NBA prop one-minute quotes. **Lack:** fills of real orders. **Proxy:** strictly-through fill (184.3).
- **Web check (one search):** change detection restarts ([CUSUM-UCB](https://arxiv.org/pdf/1711.03539)) and discounting are the two standard answers to drift; nothing found on "off easy, on hard" for trading arms. Adopted: CUSUM for the switch, discount for the number.

## What this is not

Not retraining (Hard Rule 4). No model, price, tree split, frozen test or test book changes. It moves one thing: the worth of an arm read from a choices file, from that arm's own results, inside the bounds below. 185.1's judged rule is frozen: its worth is display only.

## Evidence

- Settled shadow rows of the board ledger, the player and NHL team-total rows only (the rows `cell_choice` serves). Sealed rows out (`board_ledger_settle.is_sealed`); `dual` never read; combos out.
- Per ticker and band, the FIRST pre-start row. Each arm at the price it logged, taker fee. POT_OF_GOLD is derived as the choices builder does (YES under 15.5c, NO from 84.5c).
- 185.1's scored resting orders when they exist (arm REST, net per order SENT). None exist.
- Demo fill rates are reported and never move a worth.
- One night of one arm in one price range: the mean over games of each game's mean net; `games` = games; the row lists its tickers. Name `night:<ARM>:<range>`.

## The rule (one page, fixed before the replay)

Per cell, price range and arm. Prior = the file's `net`, `se`, `games`. Unit noise `u = se * sqrt(games)` per game (0.45 when the file has no own games).

1. **Prior weight:** `G0 = min(file games, 180)` games (about 30 nights of 6 games). A season of 900 games weighs as 180.
2. **Night weight:** its games, halved every 60 nights of that arm.
3. **Worth:** `(G0*prior + sum w*x) / (G0 + sum w)`; error `u / sqrt(G0 + sum w)`.
4. **Speed limit:** the worth differs from its value 7 calendar days earlier by at most 1c, up or down.
5. **Neighbours:** the surprise (worth minus prior) of the same arm and range across stats is pooled with `quant.variance.partial_pool`; only the worth moves, never a switch. Cut if time runs short.
6. **Off (easy):** nights with `s = u / sqrt(games)`; `W = max(0, W - 0.04*x/s^2)` (evidence for -2c against +2c). Off when `W >= H`. Off means the arm cannot be picked; no other arm takes its place in the same step: NO_BET.
7. **On again (hard):** at least 30 nights off and the same sum the other way reaches `2H`.
8. **Never picked before (NO_BET in the file):** needs 30 own nights, worth minus 1.645 errors above 0, and the arm not off.

**H** is set on pure Gaussian noise, not on the replay data: the smallest H (step 0.1) at which an arm truly worth +2c, 7.4c noise a night, stays on for 170 nights in at least 90 of 100 runs (10,000 runs, seed 185). The nights to switch off a dead arm follow from it and are reported as they fall.

## Replay (judged once)

- NBA props 2025-26, resting orders of 184.3's passing setting (1c inside, 240 min before tip, cancel 30 min before), one arm per stat and side, strictly-through fills, unfilled = 0.
- Prior = tips before 2026-01-01. Replay every night after, in order; a night's decision uses only earlier nights.
- Frozen: send when prior > 0. Moving: send when today's worth > 0 and the arm is on (rule 8 for arms the prior does not pick).
- Judged: mean net per order sent, paired by night, game-clustered; total and orders beside it. "No worse" = moving minus frozen per order >= 0.
- Planted (synthetic, 100 runs, 7.4c a night): +2c until 1 February then -2c; then 0c; and +2c all season (unlucky = switched off at any time).

## Bars

-2c off within 30 nights (nights reported, with the share of runs inside 30); 0c reported; unlucky stays on in at least 90 of 100; moving no worse per order; every answer lists its nights and each night its tickers.

## Amendments

- **A1 (2026-12-28, before the first replay).** Only nights AFTER the date a choices file was written count; earlier nights are in its prior. Switches are tested on H = 4.8 (`calibrate.py`).
