# W186.4: the resting bid on a season of baseball props and on football's September and October

2026-12-30. SHADOW research. No order of any kind, nothing installed, $0 spent. Rule, sample and tests: `SPEC.md`, committed before any price; power restated in its Amendment 1 before the score. Judged once.

## Verdict

**No kind passed.** Twelve tests (ten baseball, two football). Nothing joins the resting arm; no choice the bot makes changes.

The nearest is **total bases unders: +3.69c an order** on 384 games, lower 90% bound +1.72c, both halves above zero (+5.59, +1.17), corrected p 0.102 against 0.10. It is a miss.

Worth is per order sent (an unfilled order is 0), after the maker fee of the game day, at the worst place in line. `p` is corrected inside each sport. "Needs" is the number of games at which a 2c effect would show, given this kind's own error.

| Kind, side | Games | Orders | Filled (worst / best) | Worth, c | Error, c | p | At the ask, c | Verdict |
|---|---|---|---|---|---|---|---|---|
| Hits over | 367 | 522 | 23% / 40% | +1.38 | 0.94 | 0.57 | +0.68 | fail |
| Hits under | 367 | 522 | 63% / 75% | -1.85 | 1.63 | 1.0 | -6.75 | short: needs 1,101 (734 more) |
| Home runs over | 226 | 293 | 30% / 54% | -2.53 | 0.84 | 1.0 | -4.96 | fail |
| Home runs under | 226 | 293 | 89% / 94% | +2.71 | 1.69 | 0.49 | +0.50 | short: needs 730 (504 more) |
| Hits+runs+RBIs over | 397 | 553 | 16% / 31% | -0.33 | 0.85 | 1.0 | -3.94 | fail |
| Hits+runs+RBIs under | 397 | 553 | 60% / 70% | +1.05 | 1.64 | 1.0 | -3.83 | short: needs 1,208 (811 more) |
| Strikeouts over | 449 | 568 | 54% / 67% | -0.61 | 1.52 | 1.0 | -1.22 | short: needs 1,169 (720 more) |
| Strikeouts under | 449 | 568 | 68% / 78% | -1.61 | 1.64 | 1.0 | -5.46 | short: needs 1,361 (912 more) |
| Total bases over | 384 | 539 | 18% / 32% | +0.37 | 0.90 | 1.0 | -4.11 | fail |
| Total bases under | 384 | 539 | 60% / 71% | +3.69 | 1.59 | 0.102 | -2.85 | short: needs 1,100 (716 more) |
| Receptions under (NFL) | 93 | 264 | 59% / 75% | +1.50 | 2.30 | 0.51 | -1.11 | short: needs 554 (461 more) |
| Passing yards over (NFL) | 25 | 32 | 53% / 78% | -5.50 | 6.04 | 0.82 | -5.29 | short: needs 1,028 (1,003 more) |

**What this closes.** The four "fail" kinds (hits, home runs, hits+runs+RBIs and total bases overs): that hypothesis closed, parked for R&D. The six baseball "short" kinds are not closed. Waiting on baseball is therefore not closed as a whole.

**The rest of 2026 would not be enough.** We scored 1,043 of 2,447 matched games. Scaling the games with an order by the 1,404 never pulled gives about 900 for total bases unders in all, against 1,100 needed for a 2c effect (an estimate, not a count). If the true figure were near +3.69c, far fewer would show it, but that figure is the best of ten and is likely high.

**One open door.** Those 1,404 games have never been priced here. A one-sided test of total bases unders alone, written down first and judged on them alone, is a clean second look. It was not run: choosing it after seeing this table and running it in the same block would be tuning until baseball passes.

## Football: this season's games first

Receptions unders +1.50c [-1.32, +4.3] on 93 games. Passing yards overs -5.50c [-12.97, +2.57] on 25 games. Neither passes.

| | Weeks 1 to 3 (strike from 2025) | Weeks 4 on |
|---|---|---|
| Receptions under | +1.00c, 48 games | +2.62c, 45 games |
| Passing yards over | -10.30c, 16 games | +2.50c, 9 games |

Shown only, after the above, pooled with 2025-26 (the games that suggested the idea): receptions unders +1.96c [+0.71, +3.11] on 238 games; passing yards overs +1.95c [-0.07, +3.88] on 219. This is not a confirmation.

Power against what was declared: about 97 games and an error near 1.25c were expected; receptions gave 93 games and 2.30c, so the test was weaker than planned.

The unjudged sides (no verdict): receptions over +1.60c [-0.59, +3.86]; passing yards under -0.69c [-10.17, +8.41].

## Before and after the August baseball fee change (worth per order, c)

