# W171.2 — long combos: is the markup real once the legs are priced? (EXPLORATORY, 2026-12-22)

**Verdict: the written kill rule does not fire, so the forward test is drafted (`PREREG_DRAFT_COMBO_SELL_1.md`). Recommendation: PARK it;
do not freeze.** The rule survives on one cell, own-game strict: 7 trades, none of which paid out. The other quote rule kills both groups,
and at this pull depth the forward test cannot read.

Sign convention: cents per contract, positive = the SELLER of YES gained. [ ] = night-clustered 90% interval (45 nights, seed 171).
`w171_2_score.py` → `w171_2_result.json`. Nothing was quoted, ordered or sent.

## 0. The input sample was missing payouts
W169.1 dropped combos that settled `scalar` (a fraction: typically every leg hit and one player leg settled at 0.86 or 0.95). The seller
pays those. 130 were recovered from the same 220 trade windows (`w171_2_scalar.py`; 32 more were in-game and stay out; all 13,877 sample
tickers were found again).

| 8+ legs, contract-weighted gain before fee | as published | with scalar |
|---|---|---|
| all | +0.34 [0.13, 0.52] | +0.28 [0.07, 0.46], n 6,423 |
| 2+ games, some legs share a game | +0.42 [0.31, 0.52] | +0.32 [0.21, 0.44], n 3,989 |
| every leg its own game | +0.17 [-0.40, 0.61] | unchanged, n 1,415 |
| 5-7 legs | -2.97 [-7.3, 0.11] | -3.09 [-7.4, -0.03], n 3,198 |

In dollars, 8+ legs: premium $69,666 → $70,246; payouts $39,189 → **$45,269** (+15.5%). The first three "as published" point values
reproduce the window's (`volume_read_sw12.py`, which uses its own seed). No own-game 8+ combo settled scalar.

## 1. Set and quotes
All 1,415 own-game + 600 of 3,937 shared-game (seed 171), 8+ legs. The 52 scalar shared-game combos enter at weight 600/3,937.
Two quote rules, both fixed before any quote was read: **strict (primary)** needs a leg candle after the first minute of the 10-minute
window; **carried** also takes the standing quote. A candle appears only when something changes, so strict drops unchanged quotes, not
dead ones: it keeps 1,100 of 1,415 own-game and only 97 shared-game (weighted set). Drops: strict own 314 missing + 1 wide, shared 500 + 55;
carried own 5 wide, shared 1 + 138 (raw counts).

## 2. Markup = traded price minus the product of leg mids
| group, legs | carried: n, weighted mean, median | strict: n, weighted mean, median |
|---|---|---|
| own, all | 1,410, 0.081 [0.062, 0.104], 0.074 | 1,100, 0.077 [0.056, 0.105], 0.070 |
| own 8-9 | 502, 0.097, 0.129 | 415, 0.102, 0.131 |
| own 10-11 | 420, 0.081, 0.069 | 342, 0.078, 0.064 |
| own 12+ | 488, 0.076, 0.052 | 343, 0.068, 0.043 |
| shared, all | 513, 0.162 [0.106, 0.222], 0.297 | 97, 0.226 [0.154, 0.355], 0.385 |
| shared 8-9 | 89, 0.325, 0.557 | 35, 0.405, 0.408 |
| shared 10-11 | 69, 0.175, 0.375 | 21, 0.091, 0.217 |
| shared 12+ | 355, 0.140, 0.256 | 41, 0.229, 0.385 |

The markup over the leg product is under a tenth of a cent on own-game combos. A 1c margin is above what most of them traded at.

## 3. The correlation story (shared-game, weighted)
| | carried | strict |
|---|---|---|
| price − realised | +0.34 [0.06, 0.56] | +0.59 [0.18, 1.13] |
| realised − P | -0.18 [-0.42, 0.13] | -0.37 [-0.81, 0.03] |
| realised − J (P re-priced with pair lift) | -0.29 [-0.54, 0.01] | -0.50 [-0.98, -0.09] |
| price − J | 0.05 [0.00, 0.09] | 0.09 [0.04, 0.17] |

- Own-game, carried: price − realised +0.17 [-0.38, 0.59]; realised − P -0.08 [-0.50, 0.46].
- Pair lifts from leg mids, common pair types: about 1.04 to 1.10. From results alone they are 1.09 to 1.21 and overshoot the outcomes
  badly (price − J turns negative), because they do not control for the line. All-pairs multiplication overshoots further.
- **Reading:** traded price sits about where P times the measured lift puts it, so correlation is already in the price. The seller's
  gain is realised falling short of the lifted value. Realised is not visibly above P, but its interval still contains the lift
  (about +0.1), so the sample cannot separate "legs do not help each other" from "they help as much as priced".
  **The hypothesis "sellers overcharge for same-game correlation" is neither established nor refuted.** Lift does not explain price −
  realised: it widens it.
- Single legs: hit rate minus mid +0.67 [-0.04, 1.33], so P may be slightly low.

