# W181.6: one tested price for two-leg same-game parlays (report; nothing on; Kelly 0)

`SPEC.md` was written first. Code: `board_draws/pairs.py` (the table and the one function), `run_pot_of_gold.py` (reads it only with `PM_POG_PAIR_PRICE=on`, default OFF), tests `tests/test_w181_6_pairs.py`. Numbers: `bought.json`, `links.json`, `judge.json`, `draws.json`, `overpay.json`.

## Verdict
- **12 of the 20 most bought pairs are accepted, 8 are refused.** On the accepted pairs our two-leg price beats multiplying on held-out seasons: log loss −0.00090 [−0.00095, −0.00084], 5,049 games. Over all twenty: −0.00079 [−0.00084, −0.00074]. The two-leg bar is met.
- **Three and four legs are not shown to beat multiplying.** 3 legs −0.00003 [−0.00021, +0.00014] (31,908 sets); 4 legs +0.00003 [−0.00010, +0.00015] (30,642 sets). `pairs.py` returns `unproven` for them, with our number attached. The sets were drawn at random from accepted pairs, so most carried near-zero links; this does not show the strong-link triples are no better.
- **The most bought pair is refused.** Two touchdown scorers on opposite teams: history says +0.33c over multiplying, and held out it does not beat multiplying (−0.00009 [−0.00020, +0.00002]).
- **Where we priced it, buyers paid about our joint price before the fee.** They paid about 1.1c over the product, plus about 0.9c fee.
- **The simulation's links are often wrong.** The corrected NFL layer puts two teammates' receiving yards about 6c above multiplying; history says 0.5c below. Registered as GG-2189.

## The count (reproduced)
4,341 real parlays of two to four legs; 1,606 sit in one game (NFL 1,137, NBA 397, NHL 72). Touchdown x touchdown 471, its PROT version 228, receiving yards x touchdown 151, NBA points x points 126. All match the block.

## Links, draws and the judgment
Cents are the chance both happen minus the product of the two, at the median line people buy. Links: maximum likelihood with each leg's own realised frequency, shrunk within its family, NBA 2022-23 to 2024-25, NFL 2021 to 2025. NFL draws: the frozen player layer on a proxy board, base and `w166_2_nfl_a`. **Wave 166 chose that correction on 2025**, so 2025 is shown apart. NBA draws: W161.4's saved 2025-26 readings (rho, no rebuild).

