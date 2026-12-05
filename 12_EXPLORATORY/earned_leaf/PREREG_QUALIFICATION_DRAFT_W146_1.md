# Qualification pre-registration for the first earned leaf's demo fills: DRAFT for Earl (W146.1 / ADR-0076 s.2)

**Status: ACCEPTED 2026-12-05 10:07 PT (operator: "also yes put the demo orders on the leaf"; DECISION_LOG SW-10 D12), placement B (the taker variant this file recommends) unless Earl says otherwise. In force from SW-10 D3's lift of NFL withholding after H-EXEC-4 Look 2 (Tue 12-08), once the taker variant is built (backlog B-195). Accepting it switched nothing by itself.** (Was: DRAFT.) Kelly stays 0. No real capital (Hard Rule 2). Amends no ADR (Hard Rule 3).
**Written:** 2026-12-05. **Last reviewed:** 2026-12-05. **Leaf:** `L|NFL|NFL_SPREAD|T3|4|down`, arm RIDE (see `PREREG_DECAY_WATCH_W146_1.md` for the leaf, the look and the watch).
**Evidence it builds on:** LEAF-MAP-FWD first look 2026-12-05T08:50Z: RIDE +0.0750 per contract, 90% game-clustered [+0.0448, +0.1041], p 0.0005, 39 games, 116 rows, BH-rejected. **A taker, paper number.** Its PREREG called an earned leaf "a candidate for a stake proposal (needs its own pre-registration, ADR-0076 gates)". This is that pre-registration's draft.

## 1. What this qualifies, and what it does not
ADR-0076 s.2: a book qualifies when its cell WINS at its pre-registered judged n under ADR-0072; "a paper-only row is calibration evidence, not qualification; only real demo fills count (GG-527)". ADR-0072's verdict unit is per (book, sport). So:
- This tests whether **this leaf's demo fills** reproduce a positive net per filled contract after the fee actually charged. A WIN here is the first leaf-level fill evidence for NFL. **It does not qualify the NFL book**, does not clear G6, does not change any limit, and does not authorize a Kelly above 0 (ADR-0048 ruin check and the limits revision still stand in the way).
- Nothing about any other leaf. The three neighbours with an interval above 0 were not BH-rejected and share games with this one.

## 2. Precondition: the NFL withholding
`arm_orders.is_nfl_per_leaf` withholds every NFL demo order whose route came from the per-leaf map (`NFL_PER_LEAF_REASON`). SW-10 D3 lifts it after H-EXEC-4 Look 2 (Tue 12-08 10:00Z). **That lift is for all NFL per-leaf leaves, not only this one.** This draft's population is only the orders whose router `leaf_id` is `NFL|NFL_SPREAD|T3|4|down`; the other NFL leaves' orders are logged and are not part of this test. A lift for this one leaf alone would be the cleaner shape; it needs a small code change and is Earl's call (decision line, option 2).

## 3. Placement (the choice that needs Earl)
The look's number is a **taker** number: YES at the ask, NO at 1 - the YES bid, plus the taker fee. Today RIDE never crosses (`placement_branch.py`: RIDE, MOMENTUM and POT_OF_GOLD enter on tree state, no model edge to pay a spread with); it rests at its own-side touch under ADR-0072 / H-EXEC-5, and resting orders are adversely selected (the queue's 12-05 read; ADR-0076 s.2 shows fills winning 25.4% against 48.3% for non-fills on MLB T4M-PROJ).
- **A. Rest (the standing path).** Same order the machine places today. Tests what the machine does, not what the look measured: the +0.075 does not transfer to resting fills, and the fill rate may be too low to reach judged n.
- **B. Taker variant (recommended).** For this leaf only, cross to the far touch at order time, the price the look's net assumes. Fills are certain at the touch up to its size (capacity band in the decay-watch result), so judged n is a calendar question and the number tested is the number found. **Cost:** it needs a small build (a leaf-scoped crossing rule and an order tag), then it must be kept out of the W144.3 A/B population: its orders carry `placement = "earned_leaf_taker"` and an `ab_arm` the A/B reader (`ab_read`) and H-EXEC-4 Look 3 exclude, so the placement A/B's control and branch halves stay as pre-registered. Not built in W146.1.