## 4. Winner's curse: seller asks P + margin, filled only if ask ≤ traded price
Net after the maker fee (series `KXMVE`, multiplier 2 on 0.0175), 1 contract per combo. "Not won" is what the same ask would have earned on
the trades he did not get.

| 1c margin | won: n, net | not won: n, net | won − not won |
|---|---|---|---|
| own, strict | 7, **+6.57 [3.64, 10.45]** | 1,093, +0.77 [-1.04, 2.29] | +5.8 |
| shared, strict | 24, -1.22 [-13.1, 9.2] | 73, -0.69 [-4.3, 2.1] | -0.5 |
| own, carried | 20, -8.51 [-24.8, 9.7] | 1,390, +0.99 [-0.51, 2.21] | -9.5 |
| shared, carried | 125, -2.82 [-8.1, 1.8] | 388, +0.88 [-0.02, 1.68] | -3.7 |

- 0.25c and 0.5c, trades won, carried: own +0.60 and -1.05, shared -2.07 and -1.98; every interval spans 0.
- Contract-weighted, 1c won: own strict +3.2 [1.7, 9.6], own carried -2.2 [-13, 3.6], shared carried -2.1 [-8.8, 2.7].
- Three of four rows are shaped like adverse selection (won worse than not won); intervals are wide.
- **The surviving cell is an artefact of a small count.** 7 asks averaging 6.8c, none paid: seeing zero is likely even at a fair price
  (about 2 in 3), and a bootstrap of seven wins cannot draw a loss.
- Taker-side-yes trades only (a cut not asked for): same signs.

## 5. The night, 1c seller, 1 contract per combo
| | carried | strict |
|---|---|---|
| trades won / nights | 145 / 39 | 31 / 17 |
| nights lost | 14 (36%) | 3 (18%) |
| total | -$4.73 | +$0.21 |
| collateral per $ earned | none earned ($113.8 posted) | $119 ($24.8 posted) |
| worst night | 11-15: -$2.70, 11 trades, 4 losers | 11-09: -$0.87, 2 trades, 1 loser |
| one shared leg's share of the worst night's gross loss | `KXNFLGAME-26NOV15BUFNYJ-BUF yes`, 2 losers, 56% | the one loser (a Doncic threes leg) |

Scalar combos count at their sampling weight in the dollar figures and at full count in the trade counts.

## 6. Verdict
Rule: KILL if the lower bound of net after fee on trades won is ≤ 0 in both groups. Primary read (strict, 1c): own +3.64, shared -13.1 →
**does not fire**. Sensitivity read (carried): -24.8 and -8.1 → would fire. The draft is written as the block says, and its own power
arithmetic is the reason to park it.

## Trade-window depth and the re-pull proof
W169.1 took one page (the latest 1,000 trades) per window, so each "5-minute window" is its last few seconds. Re-pulling 11-07
14:55-15:00Z in full today: 60 calls, 59,323 trades, 12,668 combo prints, all 22 sample rows of that window found, not truncated. Past
windows can be re-pulled at a look; no recorder is needed.

## Sportsbooks (10-minute search)
Books price the legs and then apply a correlation adjustment; positively correlated legs pay less
(https://www.caesars.com/sportsbook-and-casino/nc/betting-guide/same-game-parlay). Gaussian-copula pricing is the textbook form
(https://arxiv.org/pdf/2611.10152, which also cites a parlay hold near 19% from Whelan 2026: secondhand, not checked). No book publishes
its loading.

## METHODS
- M6 (dependence, overround): pair lift shrunk to 1 (K=20, types with 50+ pairs), leave the combo's night out, disjoint pairs. Checked:
  no multiplication of same-game leg probabilities taken as fair; no intervals omitted; maker margin not read as takeable mispricing.
- M3 (adverse selection): fill decided by trade prints only (ask ≤ traded price), won and not-won scored side by side. Checked: these are
  paper fills from prints, not execution evidence; queue position and whether an RFQ would have gone to us are unknown.
- M4 (post-hoc cuts, few clusters): nights resampled whole. Family: 2 groups × 3 margins × 2 quote rules = 12 cells on the won trades,
  and exactly 1 has a lower bound above 0.
- Departures: pair lift from leg mids on the priced combos (the block said from the 13,877 settled legs; that version is reported and
  rejected); two quote rules; scalar combos added after the first scoring (`--no-scalar` gives the pre-addition numbers; the verdict is
  the same); taker-yes cut.

## Not verified
- Own-game dependence was not tested (same slate, same night).
- That the public `yes_price` of a combo print is what a competing quoter would have had to beat.
- Fee multiplier 2 on combo maker fills against an actual fill. `money.py` returns 0 for full combo tickers (GG-2167), so this script
  passes `KXMVE`.
- The 2 of 12,145 combos whose result disagrees with their legs were left as settled.
- Sports mix, weekday mix and time of day beyond what the sample carries.