| pair | games | measured, c | base 2021-24 | corrected 2021-24 | base 2025 | corrected 2025 | status | ours − product log loss, held out [90%] |
|---|---|---|---|---|---|---|---|---|
| NBA assists x rebounds, same | 3690 | +3.25 ± 0.09 | — | — | rho +0.047 (real +0.192) | rho +0.046 | ACCEPTED | -0.00680 [-0.00743, -0.00613] |
| NBA points x points, mates | 3690 | -0.18 ± 0.05 | — | — | rho -0.071 (real -0.020) | rho -0.068 | ACCEPTED | -0.00003 [-0.00005, -0.00001] |
| NBA points x points, opps | 3690 | +0.27 ± 0.04 | draws not measured | draws not measured | draws not measured | draws not measured | ACCEPTED | -0.00005 [-0.00007, -0.00002] |
| NBA points x rebounds, mates | 3690 | +0.22 ± 0.04 | draws not measured | draws not measured | draws not measured | draws not measured | ACCEPTED | -0.00003 [-0.00005, -0.00001] |
| NFL PASSYDS x RECYDS, mates | 1352 | +5.06 ± 0.18 | +0.46 | +7.57 | +0.46 | +7.57 | ACCEPTED | -0.01690 [-0.01892, -0.01490] |
| NFL PASSYDS x TD, mates | 1352 | +2.00 ± 0.16 | +0.95 | +1.08 | +0.94 | +1.06 | ACCEPTED | -0.00376 [-0.00479, -0.00279] |
| NFL PASSYDS x ml, own | 1352 | +1.24 ± 0.45 | +1.60 | +1.70 | +1.59 | +1.66 | ACCEPTED | -0.00176 [-0.00314, -0.00044] |
| NFL RECYDS x RECYDS, mates | 1359 | -0.53 ± 0.15 | +0.21 | +6.13 | +0.20 | +6.15 | ACCEPTED | -0.00031 [-0.00048, -0.00015] |
| NFL RECYDS x TD, opps | 1359 | +0.52 ± 0.08 | +0.25 | +1.58 | +0.25 | +1.57 | ACCEPTED | -0.00023 [-0.00034, -0.00012] |
| NFL RSHYDS x TD, same | 1359 | +6.54 ± 0.26 | +0.46 | +0.98 | +0.47 | +1.00 | ACCEPTED | -0.03693 [-0.04196, -0.03188] |
| NFL TD x TD, mates | 1359 | -0.49 ± 0.08 | +1.02 | +1.14 | +1.03 | +1.14 | ACCEPTED | -0.00031 [-0.00049, -0.00012] |
| NFL TD x ml, own | 1359 | +2.43 ± 0.14 | +2.66 | +2.64 | +2.67 | +2.64 | ACCEPTED | -0.00533 [-0.00636, -0.00429] |
| NFL PASSYDS x RSHYDS, mates | 1352 | -1.08 ± 0.31 | +0.37 | +0.67 | +0.35 | +0.64 | REFUSED | -0.00056 [-0.00127, +0.00021] |
| NFL RECYDS x RECYDS, opps | 1359 | +0.50 ± 0.13 | +0.18 | +3.78 | +0.17 | +3.78 | REFUSED | -0.00012 [-0.00025, +0.00001] |
| NFL RECYDS x RSHYDS, mates | 1359 | -0.31 ± 0.14 | +0.14 | +0.48 | +0.14 | +0.48 | REFUSED | -0.00007 [-0.00016, +0.00001] |
| NFL RECYDS x RSHYDS, opps | 1359 | +0.07 ± 0.13 | +0.03 | +0.20 | +0.04 | +0.18 | REFUSED | +0.00004 [+0.00001, +0.00007] |
| NFL RECYDS x TD, mates | 1359 | +0.28 ± 0.08 | +0.40 | +1.75 | +0.40 | +1.75 | REFUSED | -0.00005 [-0.00011, +0.00002] |
| NFL TD x TD, opps | 1359 | +0.33 ± 0.08 | +0.17 | +0.30 | +0.18 | +0.31 | REFUSED | -0.00009 [-0.00020, +0.00002] |
| NFL ml x total, game | 1359 | +0.00 ± 0.03 | -0.00 | -0.00 | -0.00 | -0.00 | REFUSED | +0.00000 [+0.00000, +0.00000] |
| NFL spread x total, game | 1359 | +0.00 ± 0.26 | +0.01 | +0.01 | +0.02 | +0.02 | REFUSED | +0.00006 [-0.00000, +0.00011] |

Two accepted NBA points pairs and points x rebounds have links under 0.3c. They pass because the interval is below zero; in money they are the product.

**Draws against life.** The corrected layer overshoots receiver pairs (teammates +6.1c against −0.5c, opponents +3.8c against +0.5c), misses running back rushing yards x own touchdown (+1.0c against +6.5c), and has the wrong sign on two teammate touchdown scorers (+1.1c against −0.5c). W166.2 never measured receiver x receiver, so this is new, not a contradiction of it. Its own report notes the quarterback x receiver rho overshoot (0.48), seen here too. The likely cause is the shared team passing factor and the total loading on receiving yards; that was not tested by switching them off. The layer is wired to no pricer, so no live price is affected.

## Coverage of the 1,606 same-game parlays (status only)
| | NFL | NBA | NHL | all |
|---|---|---|---|---|
| priced (two legs, accepted) | 76 | 47 | 0 | 123 |
| unproven (three or four legs, all pairs accepted) | 19 | 15 | 0 | 34 |
| refused: a pair is refused or untested | 959 | 300 | 0 | 1,259 |
| refused: a leg does not parse, or is a period leg | 83 | 35 | 5 | 123 |
| refused: hockey (GG-2155) | 0 | 0 | 67 | 67 |

