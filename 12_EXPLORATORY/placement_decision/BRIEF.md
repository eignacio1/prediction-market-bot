# Placement decision brief for Look 2 (H-EXEC-4, Tue 2026-12-08 10:00Z) — W141.5

**Last reviewed:** 2026-12-04. Read-only analysis; nothing was switched. Demo only, Kelly 0, no capital (Hard Rule 2).
Data: `data/placement_brief_read_20261204.json` (box read 2026-12-04T07:21Z, 5,257 demo arm orders placed 2026-11-20T20:00Z to 12-04T06:17Z = 1.92 weeks,
the H-EXEC-4 forward window). Code: `scripts/placement_brief_read.py` (box task `placement_brief_read`, re-runnable at Look 2). Calendar: `placement_calendar.py`.

## For Earl, in plain English

**Recommendation: do not switch placement on now, and do not switch it on at Look 2 as it is built. Revisit after Look 2 only if the two fixes below are made.**

Placement here means one thing: for the "fade" arms (FADE, MODEL_FADE) the rule pays the far side of the spread to get filled instead of waiting at our price.
It would do what it promises on volume. It loses money doing it.

1. **Waiting at our price does not fill because nobody trades there.** In 309 of 320 sampled unfilled NBA orders (97%) there was no trade at all in the 60 seconds the order was alive.
   Paying 1 tick more would have met a trade in 4 of 222 eligible orders, 2 ticks in 1 of 117. So "improve by 1-2 cents" buys almost no fills. Only crossing the spread buys fills.
2. **Crossing buys fills that lose.** The rule would have crossed 1,804 NBA orders in the window; 992 of them did not fill today and could have been taken. Those extra fills settle at
   **-8.6c per contract** (90% interval -13.7c to -3.5c, 62 games). Fills per week would rise from about 148 to 665 and games with a fill from 24 to 35 a week (NBA), and every added fill is a loser on
   average. Against the closing price a crossed order starts 1.4c behind (interval 1.2c to 1.6c); a fill at our price starts 2.0c ahead.
3. **The earliest date a leaf earns its first arm does not move.** Applying W137.1's method at the higher games rate gives 2027-02 for a +10c leaf only if crossing costs nothing.
   Charging the measured 3.4c difference between a touch fill and a crossed fill, a +10c leaf lands at 2027-05, the same as today's 2027-05. A +5c leaf never gets there.

