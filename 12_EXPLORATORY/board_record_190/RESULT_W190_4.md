# W190.4: what each string did comes back to it

Shadow only. No order, no install, Kelly 0, $0. `PM_GAME_BOARD` stays OFF. No outcome, settlement or profit was read.

## What it does

- `scripts/fills_back.py`: five order logs and the cancel log in, one line a string out. The same logs give the same bytes.
- `game_board/record.py`: puts `fills` and `worth` on each string. A string with few games leans on its market, then sport, then all sports: weight = games / (games + 10). Every record says which level it came from, its games and its error. Nothing is ranked or picked.
- A waiting order lands only on a waiting string. A crossed order lands on the take string of its arm.

## Streams joined

| stream | orders on the saved logs | usable | a planted order changes a string |
|---|---|---|---|
| arm_orders | 1,340 | 1,331 (127 filled; 9 the log cannot say) | yes |
| engine_arm_orders | 0 | 0 usable, because no order in the log | yes |
| props_arm_orders | 0 (only skips) | 0 usable, because no order in the log; NBA from 11-01 is sealed to a count | yes |
| props_shape_orders | 0 | 0 usable, because no order in the log | no: the shape arm is no arm of the frame; counted as "no matching string" |
| combo quotes | 0 | 0 usable, because no order in the log | no: a quote request is no arm of the frame; counted as "no matching string" |

**Against the bar:** three of five streams change a string's record. The other two are counted in named buckets, as the block asked. "Five of five" is not met as written.

## The tree, on the saved orders (all rest; demo; 11-12 to 11-19)

Root = the arm that sent the order; then sport, bet type, band, side, own price in 20c bands.

| sport | bet type | band | orders | filled | games | strings |
|---|---|---|---|---|---|---|
| NBA | game total | T1 | 96 | 0 | 6 | 5 |
| NBA | game total | T2 | 168 | 7 | 9 | 19 |
| NBA | game total | T3 | 71 | 12 | 13 | 20 |
| NBA | spread | T1 | 35 | 0 | 3 | 5 |
| NBA | spread | T2 | 328 | 58 | 14 | 19 |
| NBA | spread | T3 | 183 | 34 | 23 | 21 |
| NBA | team total | T2 | 209 | 0 | 10 | 10 |
| NBA | team total | T3 | 93 | 0 | 20 | 10 |
| NFL | game total | T1 / T3 | 15 / 12 | 0 / 4 | 3 / 3 | 3 / 6 |
| NFL | spread | T1 / T3 | 15 / 15 | 2 / 5 | 3 / 3 | 1 / 3 |
| NFL | team total | T3 | 6 | 5 | 2 | 2 |
| NHL | game total | T1 / T2 / T3 | 11 / 25 / 18 | 0 | 8 / 3 / 4 | 2 / 8 / 2 |
| NHL | moneyline | T2 / T3 | 6 / 1 | 0 | 3 / 1 | 4 / 1 |
| NHL | puck line | T1 / T2 / T3 | 12 / 7 / 5 | 0 | 9 / 2 / 5 | 2 / 6 / 4 |

**Strings are thin.** 153 strings have their own record: the median has 4 orders on 2 games, 53 have one game, 4 have 10 games or more. So almost every string opens leaning on its group.

NBA team totals: 302 orders, 0 filled. NHL: 85 orders, 0 filled. These are demo books; they say nothing about a real book.

## Before and after one night (11-19, 142 orders)

- Own records: 16 strings new, 24 changed.
- On a made-up grid of 2,100 strings (21 cells x 5 arms x 2 sides x 2 ways x 5 prices), 840 changed their fill record. Median move 1.2 points of fill rate, largest 13.4.
- The largest moves are thin strings: one more game on a string with one game moves it a lot. The error beside it says so.
- One game, `NBA:26NOV18HOUIND`: 84 orders, 2 filled, over 27 strings.