PROT parlays in these counts are marked approximate. Pairs with a measured, held-out link in a pricer: 0 before, 12 now. Pair instances in parlays of two to four legs: accepted 1,095, refused 971, not among the twenty 2,475, no key 234. The largest blocker is the refused touchdown pair across teams (458 instances).

## What the buyer pays (description; no result was read)
1,320 same-game parlays (1,028 plain, 292 PROT), after dropping 48 where the taker sold and 48 where a leg had no quote. Paid price against the product of Kalshi's own leg mids, and against ours where we price it. Gap is in cents before fee; 90% interval.

| group | n | paid | fair | paid − fair | fee | median paid+fee / fair |
|---|---|---|---|---|---|---|
| all, against product | 1,028 | 21.84 | 20.47 | +1.36 [+1.16, +1.57] | 0.97 | 1.055 |
| priced by us, against ours | 108 | 18.98 | 19.13 | −0.14 [−0.38, +0.06] | 0.88 | 0.993 |
| same 108, against product | 108 | 18.98 | 17.87 | +1.11 [+0.76, +1.47] | 0.88 | 1.102 |
| PROT (approximate), against product | 292 | | | +1.97 [+1.67, +2.31] | | 1.11 |
| PROT, against ours | 37 | | | +0.21 [−0.16, +0.56] | | |

| against product | NFL | NBA |
|---|---|---|
| all | +1.45 [+1.28, +1.68] (n=752) | +1.12 [+0.49, +1.61] (n=276) |
| against ours, where priced | +0.02 [−0.19, +0.25] (n=62) | −0.36 (n=46) |
| 2 / 3 / 4 legs, gap | 1.08 / 1.61 / 1.75 | 1.23 / 1.05 / 1.00 |

By type, gap against the product: two touchdown scorers −0.05 (n=66), three +0.64, four −0.09; touchdown x moneyline +1.8 (against ours +0.63, n=16); NBA assists x rebounds +0.88 (against ours −0.72, n=24); moneyline x total +0.54; spread x total +0.30. A buyer of two touchdown scorers pays about the product; the extra there is the fee.

## The 11 unbuilt parlay cells: none is ready (none has a logged row)
| cells | what each lacks |
|---|---|
| `nba_same_game_combo` T1, T2 (T3 is shadow) | the writer covers 0-180 minutes; widening it fails the disk gate (GG-2049) |
| `nfl_same_game_combo` T1, T2, T3 | the combo shadow cron is not installed (task `nfl_combo_shadow_install`, needs approval by name). This wave adds a price for accepted two-leg pairs, but the runner is paused, needs a draws store and needs `PM_POG_PAIR_PRICE=on` |
| `multigame_combo` T1, T2, T3 | the price is the product (NBA totals on one night have a small measured correction); needs a runner or log and a pre-registration |
| `cross_category_combo` T1, T2, T3 | legs outside sport have no price source at all |

## Deviations from the SPEC and the block
- The SPEC says game bootstrap for the link error; `fit.py` computes a game-clustered sandwich error. The judged intervals are by game.
- Three and four legs return `unproven` instead of a price.
- PROT parlays were done (the block made them optional). A filter bug also pulled hockey quotes; they are not used.

## Not verified
- The runner was never run live or on the box. It still needs a draws store to write a row, and no row with `pair_price` exists.
- PROT prices are approximate, and PROT legs do not reach the runner (`legs.py` does not parse them and was not edited).
- Leg prices are mids or one-minute candles, not asks anyone could fill. Overpayment is against mids.
- The draws are on a proxy board, not live `board_v3`.
- The pooled figure over accepted pairs is optimistic, since the pairs were selected on it; the all-twenty figure is the unselected one.
- Leg types outside the twenty pairs, period legs and hockey are not measured.