| Kind | Before 08-07 (games) | From 08-07 (games) |
|---|---|---|
| Hits over / under | +2.04 / -1.61 (270) | -0.54 / -2.54 (97) |
| Home runs over / under | -2.27 / +3.09 (175) | -3.50 / +1.31 (51) |
| Hits+runs+RBIs over / under | -0.34 / +1.00 (278) | -0.32 / +1.17 (119) |
| Strikeouts over / under | -0.42 / -1.18 (382) | -1.89 / -4.50 (67) |
| Total bases over / under | +0.37 / +4.23 (291) | +0.36 / +1.82 (93) |

The later period is weaker on total bases unders. It also holds September and October, so fee and calendar cannot be told apart. No game reaches the 12-14 change.

## Bids on men who did not play

110 of 2,475 orders on each side (4.4%). 16 of the over bids and 36 of the under bids filled. None of those markets paid YES; all settled part way (at a price, not 0 or 1). They are in every figure above. Without them total bases unders is +3.89c on 373 games; no kind changes sign.

## Who overpays

How often YES (the side people like to buy) won, less the middle price, on the markets that had an order. 90% intervals, not corrected for seven looks.

**Baseball.** Home run buyers overpay: priced at 13.4%, hit 10.8% (-2.66 points [-4.79, -0.26], 226 games). Hit buyers did the opposite: priced at 63.2%, hit 66.8% (+3.69 [+1.21, +6.30]). Strikeouts +2.09 [-0.40, +4.61], total bases -0.59 [-3.42, +1.94] and hits+runs+RBIs -0.06 [-2.67, +2.64] show nothing. Total bases unders earn from the price a resting bid gets, not from a priced-too-high YES: at the middle it is close to fair, and at the ask the under loses 2.85c.

**Football.** Neither shows: receptions -1.77 points [-5.04, +1.66], passing yards -2.52 [-11.86, +7.42].

## What exists, and truth

| Series | Markets listed | Two-sided at 240 min | Spread 2c+ | Games listed | Games with an order | Median spread | Median contracts, 240 to 30 |
|---|---|---|---|---|---|---|---|
| Hits | 4,083 | 881 | 522 | 1,027 | 367 | 2c | 12.6 |
| Home runs | 4,080 | 927 | 293 | 1,026 | 226 | 1c | 935 |
| Total bases | 4,083 | 892 | 539 | 1,027 | 384 | 2c | 2.5 |
| Strikeouts | 1,621 | 1,565 | 568 | 920 | 449 | 1c | 1,551 |
| Hits+runs+RBIs | 4,078 | 866 | 553 | 1,027 | 397 | 2c | 2.2 |
| Receptions | 1,184 | 974 | 264 | 108 | 93 | 1c | 198 |
| Passing yards | 199 | 187 | 32 | 107 | 25 | 1c | 2,083 |

Baseball props are mostly not two-sided four hours out (about one market in five outside strikeouts). Settlements against box scores: 199 baseball and 193 football markets compared, 0 differ; 8 drawn had no box row and none of them paid YES. 29 baseball events matched no box score game (the one checked was a rain-out).

## Before and after, one game each

The latest game in the sample with the most markets. New rows are all `passed: false`, and the arm only rests on a passed kind, so both are the same.

- **Baseball**, MIL at TB, 10-28: 9 markets quoted. Would rest before: 0. After: 0.
- **Football**, CAR at GB, 10-29: 14 markets quoted. Would rest before: 0. After: 0.

## What the lessons files change

`lessons/resting_mlb.jsonl` (32 rows) and `lessons/resting_nfl_new.jsonl` (7 rows), `check_lesson` clean. Two things a reader should know:

- The reader takes the newest row for a key. For football receptions and passing yards at T2 it now returns this season's smaller sample in place of 185.3's (receptions under +1.50c on 93 games, was +2.08c on 145). Both are `passed: false`, so no order rule moves.
- The resting arm only reads unders. A passing over kind would have been filed and never used.

## Overlaps

`who_pays/pull.py` sampled `KXMLBHIT` prints from September for another question. W109.4 scored a small NFL sample at the ask. `scorer_rest/` shares no market kind here. 185.3's football games are 2025-26 only, so none of the judged football games was in them.

## Files and re-running

`pull.py` (box, list, plan, candles; skips what is saved) · `score.py` (`exists`, `judge --old <185.3 raw>`, needs `python3.11`) · `check.py` · `lessons.py` · `slate.py` · `EXISTS.json`, `CHECK.json`, `RESULT.json`, `slate.json`, `PLAN_MISSES_*.json`. `_raw/` is 26 MB and stays out of git; the pull used 19,995 of 20,000 calls. No kind was cut. No game from 2026-11-01 on was touched.

## What was not verified

- Fills are inferred from one-minute candles (a print through the price). No real order, so queue place, partial fills and our own effect on the book are untested.
- How Kalshi set the part-way settlement for men who did not play.
- Which names or games the matching lost beyond the listed misses (`PLAN_MISSES_*.json`).
- The price ranges inside a kind are in `RESULT.json` and the lessons files; none was tested with a correction and none is a finding.
- A dated fee lookup fails on Python 3.9 (GG-2212). Scores here ran on 3.11.
