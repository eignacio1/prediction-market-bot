# W181.2 — the NFL quarterback: who starts, what he is worth, what he throws

2026-12-25. Code and numbers in this folder. Fit to 2021, chosen on 2022-23, judged 2024 to October 2026.
**2024 to October 2026 was already judged once in 180.2**, so it is not a fresh test.

**The bar:** the rating half passes (starter wrong 6.9% against 12.2%, margin no worse). The player half fails (passing yards not clearly better). All switches stay OFF. No orders, no centre moved.

## Who starts — clearly better

1356 team games. Starter named wrong **6.9%** against today's rule 12.2% (−5.3 points, 95% by week [−8.6, −2.4]); plain "last starter" 12.8%.
By season, ours / today: 2024 9.3 / 12.6, 2025 5.1 / 11.8, 2026 5.1 / 12.0.

| Team games | n | Ours wrong | Today wrong |
|---|---|---|---|
| Week 1 | 96 | 1.0% | 39.6% |
| Later weeks | 1260 | 7.3% | 10.1% |
| Starter changed | 173 | 37.0% | 93.1% |
| Starter unchanged | 1183 | 2.45% | 0.34% |

The cost: on unchanged games we are wrong more often (29 games against 4). Inputs: report status, practice days, last start, depth chart,
a starter coming back, nothing to play for. Table: `starter_table.csv`.

## What he is worth, and the margin — no clear gain

A new backup prior (draft round, experience, age) was the declared version. It did not improve the margin and made the total clearly worse
(squared error +3.63, 95% [0.53, 6.72]), so it is **not wired**. Wired: the start model with 180.2's own values. Dropping the prior was
chosen after seeing the results.

Margin miss, points (678 games):

| Games | n | 180.2 | Declared (start + prior) | Wired (start only) | Close |
|---|---|---|---|---|---|
| All | 678 | 12.726 | 12.709 | 12.679 | 12.407 |
| A passer changed | 147 | 14.84 | 14.84 | 14.72 | 13.90 |
| — known the day before | 108 | 15.20 | 15.16 | 15.02 | 14.17 |
| — surprise | 39 | 13.81 | 13.89 | 13.86 | 13.13 |
| No change | 531 | 12.07 | 12.06 | 12.05 | 11.96 |

None of the margin differences from 180.2 is outside its 95% range. Naming the starter far better moved the 147 by 0.12 points: **most of the
gap on change games is not the name.** The ten changes we got most wrong, with what the market saw: `worst_changes.md` (week-18 rest
decisions, announced benchings and returns). The missing piece is a dated feed of starter announcements.

## Backup without the starter

In the passing model a backup's flag adds 0.02 to the dropbacks term and −0.17 yards an attempt. Run rate and tempo effects were tiny.

## What he throws

**Passing yards: not clearly better, so the player piece is NOT wired.** 2025 and 2026 before November, 380 games, kappa 2.0 chosen on
2023 weeks 5, 9, 13 and 17. "Today" is the shipped simulation; "usage" has PM_NFL_PLAYER_USAGE on; "new" adds the passer on top of usage.
Passing rows are starters all three versions priced (604), so the gain from naming the right man is not in them.

| Miss (root mean square) | Rows | Today | Usage | New | New minus today, squared (95%) |
|---|---|---|---|---|---|
| Passing yards | 604 | 73.4 | 73.4 | 72.2 | −175 [−402, +59] |
| Passing yards, passer changed | 19 | 71.6 | 71.6 | 63.4 | −1102 [−2116, −282] |
| Attempts | 604 | 9.0 | 9.0 | 8.4 | −10.9 [−14.4, −7.4] |
| Receiving yards | 3790 | 29.2 | 27.6 | 27.6 | −91 [−117, −65] |
| Receiving yards against usage | 3790 | | | | −3.1 [−10.9, +4.4] |

- Passing yards lean high more than before (+6.7 against +5.2 yards).
- The change-game gain is 19 rows in 18 games: a pointer for the next test, not a result.
- Attempts are clearly better. The bar was yards, so attempts alone do not wire.
- Receiving yards are no worse with the passer on; their gain over today comes from the usage table, not from this block.
- Passer / top-receiver link: today .41, usage .50, new **.36** (life .36), held out of the weeks that chose it. Ready for whoever prices pairs.
- Starting passer priced on 760 team games: today 614, usage 701, start model 719.

## Our own game

`own_game.md`: 29 games of weeks 16-17, the shipped simulation (switches off) centred on the market and on our margin and total, chances
read at the market's own spread and total.

| Market | Average gap | Games 5+ points apart | Largest |
|---|---|---|---|
| Winner | 5.3 pts | 14 of 29 | 16 |
| Spread cover | 5.8 pts | 18 of 29 | 16 |
| Over | 5.3 pts | 13 of 29 | 20 |

Passing yards barely move with the centre (average 4 yards, largest 12). Widest: LA at SEA total (ours 44.2, market 37.5), CIN at IND
(ours -3.3, market -8.5), LAC at MIA (ours +0.5, market -4.5), NYG at DAL (ours -2.3, market +2.5). Where we differ this much the close has
been the better number (12.41 against 12.73), so this is a list to watch, not a list to bet.

## Built

`src/prediction_market_bot/nfl_engine/passer.py` (tests `tests/test_w181_2_passer.py`), `data/reference/nfl_game_ratings.json` rebuilt for
weeks 16 and 17 with start-model picks, `weekly.sh <data_dir>` (one command), `passer_sheet.md`, `slate.md`.

## Not verified

- Injury rows are not filtered by their change time against kickoff; a row edited late would flatter the start model.
- Week 16 report status was blank in the injuries file when built; week 17 reports are not out.
- `weekly.sh` downloads the current year only; it assumes the data directory already holds the history.
- Depth-chart timing was spot-checked for leakage, not proved for every row.
- The player test covers 2025-26, not 2024, and drew 2,000 games each.
- `passer.apply_passing` is tested but has no runtime caller.

LIBRARY: M2 — a sharper prior on a rare case (backups) can leave the margin flat and damage the total; judge both before wiring. A large gain
in naming who plays need not move the margin: measure the two separately.
