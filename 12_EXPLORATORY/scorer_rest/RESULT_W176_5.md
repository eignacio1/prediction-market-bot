# W176.5: the cheap-scorer resting bid, give-up and gap (2026-12-23, EXPLORATORY, Kelly 0)

**Answer:** the stream stays OFF. A filled bid at the worst place in line gives up 0.33c (-0.65..-0.02) against the last mid, the gap on the
NHL/NFL rows is +2.13c (+0.50..+3.88), but on the new games' NHL/NFL rows alone the gap is -2.70c (-7.34..+2.49), and no pull rule beat
having no rule. Neither "ship" nor "no bet" is met by the written rule (`SPEC.md`). **Install recommendation: do not install.**

All intervals are 90%, game-clustered. Cents per $1 contract. Sign: minus is money lost. Sum of give-up and gap is about +1.25c (old
and new together); it rests on a gap read mostly from the games that produced the lead.

## Counts

| | bids | games | filled worst | filled best |
|---|---|---|---|---|
| Old (W175.4's bids): NFL 447, NHL 258 | 705 | 136 | 93 | 184 |
| New: NFL 86, NBA 58, NHL 22 | 166 | 48 | 19 | 38 |
| All (`bids_w176_5.csv`) | 871 | 184 | 112 | 222 |

Dropped from the old draw: 15 with no last mid (one-sided book), 33 non-binary settlements (player did not play, as W175.4 excluded).
W175.4's 720 = the 705 here + the 15. Keeping both kinds moves the old worst-place give-up to -0.12c (-0.47..+0.23); the new figure is
unchanged.

## Fills and unfilled, side by side (no pull rule, worst place)

| | filled: last mid − our price − fee | unfilled: last mid − our price | filled: net to settlement | unfilled: net had it filled |
|---|---|---|---|---|
| Old | -0.24 (-0.58..+0.09) | +2.46 (+2.05..+2.90) | -0.48 (-5.28..+4.39) | +4.17 (+2.01..+6.32) |
| New | -0.79 (-1.36..-0.12) | +3.45 (+2.46..+4.54) | +3.58 (-6.74..+15.90) | +2.67 (-2.06..+7.95) |
| All | -0.33 (-0.65..-0.02) | +2.65 (+2.28..+3.05) | +0.21 (-4.13..+4.83) | +3.88 (+1.94..+5.92) |

The unfilled are the ones whose price ran away upward. That is the adverse selection: we are filled on the worse ones. At the best place
in line the give-up on all rows is +0.16c (-0.03..+0.34).

New by sport, give-up worst place: NFL -0.68 (-1.27..-0.04) on 16 fills; NHL -2.50 on 2 fills; NBA 1 fill (cannot be judged).

## The gap (settled − last mid before start, mid 3c to 20c)

| Rows | 3-10c | 10-20c | 3-20c (rows/games) |
|---|---|---|---|
| All | +1.03 (-0.64..+2.81) | +3.07 (+0.88..+5.30) | +2.16 (+0.65..+3.69), 1398/642 |
| NHL | +2.73 (-0.35..+6.18) | +2.42 (-0.87..+5.71) | +2.54 (+0.17..+4.89), 545/256 |
| NFL | -0.21 (-2.06..+1.75) | +3.06 (+0.02..+6.13) | +1.51 (-0.32..+3.50), 803/363 |
| Old, the lead's 175 sampled games | +2.91 | +3.66 | +3.36 (+0.16..+6.91), 324/170 |
| Old, the lead's other games | +1.04 | +2.85 | +2.03 (+0.25..+3.78), 918/448 |
| **New rows, all sports** | -2.60 (-5.85..+2.17) | +3.01 (-3.68..+10.79) | +0.49 (-4.09..+5.76), 156/46 |
| New NHL | -7.19 | -5.93 | -6.37 (-10.72..+0.34), 23/6 |
| New NFL | -6.82 | +1.17 | -2.49 (-7.15..+2.69), 83/17 |
| New NBA | +5.60 | +11.35 | +8.59 (-2.01..+21.74), 50/23 |

The new rows do not confirm the gap and do not refute it: their interval contains +2c.

## The three pull rules

| Rule | old fills / give-up | new fills / give-up | saved per bid placed against no rule (new) |
|---|---|---|---|
| R0 none | 93 / -0.24 | 19 / -0.79 | 0 |
| R1 cancel 2 h before start | 61 / +0.07 | 10 / -0.62 | +0.05c (+0.01..+0.11) |
| R2 step the bid down only | 55 / +0.21 | 12 / -0.43 | +0.06c (+0.01..+0.12) |
| R3 cancel when the other scorers' mean mid falls 1c | 81 / -0.17 | 18 / -0.84 | 0.00c |

R1 and R2 do cut the give-up, but they also remove fills that carry the gap. On the old games, value per bid PLACED (filled × (give-up +
gap of its tier)) was R0 0.306c, R1 0.229c, R2 0.227c, R3 0.273c, so **R0 was chosen and no rule ships**. This choice holds only if the
gap is positive: with a gap of zero or less, R2 would be the better of the four, and not bidding better still.

## When we get picked off (112 worst-place fills, old and new together)

- Minutes from posting to the fill, quartiles: 90 / 203 / 278. Minutes left before the start: 81 / 156 / 269.
- Move in the 30 minutes before the fill, against a random 30-minute window (mean cents; share that fell 1c or more):

| Watched | before a fill | random window |
|---|---|---|
| The player's own quote (n=110) | -0.03; 11% | -0.09; 7% |
| The player's next rung (n=12) | -0.13; 8% | 0.00; 0% (n=10) |
| Other scorers in the game (n=111) | +0.05; 1% | -0.02; 4% |
| Game total (n=112) | 0.00; 5% | +0.04; 4% |

Nothing visible in these quotes moved first, which is why a rule watching them saves little. The next rung is too thin to say. What moved
the price may be in the prints or in lineup news; neither was tested as a trigger.

## Worst night at $1 a contract (no rule, worst place)

Worst observed -$3.94 across 96 nights. NHL+NFL 16-game nights resampled: 1-in-100 night -$15.43, mean of the worst 1% -$16.76. Worst
single game -$3.94. The stream's caps ($400 of orders a day, $25 a game) bound a night at $400 of demo money.

## What the answer can now detect

The give-up is measured to about ±0.3c (old or all) and ±0.6c (new), inside the ±1.5c bar. The gap is measured to ±1.7c on the NHL/NFL rows
and ±4.9c on the new ones. The open question is the gap alone, on games the lead never read. `scorer_props/rows.csv` and W175.4 read no
NHL or NFL game from 2026-11-01 on; those games answer it from public quotes, with no order and no install
(`PREREG_DRAFT_SCORER_REST_1.md`).

## The stream (switch still OFF)

- Each order now carries `expiration_time` = start − 5 min. The field is in Kalshi's published `CreateOrderV2Request` schema;
  `KalshiClient.submit_order` gained an optional argument, and the request body is unchanged for every other caller.
- A halt cancels the stream's resting bids on the next run (at most 5 minutes, not 60 seconds; see the ADR-0072 addendum draft).
- A refused cancel on an order the venue already closed or expired now closes it in the ledger.
- No pull rule added.

## Method, deviations, not verified

- Data: Kalshi public minute candles, prints and settlements; finished games before 2026-11-01; about 1,277 calls (1,273 by the script,
  about 4 by hand) against a cap of 1,300.
- Deviation: the SPEC said the before-fill moves would be pulled for old fills only; they were pulled for old and new (112).
- New bids are fewer than hoped: NHL 6 games, NBA 1 worst-place fill.
- The block calls the lead's 677 games "not used by 175.4"; in fact all of 175.4's games are among them. 494 of the lead's games were not.
- NOT verified: `expiration_time` on a real demo order (fake venue only); what the venue returns when cancelling an expired order; real
  queue place (bounded best/worst, GG-2073); lineup-news timing; fills on the demo book.
