# W178.4 RESULT: one join for the season pieces, a lighter late pass, a nightly score

2026-12-24. SPEC in this folder. Everything ships OFF. No order, size or frozen ledger row. All season weights are 0.

## So what
With the stand-in form piece (`l25`) plus who-plays on the ten replayed nights (72 games), **219 of 471** winner / spread / total / team-total
lines move 2c or more and **10 change arm** (`l25` on top of who-plays alone: 154 lines move, 1 arm changes).

| Lines | n | Move 2c+ (who+l25 vs plain) | Move 2c+ (l25 on top of who) | Arm changes (who+l25) |
|---|---|---|---|---|
| Winner | 69 | 58 | 46 | 0 |
| Spread | 188 | 147 | 101 | 9 |
| Total | 188 | 0 | 0 | 1 |
| Team total | 26 | 14 | 7 | 0 |

- `l25` (coefficient 0.618, fit on 1380 late games of earlier seasons) is a margin shift: mean size 1.16 points, p90 2.27, max 3.84. It is a
  stand-in, not the `team_form` provider of 178.1. Who-plays moves the margin 1.90 points on average, the total 0.14.
- **Player props were not replayed.** With a made-up roster, the largest `l25` shift moved a player-points price 1.90c (under 2c). What
  who-plays does to player props was not measured here.

## Against the bar
| Bar | Result |
|---|---|
| Off is byte-identical | Yes, by test (`tests/test_w178_4_season_shifts.py`). On with weights 0: identical prices, `why` written |
| Both jobs under 90 MB on Linux | **Not verified.** No Linux container on this Mac |
| Ten nights match to 0.001 | Yes: 197 contracts, price difference 0.000000, settlement mismatches 0, worst night Brier difference 0.000005; 445 lines 0.000000 |
| One readable nightly line | Yes, below |

> NBA 2025-12-02: 6 of 6 games scored. Winner/spread/total Brier x100, us 9.6/22.2/23.7 vs Kalshi 9.4/19.0/28.2 (plain engine
> 7.2/21.3/23.8, +who plays 9.6/22.2/23.7). Margin error 5.3 pts (plain 4.2), total error 17.7 (plain 17.8). No two-sided quote: MEM@SAS
> spread, MEM@SAS total, NYK@BOS spread, NYK@BOS total. Missing: none.

One night of six games is a format sample, not evidence either way.

## Memory (Mac only)
- Late pass: about 99 MB before, about 83 MB expected after. Imports measured 60.6 to 44.8 MB (`scipy.stats` replaced by `scipy.special` in
  `board_draws/prop_shapes.py`, a file outside this block's ownership list). The whole run was not measured after the change.
- Nightly score: imports 29.2 MB, pandas not loaded. Peak on a real night not measured.
- Both jobs print `peak_mb`. The window reads it on the box before any install. If either is over 90 MB, the pieces run at 07:05Z / 14:30Z
  only and the late pass waits.

## Server engine against the table's engine (100 games of 2025-26, `parity.py`)
| | Mean difference (server minus table) | Mean size | p90 | Max |
|---|---|---|---|---|
| Margin, with who-plays | -0.248 | 0.766 | 1.451 | 7.170 |
| Total | -1.920 | 1.946 | 3.436 | 5.265 |

The margin passes the block's 1-point bar (without who-plays it would not: 2.364). **The server's total runs 1.9 points below the table's.**

## Residuals (`data/reference/nba_residuals_2026_27.csv`)
453 games, 10-20 to 12-23. Two prices per game, because the official injury report does not exist at the morning build: who-plays built 0
games in the morning column and 386 an hour before tip (62 had no roster: plain engine). The margins differ by 1.88 points on average (273
games over 1 point, 107 over 3). The reader uses the morning column. **The window picks the column the weights are fitted on**: a form shift
fitted on the morning column counts absences that who-plays also prices.

One print during the build showed the mean size of this season's margin error (11.20 morning, 11.29 news) and its mean sign. It was seen once,
nothing was chosen from it, and the print was removed.

## Two ticker numberings
2025-26 ticker suffix N paid at N+1 or more; 2026-27 suffix N pays at N or more (GG-2084; 38 settled equality rows on `KXNBASPREAD`). The
nightly score reads the 2026-27 form. The replay rewrites old tickers. **Do not point the nightly job at 2025-26 tickers directly.**

## Switch order for the window
1. Merge. Nothing changes.
2. `board_nba_late_reprice_run` once (after merge): read `peak_mb`.
3. Box file under 14 days old and today's injury reports cached; then `PM_NBA_WHO_PLAYS=on` in the box `.env`; read one row for `who_out`.
4. `engine_vs_kalshi_nightly_run` (new key, TO RUN): read `peak_mb` and the line.
5. With approval by name, and only under 90 MB: `nba_late_reprice_install`, `engine_vs_kalshi_nightly_install` (then each `_install_readback`).
6. Land 178.1 / .2 / .3, fit the weights into `season_shift_weights.json`, then `PM_NBA_SEASON_SHIFTS=on`.

Three paused cron lines: two late pass (`deploy/cron.nba_late_reprice`), one nightly (`deploy/cron.engine_vs_kalshi_nightly`).

## Not verified
- Anything on the box; Linux memory; the installers against a real crontab.
- The three providers (they are not in this branch; a missing one adds 0 and says so) and the sum with real weights.
- The nightly score on 2026-27 data (sealed: its first live read is the window's). Its replay used saved quotes rewritten into archive form.
- The nightly score prices with closed forms, not board draws. The replay matched the offline closed form, not `board_draws_produce`.
- The late pass against a real changing report. It reads cached injury reports only, and prunes its inputs files 3 days after tip.
- Games between 12-23 and the day the box runs this code have no residual line until `build_residuals.py` is run again. A morning line is
  written only with who-plays on.

## Forward test
`PREREG_DRAFT_SEASON_SHIFTS_1.md` (DRAFT, H-NBA-SHIFTS-1): February to April 2027, paired by game on margin error; who+`l25` against plain
needs 130 games (521 at half the gain), `l25` on who-plays needs 294; 450 games can see 0.40 points. Read date 2027-04-19, one-sided 0.05.