## 4. Unit, size, judged n
- **Unit:** one demo order per ticker (the position gate: one position per market), at the router's decision on a leaf row. Size: today's flat demo stake (ADR-0050 measurement stake / layer 6, `arm_orders.size_for`). No new size, no Kelly.
- **Judged n: 40 games with at least one filled leaf order.** Derivation (`earned_leaf.judged_games`, pinned by a test): sd per game = se_look x sqrt(39) = 0.01803 x 6.245 = 0.1126; n = ((1.6449 + 0.8416) x 0.1126 / 0.0448)^2 = 39.04, rounded up to 40: the games at which the 90% lower bound clears 0 with 80% power if the true net is the look's lower bound (+0.0448). At the look's mean (+0.075) the same formula gives 14.
- **Variance can only raise it.** After the first 15 games with fills, if the realised sd per game exceeds 0.1126 the judged n is the same formula with the realised sd (variance only; **the mean is not read**). The leaf is win-heavy with rare large losses, so the realised sd may well be larger.
- **Reachability, said plainly:** about 10 qualifying games a week and about 5 regular-season weeks left after D3 (season ends 2027-01-10) make 40 games reachable only at the very end, and only if nearly every qualifying game produces a placed order. If it is not reached, the test carries to the 2027 season on the same rule; until n, numbers are descriptive and nobody reads the interval (the ADR-0072 NFL addendum's rule).

## 5. Win rule
Net per **filled** contract = settlement - fill price - fee actually charged, contract-weighted, 90% game-clustered interval (CR1 ratio estimator, `scripts/capacity_read.weighted_cluster_mean`; games = ticker middle segment). At judged n:
- **WINS (leaf):** the lower bound is above 0.
- **FAILS:** the upper bound is below 0: the leaf's RIDE is routed to no bet, "hypothesis closed (EXP-W146.1-QUAL, parked for R&D)". The leaf's closing is a test closing, not a market's.
- **INCONCLUSIVE:** anything else. One more look when the games reach 1.5 x judged n or at the end of the 2027 regular season, whichever first; that look's word is final for this pre-registration.
- Secondary, descriptive, never a verdict: fill price against the shadow row's taker price (slippage); closing-line value of the fills; the win rate of this leaf's fills against the baseline's.

## 6. Stop rules
1. **The ZERO watch alarms** (E >= 10 against net >= 0, `PREREG_DECAY_WATCH_W146_1.md`): orders for this leaf pause the same day and the window tells Earl. Resumption is Earl's decision.
2. **The LOWER_BOUND watch alarms:** no stop; the capacity band and this draft's judged n are re-derived and reported.
3. The system kill switches (per band and system-wide) are independent of this test and always apply.
4. **No dollar cap is invented here.** Every order is one flat demo stake and the position gate allows one per ticker, so the most a game can lose is positions x stake. A cap borrowed from a real-money constant would repeat GG-1935; if Earl wants one, he names the number and its reason.
5. End of season: hold, carry, no early read.

## 7. What was NOT verified (and could change this draft)
- No NFL demo order for this leaf has ever been placed: the withholding has covered it since 11-17. Fill behaviour at the touch, the fee actually charged and the depth that is really there when an order arrives are unmeasured. The capacity band uses shadow-row touch sizes.
- In the fit every row of the leaf was NO-favoured. The decay-watch run prints the side mix of the post-look rows; a YES-favoured row buys YES at the ask and is a different fill path.
- The router's decision for this leaf on a live row (the arm map's `leaf_arm:RIDE` route, position gate, exposure gate, daily day cap) has not been traced for it. A leaf row may be gated before it reaches an order; the funnel (`arm_funnel_read`) is where that is measured once D3 lifts.
- Same-game correlation of positions (several tickers per game) is not modelled (B-184).

## 8. Needs your decision (the same line is in the queue)
> **DRAFT 12-05, your call (W146.1):** the first earned leaf's demo-fill qualification. (1) Placement: **taker variant for this leaf only (recommended)**, or leave RIDE resting. (2) Lift the NFL withholding for **this leaf only (recommended)**, or for all NFL per-leaf leaves as D3 reads today. Accepting changes nothing by itself: the build (a leaf-scoped crossing rule, an order tag the placement A/B excludes) is its own block, Kelly stays 0, and it qualifies a leaf, not the NFL book or G6.
