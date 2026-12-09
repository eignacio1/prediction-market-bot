DESCRIPTIVE - not a pre-registered test, no forward row read

# W152.2 - does the earned leaf's exact rule hold on games it never saw? (2025 NFL spreads, 2026-12-08)

Leaf `L|NFL|NFL_SPREAD|T3|4|down`, arm RIDE. Frozen look: +0.0750 [+0.0448, +0.1041] on 39 games, 116 rows; pre-freeze rows +0.032 [-0.028, +0.083] on 68 games (STRESS_W148_4.md).

## One sentence
**The rule made -0.4c per contract (90% interval -3.6c to +2.5c) on 196 independent 2025 NFL games (619 rows), and those games could detect a net of 4.8c or more at 80% power, so the look's +7.5c is outside what they show; the move condition added nothing (rule rows -0.4c, the same favourites without the move condition -0.1c, favourites that did not move down +0.0c).**

## What was tested
- **Data (step 1).** Kalshi's free public history lists KXNFLSPREAD for the whole 2025 season: 414 events, 10,374 markets, close dates 2025-08 to 2026-02 (the 2026-08 onward events belong to the 2026 season the leaf was fit on, so they are not independent, and 2026-11-12 on is untouchable). 285 regular-season and playoff games have a game start (Kalshi milestones, copied from the H-EDGE-5 cache, `data/starts_h5_copy.json`); 5,852 settled markets in them have **1-minute candles with yes_bid and yes_ask** (the endpoint `/historical/markets/{ticker}/candlesticks?period_interval=1`; candles are sparse, one per minute with activity, so quotes are forward-filled). **2024: not listed**, the earliest NFL spread event is 2025-08. 2025 is the only independent season on free history.
- **Bot grid.** The bot logs three snapshots per ticker. From the look-back ledger's cadence (horizon only, no outcome read): NFL spread T2 median 470 min (425-475), T3 median 55 min (52-60) before start. The leaf's "down" is therefore *the YES mid at T3 minus the YES mid at T2* (the previous row), not a move inside the last hour. Primary grid: T3 = start-55, T2 = start-465, for every sport (NBA cadence T3 51 / T2 464; NHL has no cadence on this machine and gets the same grid). Fixed before any net was read (`replicate.py` header).
- **Rule.** `retro_route.leaf_key` == (sport, market type, "T3", fav-price bin 4, "down"): favourite (mid) >= 80c and YES mid fell >= 0.5c. Imported, not re-implemented: `dedupe`, `add_moves`, `leaf_key`, `fav_side`, `side_net`, `game_id`, `boot_ci`. RIDE the favourite at the **taker touch** (YES ask, or 1 - YES bid for NO) to settlement, exact taker fee, game-clustered 90% bootstrap, seed 111 (the look's).
- **Proxy and its bias.** The snapshot is the last candle's close bid/ask at or before the minute, not the bot's own scan instant. Quotes that are a few minutes old cost the same on average whether RIDE or not; I cannot sign the bias, so the sensitivity grid below moves T3 by +-5 min and T2 by +-40 min. Rows with no two-sided uncrossed quote at T2 (1,173 of 5,852 markets, 20%, mostly deep wings) have no move and are not imputed; the ledger's own rows need a previous row the same way. Pushes: none (half-point spreads).
- **Fidelity check, descriptive.** The replicated rule rows are 99% NO-favoured (613 of 619; the look 114 of 116), 3.2 rows per game (the look 3.0), mean price paid 88.5c (the look 88.3c). The population looks like the look's.

## NFL spread, 2025 (power beside every number; detectable = 2.5 x per-game sd / sqrt(games), 80% power one-sided 0.05)

Funnel: 5852 markets, 4629 with a two-sided T3 quote, 1173 lack a T2 quote, 4610 T3 rows with a move, 285 games.

| Rows | Net per contract [90% game-clustered] / n / win vs paid / detectable |
|---|---|
| **The rule: fav >= 80c, YES mid down >= 0.5c (v1 leaf)** | -0.0038 [-0.0358, +0.0246]; 196 games, 619 rows; win 88.8% vs paid 88.5%; detectable 0.0480 |
|   of which NO-favoured | -0.0036 [-0.0334, +0.0253]; 193 games, 613 rows; win 88.9% vs paid 88.6%; detectable 0.0483 |
|   of which YES-favoured | -0.0256 [-0.3542, +0.1506]; 6 games, 6 rows; win 83.3% vs paid 85.0%; detectable 0.4172 |
| Baseline: fav >= 80c, any move | -0.0012 [-0.0234, +0.0207]; 231 games, 1582 rows; win 89.4% vs paid 88.9%; detectable 0.0345 |
| Baseline, move not down (up + flat) | +0.0004 [-0.0294, +0.0291]; 221 games, 963 rows; win 89.8% vs paid 89.1%; detectable 0.0415 |
|   not down, NO-favoured | +0.0001 [-0.0310, +0.0274]; 219 games, 939 rows; win 89.9% vs paid 89.2%; detectable 0.0406 |
|   up | +0.0110 [-0.0219, +0.0426]; 183 games, 484 rows; win 90.1% vs paid 88.3%; detectable 0.0491 |
|   flat | -0.0102 [-0.0543, +0.0280]; 186 games, 479 rows; win 89.6% vs paid 90.0%; detectable 0.0457 |

### Sensitivity to the snapshot grid (rule rows)

| T3 / T2 (min before start) | Rule net | Baseline (no move condition) | Not-down |
|---|---|---|---|
| 55 / 465 | -0.0038 [-0.0358, +0.0246]; 196 games, 619 rows; win 88.8% vs paid 88.5%; detectable 0.0480 | -0.0012 [-0.0234, +0.0207]; 231 games, 1582 rows; win 89.4% vs paid 88.9%; detectable 0.0345 | +0.0004 [-0.0294, +0.0291]; 221 games, 963 rows; win 89.8% vs paid 89.1%; detectable 0.0415 |
| 52 / 465 | +0.0021 [-0.0296, +0.0294]; 195 games, 618 rows; win 89.5% vs paid 88.6%; detectable 0.0475 | -0.0017 [-0.0243, +0.0199]; 232 games, 1579 rows; win 89.4% vs paid 88.9%; detectable 0.0342 | -0.0041 [-0.0360, +0.0244]; 223 games, 961 rows; win 89.4% vs paid 89.1%; detectable 0.0416 |
| 60 / 465 | -0.0057 [-0.0355, +0.0248]; 198 games, 607 rows; win 88.6% vs paid 88.5%; detectable 0.0473 | -0.0037 [-0.0262, +0.0185]; 231 games, 1563 rows; win 89.2% vs paid 88.9%; detectable 0.0346 | -0.0024 [-0.0326, +0.0249]; 219 games, 956 rows; win 89.6% vs paid 89.2%; detectable 0.0416 |
| 55 / 425 | -0.0022 [-0.0322, +0.0274]; 197 games, 597 rows; win 88.9% vs paid 88.5%; detectable 0.0462 | -0.0012 [-0.0234, +0.0207]; 231 games, 1583 rows; win 89.5% vs paid 88.9%; detectable 0.0345 | -0.0006 [-0.0299, +0.0273]; 221 games, 986 rows; win 89.8% vs paid 89.1%; detectable 0.0416 |
| 55 / 475 | -0.0036 [-0.0341, +0.0244]; 194 games, 611 rows; win 88.9% vs paid 88.5%; detectable 0.0474 | -0.0012 [-0.0234, +0.0207]; 231 games, 1582 rows; win 89.4% vs paid 88.9%; detectable 0.0345 | +0.0003 [-0.0297, +0.0285]; 221 games, 971 rows; win 89.8% vs paid 89.1%; detectable 0.0415 |

### Transfer: the same v1 rule, 2025-26 game markets (primary grid; description only, no verdict)

| Market | Rows | Rule (down), NO-favoured | Rule (down), YES-favoured | Baseline bin 4 (any move) |
|---|---|---|---|---|
| NBA spread (1-in-3 game sample) | 5295 T3 rows with a move, 442 games | -0.0351 [-0.0638, -0.0094]; 361 games, 915 rows; win 85.5% vs paid 88.3%; detectable 0.0408 | +0.0326 [-0.0915, +0.1438]; 17 games, 18 rows; win 88.9% vs paid 84.7%; detectable 0.2011 | -0.0399 [-0.0612, -0.0193]; 434 games, 2027 rows; win 84.6% vs paid 87.8%; detectable 0.0267 |
| NBA moneyline | 1311 T3 rows with a move, 1359 games | 0 games | -0.0682 [-0.1386, -0.0024]; 98 games, 98 rows; win 79.6% vs paid 85.5%; detectable 0.1010 | -0.0174 [-0.0492, +0.0141]; 316 games, 316 rows; win 86.1% vs paid 87.0%; detectable 0.0478 |
| NHL puck line | 5112 T3 rows with a move, 1279 games | -0.0356 [-0.0563, -0.0149]; 741 games, 891 rows; win 83.4% vs paid 86.1%; detectable 0.0321 | 0 games | -0.0325 [-0.0475, -0.0176]; 1266 games, 1733 rows; win 83.7% vs paid 86.1%; detectable 0.0240 |
| NHL moneyline | 1388 T3 rows with a move, 1454 games | 0 games | 0 games | 0 games |

NBA moneyline, NHL moneyline: "0 games" means no row passed the leaf's filters (a favourite >= 80c with a two-sided T3 quote and a T2 quote that fell): NBA moneyline's only rule rows are YES-favoured (98 games); NHL moneyline has no >= 80c favourite at all in the candles. NBA spread is a declared 1-in-3 sample of games (crc32 of the event ticker, `SAMPLE_MOD`) because the free endpoint caps the fetch rate; the other four series are complete.
For NBA and NHL "down" means opposite things by side: on a NO-favoured spread / puck-line row it is "the favourite firmed", on a YES-favoured moneyline row "the favourite weakened". They are reported separately.

## What it says, and does not
- The earned leaf's net does not show up on the 2025 NFL spreads. A true +7.5c would have been detected (detectable 4.8c at n = 196 games), and the interval tops out at +2.5c. Pre-freeze (+3.2c, 68 games), look (+7.5c, 39 games) and independent 2025 (-0.4c, 196 games) sit in descending order, the pattern a selected leaf leaves when the first draw was the high one.
- The move condition's own contribution is -0.3c (rule -0.4c against not-down +0.0c), well inside both intervals. Generic favourite-riding at 80c+ on NFL spreads is -0.1c here, consistent with H-EDGE-5 / H-ROUTER-3. The win rate on the rule rows (88.8%) is the price paid (88.5%): the favourites are priced right, and the fee is the margin.
- The transfer rows are negative where there is power: NHL puck line rule -3.6c [-5.6, -1.5] on 741 games, but its no-move baseline is -3.3c [-4.8, -1.8], so the move condition adds nothing there either; NBA spread rule -3.5c [-6.4, -0.9] against baseline -4.0c. NBA moneyline YES-favoured -6.8c on 98 games is wide and unreplicated. These say RIDE at 80c+ is routed away in those cells, not that anything closes.
- **Not established:** that the leaf is zero in the 2026 season. The forward rows of the leaf are untouched (rule 3); this is a different year of the same market. The decay watch and LEAF-MAP-FWD stay what they are. Timing is emulated: if the bot's actual T3 scan instant differs from 55 min by more than the grid covers, this misses it. 20% of markets have no T2 quote.
- Routing: this file changes no leaf map and no frozen test. Hypothesis closed (H-LEAF-REPL-1, parked for R&D): the exact v1 rule on 2025 NFL spreads. No cell, market or arm closes. The unit-of-testing question (B-198) is Earl's, and no forward PREREG is written here.

## Reproduce
`fetch_lists.py` (market lists), `fetch_candles.py <SERIES> 8 [mod]` (resumable, ~7 req/s), `replicate.py results.json` (~5 min), `render.py results.json`. Candles under `data/` are not committed (about 500 MB). Tests: `tests/test_w152_2_replication.py`.
