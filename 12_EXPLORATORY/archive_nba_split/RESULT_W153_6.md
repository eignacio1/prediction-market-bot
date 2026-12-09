EXPLORATORY, backward look-back, not a PREREG. Spec committed first: `SPEC_W153_6.md` (fe37dae). No 2026-27 NBA row, no forward row of any frozen test read. Full tables: `RESULT_TABLE_W153_6.md`, `result_w153_6.json`.

# W153.6: the Muse shot-zone split (H-DEPTH-ARCH-2) re-scored on held-out 2025-26 spreads and totals

## One sentence
**The split, unchanged, made -2.5c per contract (95% CI -3.8c to -1.2c) on 294 held-out 2025-26 spread and total games, which could detect 1.7c or more at 80% power, so W151.4's +4.1c moneyline lead did not carry to spreads and totals; the split's only gain was avoiding losses in the neutral leaf (+1.25c over riding every leaf), while riding itself loses on these markets.**

## Setup (as the spec fixed it)
Same 2024-25 profiles (archive SHA 8d8d6152, 30/30 teams), same cuts (re-fit on W151.4's first 198 games reproduced both to 1e-9 before scoring), same arm map (away_edge ride, neutral no bet, home_edge ride). Held-out = games dated after 2026-03-17 (W151.4's last training game). Quote = last 1-min candle at or before tip-60min, taker fee 0.07 q (1-q), rows with mid in [0.25, 0.75], per-game mean, 95% bootstrap over games. RIDE = buy the side priced above 50c; FADE (here) = the complement. That FADE is not W151.4's tree FADE, which needs a model probability that spreads and totals do not have.

Funnel: spreads 4,606 settled markets / 294 games, 407 no quote, 2,312 outside the band; totals 3,455 / 294, 221 no quote, 915 outside the band; home / away order from the ticker matched the 397 rows' order in 100% of the 2,624 rows that could be checked (0 flipped); 0 games dropped for a missing profile. Moneyline: 196 of W151.4's 199 held-out games (3 played on 03-17 excluded). Spread and total cover the whole of 03-18 to the end of the playoffs; 203 of the 294 games are on or before 04-12 (the moneyline's window).

## Table (T3 = start - 60 min; net per contract; power beside every number)

| scope | games | RIDE | routed (fixed map) | gain routed - ride | detectable |
|---|---|---|---|---|---|
| moneyline (W151.4's games, minus 03-17) | 196 | +1.6c [-3.9, +6.7] | **+3.9c [-0.4, +8.1]** | +2.3c [-0.6, +5.5] | 5.6c |
| spread | 294 | -4.8c [-6.8, -2.7] | -3.9c [-5.7, -2.0] | +0.9c [-0.2, +1.9] | 2.3c |
| total | 294 | -2.8c [-4.8, -0.8] | -1.2c [-2.9, +0.6] | +1.6c [+0.7, +2.5] | 2.3c |
| **spread + total** | **294** | -3.8c [-5.2, -2.3] | **-2.5c [-3.8, -1.2]** | +1.25c [+0.5, +2.0] | 1.7c |
| all three, game-level mean | 294 | -2.7c [-4.2, -1.0] | -1.2c [-2.7, +0.2] | +1.4c [+0.6, +2.3] | 1.8c |
| spread + total, <= 04-12 only | 203 | -3.4c [-5.2, -1.7] | -2.0c [-3.5, -0.3] | +1.5c [+0.6, +2.3] | 2.1c |

Per leaf, spread + total (games 100 / 80 / 114): RIDE -2.6c / -4.6c / -4.3c, complement FADE -2.2c / -0.2c / -0.5c. Neutral-leaf RIDE -4.6c [-7.0, -2.1] is the one resolved leaf number. T3 = start - 55 min: every routed and gain number within 0.3c of the above.

## How it reads against the spec's rule
The spec said the split "holds on this look" only if the routed net on spreads and totals pooled is above zero with the interval excluding zero **and** the gain over single-arm RIDE is above zero with its interval excluding zero. The routed net is **below** zero with the interval excluding zero (-2.5c), so it **does not hold**. The gain does clear zero (+1.25c [+0.5, +2.0]), and it is real in the sense that the neutral leaf's RIDE loses 4.6c, but it is a smaller loss, not a profit.
- RIDE on the market's lean loses on both spreads (-4.8c) and totals (-2.8c) at tip-60min after the taker fee, in all three leaves. That is the cost of crossing the spread in a fairly priced market, and the split does not change the sign. The arm map the split inherited from the moneyline (ride, ride, no bet) is the wrong map for these markets.
- The complement FADE is flat on spreads (+0.1c [-2.0, +2.1]) and slightly negative on totals; neither resolves from zero.
- The moneyline row (+3.9c routed) is the same games W151.4 already scored, so it adds nothing new, and the spread and total markets on those very games say the lead does not generalise across market types.
- What was not tested: whether the split predicts the direction of a spread or total outcome (a hit-rate or calibration test); this look judges the arm after costs. A leaf's resolved loss (RIDE neutral) is a routing result: **no bet in the neutral leaf on spreads and totals**, and in the edge leaves ride does not pay either (-2.6c, -4.3c), so the routing in words is no bet in all three leaves on spreads and totals; no cell, market or arm closes.

## Routing in words
Spreads and totals: no bet in every leaf (ride loses, fade is flat inside its interval). Moneyline: unchanged from W151.4 (ride in the edge leaves, no bet in neutral), still unresolved at +3.9c [-0.4, +8.1] with 5.6c detectable. Hypothesis closed on this look (H-DEPTH-ARCH-2 as a cross-market tree split, parked for R&D); the moneyline reading stays open and untested forward.

## Proposal for B-198
None. The pooled-forward-test proposal the block asked for is conditional on the split holding, and it did not. If Earl wants the moneyline lead tested forward, the unit is the moneyline alone: at sd 0.31, detecting a true +4.1c at 80% power needs n = (2.5 x 0.31 / 0.041)^2, about 360 games; if the true lead is half that, about 1,400, more than a season's 1,230. That is a number for him, not a PREREG.

## Reproduce
`w153_6_fetch.py lists`, `... candles KXNBASPREAD`, `... candles KXNBATOTAL` (~25 min, ~8,000 requests), `w153_6_profile.py` (cut check), `w153_6_score.py [60|55]`. Cache `w153_6_data/` is git-ignored. Game start times were copied from the H-EDGE-5 milestone cache (W152.2's copy). Tests: `tests/test_w153_6_split_rescore.py`.
