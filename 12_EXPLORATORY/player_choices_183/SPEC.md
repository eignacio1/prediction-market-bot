# W183.3 - choices for every prop, parlay and team-total cell without a tree

Written 2026-12-26, before any fit or score of this block. BET TEST: routing. Nothing here is a verdict on our price. Demo and shadow only; Kelly 0.

## Expert sheet
1. Discipline: head of props and parlays at a retail book. Terms: leg error (a leg hits more or less often than its price), link error (legs move together more or less than priced).
2. Method: per cell, all five arms bought at the ask after taker fee, held to settlement, partially pooled (M4). Rejected: a tree per cell, each alone (longshot table: 202 failed, 0 passed; 182.1 armed nothing).
3. Evidence: a leaf is armed only if its pooled lower 90% bound > 0, survives Benjamini-Hochberg across leaves, and its held-out games are > 0. Everything else is a scored NO_BET.
4. Reference class: all prices in the same range for the same kind of bet, then this stat, then this cell. Retail overpays longshots and parlays (M7); measured here, not assumed.
5. Failure modes: a longshot rule read off a few hot nights; parlay priced by multiplying; an arm skipped because it looks unlikely.
6. Have: 13,665 judged NBA prop quotes, 48,586 settled leg results, 13,877 public parlay tickets. Lack: football prop season, PRA quotes, T1 quotes, injury reports Jan-Apr 2026 (thin, unknown not "no"). Proxy: borrowed cells, marked.
7. Search (2026-12-26): [UCD WP2025/19](https://www.ucd.ie/economics/t4media/WP2025_19.pdf) and [CESifo, Makers and Takers](https://www.ifo.de/en/cesifo/publications/2025/working-paper/makers-and-takers-economics-kalshi-prediction-market): Kalshi favourite-longshot bias. Linked player legs: nothing found.

## The 24 cells
Keys are `<registry name>|<band>`, as board rows carry them. "Quotes" = quotes with a result that this block can use.

| Cells | Count | Own quotes | Games | Starts from |
|---|---|---|---|---|
| NBA_PLAYER_POINTS T1, T2, T3 | 3 | 5,650 | 1,092 | the other NBA stats in the same price range; T1 has no quotes: borrowed from T2 |
| NBA_PLAYER_REBOUNDS T1, T2, T3 | 3 | 4,451 | 1,065 | same |
| NBA_PLAYER_ASSISTS T1, T2, T3 | 3 | 3,472 | 1,053 | same |
| NBA_PLAYER_THREES T1, T2, T3 | 3 | 3,271 | 1,023 | same |
| NBA_PLAYER_PRA T1 | 1 | 0 | 0 | the four NBA stats pooled (borrowed) |
| NFL_PLAYER_ANYTIME_TD T1, T2; PASS_YDS T1; REC_YDS T1, T2; RECEPTIONS T1, T2; RUSH_YDS T1, T2 | 9 | 0 | 0 | NBA pooled estimate by price range (borrowed) |
| NBA_SAME_GAME_COMBO T3 | 1 | public tickets (Nov-Dec 2026), evaluation only | - | the game-line and prop longshot pools (borrowed where unfitted) |
| NHL_TEAM_TOTAL T1 | 1 | longshot table rows | - | NBA/NFL team totals (borrowed, not fitted) |

Four more prop cells are baseball hits: idle until March, not touched.

## Declared version (the one judged)
- Arms: RIDE, FADE, MODEL_FADE, MOMENTUM, POT_OF_GOLD (buy the side priced 15c or under). All five listed on every leaf; null = no data for it.
- Price bands of the YES mid: <=.15, .15-.35, .35-.65, .65-.85, >.85. Pooling: per (price range, arm) across the four stats, `quant.variance.partial_pool`; game-clustered standard errors.
- Times: T2 from the 4-hour quote, T3 from the 30-minute quote. MOMENTUM at T3 is the move from 4 hours to 30 minutes; T2 has no earlier quote (null).
- Hold-out: whole games, the last 30% by date.
- Questions asked by a leaf: price only. `gap` is not used to split: the quotes carry the W182.1 price, not the shape price live rows carry. MODEL_FADE is scored with the W182.1 price and labelled so. "Why" (star out) is reported as a table, not wired: unknown for much of the season.
- Fee: `quant.money` current taker fee.

## Parlay price
Decompose on W171.2 tickets (leg mids and results): leg error (leg hit - mid), link error (all-legs hit - product, and our pairs price - product), by leg count and kind. Change only the part that is wrong, in the combo price path, default OFF. No constant is fitted on games from 2026-11-01 on; the public tickets and the 125 quotes are read for evaluation only. H-COMBO stays a draft; EXP-047 rows untouched.

## Checks done before writing
200 settled prop quotes (random_state 1833) against box scores: 200 checked, 0 missing, 0 disagree with Kalshi's settlement.

## Also tried
Listed in RESULT_W183_3.md, whatever they show.

## Amendment 1 (after the first run, 2026-12-26)

The first run armed one leaf, NBA rebounds T2 above 85c, on 4 fit games that all won: its game-clustered standard error was far below what
4 games can show. Change: every standard error is floored at sqrt(p(1-p)/quotes) at the mean price paid. It can only remove arming, never add
it. Both runs are listed in RESULT_W183_3.md.