**What to do instead.** (a) Keep resting at the touch. (b) The MODEL_FADE orders are where the loss is (NBA MODEL_FADE 6-24 h: 598 orders, -10.7c, 45 games). That is a routing result for those leaves
(the model's edge claim does not survive the spread), not a placement result. (c) One pocket points the other way, NBA MODEL_FADE 2-6 h, +12.7c over 53 orders but only 7 games; one of ~25 cells,
no multiplicity correction. Candidate for a pre-registered test, not evidence.

**Two things must be fixed before any switch, whatever the numbers say:**
- **No A/B exists in the code.** H-EXEC-5's prereg says assignment by game (hash parity). `PM_PLACEMENT_BRANCH=on` is a global switch (`arm_orders.py`, the `pb.is_on` block): no parity, no control arm.
  Switching it on would give no concurrent comparison, only before/after.
- **It changes every order's lifetime**, not just the crossed ones: `branch()` returns a price and a 20 s lifetime for `rest` too, so RIDE and MOMENTUM orders also get 20 s.
  MOMENTUM is 167 of the 299 forward fills in H-EXEC-4 and is the one arm that nets well resting (+15.1c per fill, 33 games).

## How Look 2 stays clean if it is ever switched

H-EXEC-4 judges fills after 2026-11-20T20Z by the order's own fill, all arms. A switch changes that population three ways: crossed orders become taker fills at a different price and fee,
the 20 s lifetime applies to everyone, and 43% of NBA FADE and 100% of NBA MODEL_FADE orders are rule-flagged to cross (400 of 928 FADE; 1,404 of 1,404 MODEL_FADE).
Keep it clean by: (1) a cutoff `T_switch` written to the switch request; H-EXEC-4's population stays "orders placed before `T_switch`" for Look 2 and later looks, with no re-cut of fills already read;
(2) orders from `T_switch` carry `placement = branch_cross | branch_rest` already (arm_orders sets it), so they are a separate H-EXEC-5 population, never pooled into H-EXEC-4;
(3) the game-parity assignment (fix 1) so half the games keep resting and the comparison is concurrent. (1) and (2) need no new code beyond the switch task; (3) does.
Switching before 12-08 10:00Z would change the data Look 2 reads (the look needs a clean 12-08 cut), which is the other reason to wait.

## Tables (window 2026-11-20T20Z to 12-04, 1.92 weeks; net per contract after the fee, 90% interval clustered by game, `n orders / games`)

Each order counts once. "Cross, unfilled" = settled net if every order that did not fill had instead crossed to the far touch (taker fee), orders whose far-touch size at submit
covered the contracts asked only (the rest are counted in the JSON as `not_crossable`). `+1c / +2c if filled` has no fill guarantee (see distance table).

### Rollups
| Book | Placed | Filled | Fill % | Today net / fill | Cross, unfilled | +1c if filled | +2c if filled | vs close: touch fill / cross |
|---|---|---|---|---|---|---|---|---|
| All | 5,257 | 299 | 5.7 | +0.075 [+0.002, +0.149] n299/56 | -0.031 [-0.054, -0.008] n2,901/144 | -0.005 [-0.031, +0.022] | -0.022 [-0.054, +0.010] | +0.020 / -0.014 |
| NBA | 4,378 | 283 | 6.5 | +0.081 [+0.004, +0.157] | -0.029 [-0.056, -0.001] | -0.009 [-0.039, +0.021] | -0.033 [-0.070, +0.004] | +0.021 / -0.014 |
| NHL | 879 | 16 | 1.8 | -0.015 [-0.165, +0.135] | -0.042 [-0.075, -0.009] | +0.027 [-0.014, +0.069] | +0.036 [-0.016, +0.087] | +0.010 / -0.012 |
| NBA edge arms (FADE + MODEL_FADE) | 2,332 | 93 | 4.0 | -0.039 [-0.159, +0.081] | -0.074 [-0.119, -0.030] | -0.060 [-0.100, -0.021] | -0.079 [-0.123, -0.035] | +0.010 / -0.014 |

NFL: fewer than 15 orders in the window (per-leaf withholding, decision D3), not tabled. NHL edge arms: the rule crosses none (model edge never clears spread + fee).

### Per sport x arm: today vs the H-EXEC-5 rule
Fills and games are per week. Rule = today's fills plus rule-flagged orders that did not fill and whose far touch covers the size. Only FADE and MODEL_FADE can cross.
| Sport | Arm | Placed | Fills today /wk | Games with fill today /wk | Rule-flagged (crossable) | Extra fills if crossed | Net per extra fill | Fills under rule /wk | Games under rule /wk |
|---|---|---|---|---|---|---|---|---|---|
| NBA | FADE | 928 | 22.9 | 12.0 | 400 (171) | 150 | -0.070 [-0.177, +0.037] n150/32 | 101.1 | 19.3 |
| NBA | MODEL_FADE | 1,404 | 25.5 | 6.8 | 1,404 (890) | 842 | -0.089 [-0.144, -0.035] n842/60 | 464.5 | 31.8 |
| NBA | MOMENTUM | 1,131 | 87.1 | 17.2 | 0 | 0 | rests (today +0.151 [+0.049, +0.254]) | 87.1 | 17.2 |
| NBA | RIDE | 915 | 12.0 | 4.2 | 0 | 0 | rests (today +0.050 [-0.126, +0.225]) | 12.0 | 4.2 |
| NHL | FADE | 81 | 0.0 | 0.0 | 0 | 0 | - | 0.0 | 0.0 |
| NHL | MODEL_FADE | 166 | 0.5 | 0.5 | 0 | 0 | - | 0.5 | 0.5 |
| NHL | MOMENTUM | 66 | 2.6 | 2.1 | 0 | 0 | - | 2.6 | 2.1 |
| NHL | RIDE | 566 | 5.2 | 3.6 | 0 | 0 | - | 5.2 | 3.6 |

Crossing also costs the orders that would have filled anyway: 69 rule-flagged orders filled at the touch today; crossing them instead costs -2.3c each ([-2.8c, -1.8c], 18 games).

### Per sport x arm x hours to start (cells with 15 or more orders; `Cross, unfilled` and rule columns for the two arms the rule can cross; others rest)
| Sport | Arm | Hours | Placed | Fills | Today net / fill | Cross, unfilled (n/games) | +1c if filled | +2c if filled | Rule: extra fills, net per fill |
|---|---|---|---|---|---|---|---|---|---|
| NBA | FADE | 0-2 | 218 | 31 | +0.031 [-0.148, +0.210] | +0.006 [-0.076, +0.088] 110/22 | +0.054 [-0.064, +0.173] | +0.205 (n4) | 66: +0.010 [-0.115, +0.135] |
| NBA | FADE | 2-6 | 357 | 7 | -0.145 [-0.509, +0.218] | -0.103 [-0.168, -0.039] 110/20 | -0.026 [-0.134, +0.083] | -0.049 [-0.161, +0.064] | 44: -0.119 [-0.271, +0.033] |
| NBA | FADE | 6-24 | 353 | 6 | -0.030 [-0.395, +0.334] | -0.012 [-0.074, +0.049] 109/19 | +0.022 [-0.049, +0.094] | +0.070 [-0.043, +0.184] | 40: -0.149 [-0.287, -0.010] |
| NBA | MODEL_FADE | 0-2 | 322 | 38 | -0.039 [-0.243, +0.166] | -0.088 [-0.216, +0.040] 179/26 | -0.101 [-0.198, -0.004] | +0.024 [-0.100, +0.148] | 179: -0.088 [-0.216, +0.040] |
| NBA | MODEL_FADE | 2-6 | 95 | 3 | -0.457 (n3, 1 game) | +0.127 [+0.009, +0.245] 53/7 | +0.168 [-0.008, +0.344] | +0.115 [-0.082, +0.311] | 53: +0.127 [+0.009, +0.245] |
| NBA | MODEL_FADE | 6-24 | 958 | 8 | -0.070 [-0.529, +0.390] | -0.107 [-0.171, -0.044] 598/45 | -0.095 [-0.144, -0.045] | -0.114 [-0.164, -0.064] | 598: -0.107 [-0.171, -0.044] |
| NBA | MODEL_FADE | 24+ | 29 | 0 | - | -0.150 [-0.343, +0.043] 12/4 | -0.065 | -0.075 | 12: -0.150 [-0.343, +0.043] |
| NBA | MOMENTUM | 0-2 | 242 | 44 | -0.025 [-0.178, +0.129] | +0.011 [-0.070, +0.092] 113/29 | +0.018 | -0.055 | rests |
| NBA | MOMENTUM | 2-6 | 378 | 78 | +0.154 [+0.009, +0.300] | +0.058 [-0.033, +0.149] 174/24 | +0.104 [-0.000, +0.207] | +0.183 [+0.025, +0.341] | rests |
| NBA | MOMENTUM | 6-24 | 511 | 45 | +0.318 [+0.123, +0.513] | +0.031 [-0.073, +0.136] 256/26 | +0.078 | +0.027 | rests |
| NBA | RIDE | 0-2 | 160 | 13 | +0.151 [-0.025, +0.328] | -0.058 [-0.151, +0.035] 103/18 | -0.040 | -0.133 | rests |
| NBA | RIDE | 2-6 | 181 | 8 | +0.045 [-0.178, +0.268] | +0.070 [+0.025, +0.116] 111/21 | +0.078 [+0.034, +0.122] | +0.073 [+0.021, +0.125] | rests |
| NBA | RIDE | 6-24 | 523 | 2 | -0.592 (n2, 1 game) | -0.024 [-0.060, +0.012] 355/28 | -0.009 | -0.024 | rests |
| NHL | RIDE | 6-24 | 276 | 10 | -0.108 [-0.397, +0.181] | -0.019 [-0.097, +0.060] 152/45 | -0.033 | +0.085 (n2) | rests |

Smaller cells, the NHL cells with no fills, and the closing-markout column per cell are in the JSON (`tables`). A one-sided pocket in a table this size is expected by chance; none is claimed.
The positive cells that matter (NBA RIDE 2-6 h cross +7.0c, MOMENTUM resting) are arms the rule never crosses.

### How far unfilled orders rested from the price that traded (sampled, up to 80 per sport x arm, public trades in the 60 s life)
| Sport | Arm | Unfilled at/inside touch | Sampled | No trade in the life | A trade at or through our limit (not filled) | Nearest trade within 1 / 2 / 3 ticks | +1 tick eligible, trade at or below | +2 ticks eligible, trade at or below |
|---|---|---|---|---|---|---|---|---|
| NBA | FADE | 884 | 80 | 80 | 0 | 0 / 0 / 0 | 0 of 40 | 0 of 9 |
| NBA | MODEL_FADE | 1,355 | 80 | 78 | 1 | 2 / 2 / 2 | 1 of 67 | 0 of 47 |
| NBA | MOMENTUM | 964 | 80 | 74 | 4 | 4 / 6 / 6 | 1 of 56 | 1 of 23 |
| NBA | RIDE | 892 | 80 | 77 | 3 | 3 / 3 / 3 | 2 of 59 | 0 of 38 |
| NHL | FADE | 81 | 80 | 77 | 0 | 3 / 3 / 3 | 0 of 5 | 0 of 0 |
| NHL | MODEL_FADE | 165 | 80 | 57 | 15 | 23 / 23 / 23 | 0 of 40 | 0 of 36 |
| NHL | MOMENTUM | 61 | 61 | 54 | 3 | 7 / 7 / 7 | 0 of 8 | 0 of 0 |
| NHL | RIDE | 556 | 80 | 74 | 1 | 6 / 6 / 6 | 0 of 43 | 0 of 35 |

Reading: the trades that exist print at the touch or one tick away; nothing prints 2-3 ticks inside our limit, so improving by 1-2 cents has nothing to meet. NHL MODEL_FADE is the exception
(15 of 80 had a trade at or through the limit and still did not fill: the queue ahead absorbed it, a different cause from NBA).

### The calendar (`placement_calendar.py`, W137.1's functions unchanged; dates from 2026-12-02; NBA game-cell leaves holding 1/2, 1/4, 1/8 of the family's games)
R = games with a fill per week. Today 8.24 (H-EXEC-2). Rule 19.5 = 8.24 x (33.36 / 14.07), the NBA edge-arm games-with-a-fill ratio in this read.
| True net | Share | Today (8.24/wk), pooled | Rule, same net (19.5/wk), pooled | Rule, net cut 3.4c (19.5/wk), pooled |
|---|---|---|---|---|
| +0.10 | 1/2, 1/4, 1/8 | 2027-05-05 .. 05-12 | 2027-02-03 .. 02-10 | 2027-05-05 .. 05-12 |
| +0.05 | 1/2, 1/4, 1/8 | 2028-09-20 .. 10-18 | 2027-09-08 .. 09-22 | never (0.016 true net) |
Judged alone (not pooled) the +0.10 leaves go 2027-08 / 2028-04 / never today, 2027-03 / 2027-07 / 2028-02 at 19.5/wk with no cost, and 2027-08 / 2028-05 / never with the cost.

## What I did not verify
- **No crossed order was ever placed.** Every crossing number is a counterfactual from settled outcomes. A crossed order is assumed to fill at the far touch when the far-touch size logged at submit covered the contracts
  asked (1,061 of 1,804 rule-flagged); the other 743 are left out, not imputed. Demo book depth and fill behavior are not the real venue's.
- Fees: the exact schedule taker fee (maker fee is 0 on these series) for counterfactuals; the fee actually charged for real fills.
- The rule was re-applied from the shadow row (`p_yes`, book at run time, `horizon_hours_to_start`) for all orders; it matched the logged `placement_branch` on all 1,672 orders where both exist (12-01 onward), not tested before that.
- Trade-distance sample is 80 per sport x arm, evenly spaced, from the unauthenticated public trades endpoint (621 calls, 0 failed); it does not cover all hours buckets separately. NHL is thin.
- Close = last two-sided price-archive quote at or before the start, at most 45 min old (5,223 of 5,257 orders have one). H-EXEC-4's own close is 60 s before close from candles; markout.close there is still null (LOOK_1), so these are not the same measure.
- Intervals: 90%, game-clustered, no multiplicity correction across ~25 cells; each order weighted equally per contract (not stake-weighted). The window is 1.9 weeks; the games/week figures scale from it.
- Caps (25 / event, 2,500 / day) were not re-applied to the extra crossed orders; per-order stake is the logged flat demo stake.
- "Games" are date-coded game keys. My NBA FADE games with a fill per week (12.0) is not H-EXEC-2's 8.24 (different window and definition); I used the ratio, not my level.
- The calendar's net cut of 3.4c is read off the closing-price comparison (touch fill +2.0c, cross -1.4c), not off settlements; settlements give the -8.6c above for the rule's own orders.