**Worth after a night of results** (a made-up night row: no night file exists on this Mac). One row for NBA spread T3 FADE, +4.0c, 12 games: 10 of 100 strings of that cell changed, all FADE, all taking. They went from no worth to +4.0c, error 1.2c, scope own. Waiting strings did not move.

**Worth today, from committed lessons:** waiting strings get the resting replay's worth at market or sport level. Taking strings have none until `results_back` writes night rows.

## Choices made here, for the window

1. The `rest_worth` lessons name a side and no arm. Each is filed on every arm's waiting string on that side, as the frame says waiting is a way in for every arm.
2. `rest_cost`, `rest_fill` and `demo_rest_fill` lessons are not joined: `fills` holds what our orders did, and a fill alone never writes a worth.
3. `median_s` is the time until the cancel answered, about the order's lifetime (60 s). It is not time to fill, which no log holds.
4. Saved orders with no placement field (from before the field) are read as waiting at the touch.
5. H-EXEC-4's population is arm orders filled after 11-20. On the server `fills_back` reads whether those filled, never how they settled. The block allows "filled or not" for game lines. If H-EXEC-4's seal means fill counts too, do not run the box key.
6. A demo fill record is scoped `demo:` and never changes a worth.

## Quant modules

Joined: `variance.clustered_mean` (the error, clustered by game). `money.fee` comes through the frame and priced the hand check.

| module | where it goes | why not here |
|---|---|---|
| absorbing | facts (190.2) | a drive's chain of states, not an order record |
| bayes_skill | a scored look | weighs engine against market; needs outcomes |
| blend | arms and views (190.1) | needs outcomes to fit a weight |
| blend_power | pre-registration | plans looks; nothing here is judged |
| calibration | proof | needs outcomes |
| coherence | ladder view (190.1) | checks one snapshot of a ladder |
| costs | parked | old fee rule; `money.fee` replaces it |
| dtmc | parked, here later | needs fill time, which is not logged |
| fill_decomposition | parked | needs settle minus price on fills, sealed for game lines |
| fills | parked, here later | its hazard needs fill time; its markout needs prices, sealed |
| ladder_loo | ladder view (190.1) | prices a strike from its neighbours |
| leaf_key_fav | frozen test | read, never edited |
| leaf_map_v2_forward | frozen test | read, never edited |
| multiplicity | proof | the record ranks nothing |
| news_lag | facts and clock (190.2, 190.3) | price against news time |
| placement | parked, here later | needs price and markout after a fill, sealed |
| price_dynamics | clock and routes (190.3, 190.5) | price series, not orders |
| props_calib | a lesson builder | market worth from a price archive; needs outcomes |
| ride_net | a lesson builder | same |
| scoring | proof | needs outcomes |
| tails | routes and sizing (190.5) | drawdown of staked money |
| weather_calib | parked | weather markets have no string |

`inference.cluster_bootstrap` does the same job as `clustered_mean` here. `variance.partial_pool` was not used: with this few games its spread estimate is noise, so the fixed weight is used and stated.

## Not verified

- Nothing was read on the server: `fills_back_dry` is TO RUN. Memory on the Mac peaked at 25.5 MB.
- No real order from engine, props, shape or combo logs.
- Nothing runs `fills_back` each morning, and no caller passes `records` yet. Until the board runner passes fill rows plus `load_lessons()`, the stage reports "records not given" and changes nothing.
- The weight constant (10 games) is a choice, not fitted.

- Disk: 19.5 GB free at the start check, 12 GB later, under the block's 14 GB line; the work left wrote under 1 MB and went on.

## Reading

- [Fill Probabilities in a Limit Order Book with State-Dependent Stochastic Order Flows](https://arxiv.org/pdf/2403.02572) (Lokin and Yu)
- [Deep Attentive Survival Analysis in Limit Order Books](https://arxiv.org/pdf/2306.05479)

I found nothing on pooling sparse fill cells; the weighting rule is ordinary shrinkage toward a group.
