# Decay watch, closing-line value and capacity for the first earned leaf: pre-registration (W146.1 / B-185, B-186)

**Frozen:** 2026-12-05, committed before the first box run of `earned_leaf_read`. **Last reviewed:** 2026-12-05.
**Leaf:** `L|NFL|NFL_SPREAD|T3|4|down`, arm RIDE. NFL spread strikes in band T3 whose favoured side is 80c or more, taken after the YES mid fell 0.5c or more since the ticker's previous shadow row. In practice almost always: buy NO on a strike whose YES is 20c or less, after the favourite firmed.
**The look it watches:** LEAF-MAP-FWD first look, read 2026-12-05T08:50Z (`12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json`): RIDE +0.0750 per contract, 90% game-clustered [+0.0448, +0.1041], p 0.0005, 39 games, 116 rows, BH-rejected at q 0.10 among 110. **That look is frozen and is never re-scored here.** Its PREREG (`LEAF_MAP_FORWARD_PREREGISTRATION_2026-11-12.md`, frozen 2026-11-12T00:25Z, committed 00:33:51Z) says an earned leaf "keeps its arm and is a candidate for a stake proposal (needs its own pre-registration, ADR-0076 gates)". The qualification draft is a separate file (`PREREG_QUALIFICATION_DRAFT_W146_1.md`).
**Serves:** PROOF P1/P3 (an earned leaf now has a watch, a next look and its modal outcome) and EXECUTION (what the leaf can take). Nothing here places an order, sizes a bet or moves Kelly (0).

## What is watched
Paper rows, not fills (GG-527). Population: shadow rows of NFL spread markets with `start_time_utc` at or after the LEAF-MAP-FWD freeze (2026-11-12T00:25Z, the time its PREREG fixed; the commit landed 8 minutes later and no NFL game started between), settled, deduped as `quant/retro_route.dedupe` (one row per ticker and run from an uncrossed two-sided quote), `move` as `retro_route.add_moves`, placed in the leaf by `retro_route.leaf_key`. RIDE's net per contract after the exact taker fee is `retro_route.side_net` on the favoured side (`arm_nets["RIDE"]`).
- **Baseline** = the leaf's games that started before the look's read time (2026-12-05T08:50Z). It is the look's population. The run reports whether the baseline reproduces the recorded 39 games / 116 rows / +0.0750 and says so either way; **the recorded look stands whatever it says.** The baseline's only other use is the pooled per-game variance that moderates the increments.
- **Increments** = games that start at or after the read time, so no look game is ever inside one.

## 1. The mirrored e-process (B-185)
`decision_trees/evidence/sequential.py` gathers evidence that a net is **above** 0. A watch that only asks that question can never alarm on a fall, so it is run on the mirror: feed it `y' = delta - y`. Under H0 (net >= delta) the mirrored process is a non-negative supermartingale started at 1, so `P(E ever >= 10) <= 0.10` (Ville) however many looks are taken and whenever we stop.
- **Increments:** NFL slate weeks (Wednesday 12:00Z to Wednesday 12:00Z, anchor 2026-12-02T12:00Z), cut by game start. A week with fewer than **5** games carries into the next; a trailing short increment is pending and scores nothing (`sequential.py` and `pipeline.Config.min_inc_games`).
- **Increment value:** the row-pooled mean of RIDE net; variance = game-clustered, **moderated** toward the baseline's pooled variance with 10 prior degrees of freedom (`model.Cluster.var_moderated`, the router v2 default). Moderation matters here: the leaf is win-heavy with rare large losses (about -0.88 on an 88c buy), and an increment with no loss would otherwise have variance 0.
- **Prior (fixed now, from the look entry only):** on `theta' = delta - net`, N(0, sigma^2) truncated to theta' > 0, `sigma = max(look mean - delta, se_look)`, `se_look = (hi90 - lo90) / (2 x 1.6449) = 0.01803`. "A fall to delta is one sigma." No later row touches it. The prior changes power, never validity.
- **Two watches, one alpha each (0.10), because each triggers a different action:**

| Watch | delta | sigma | Alarm means | What happens on an alarm |
|---|---|---|---|---|
| ZERO | 0 | 0.0750 | the leaf's RIDE net is shown below 0 after costs: the edge has reversed | the stop rule in the qualification draft; the window tells Earl the same day; no order is placed for the leaf until he says |
| LOWER_BOUND | +0.0448 | 0.0302 | net is shown below the level the capacity band's low end uses | capacity and the stake draft are re-derived from the post-look games; reported, nothing stops |

- **Alarm:** the running E reaches 10 at any increment. The claim stands once made.
- **No alarm is not confirmation.** The reading line says "not shown to have faded". It is never "confirmed".
- **Power, stated before the data** (`earned_leaf.power`, computed from the look's own interval, deterministic what-if, 10 games a week, 12 weeks): ZERO alarms only on a full reversal (true net -0.075, week 2); it does **not** alarm on a fall to 0 or -0.03 inside the season. LOWER_BOUND alarms on a true net of 0 at week 5 and on -0.03 at week 2; it does not alarm while the true net stays at or above +0.02. The watch is a smoke alarm for a collapse, not an instrument that measures decay. The regular season ends 2027-01-10 (`scripts/proof_calendar.py`), about 5 more weeks.
- **When it does not apply:** the normal approximation is weak for win-heavy increments of 5 to 10 games; a loss inside one increment moves its mean by about 0.09 to 0.18. The moderated variance is the guard, and a test pins that all-win and one-loss increments both have a usable variance. A run reports each increment's mean and standard error so the reader sees it.

## 2. Closing-line value (descriptive, never an alarm)
For each leaf row with a later pre-start row on the same ticker: the RIDE side's closing mid (the ticker's last shadow row; NO side = 1 - mid) minus the taker price paid (`clv_ask`) and minus the side's mid at entry (`clv_mid`). The last shadow row is as late as the runner's last poll before kickoff, not the exact close; a leaf row that is its ticker's last row scores nothing and is counted. Reported for the baseline and for the post-look games separately, with the 90% game-clustered interval (seed 111, as the look) and the share of rows above 0. It is the fastest early sign because it needs no settlement. It triggers nothing.

## 3. Capacity (B-186; D8 / D10: a band, from the lower bound to the mean)
`$/week = games_per_week x positions_per_game x contracts_per_position x net_per_contract`, at the **far touch** (taker: YES bought at the ask uses the ask size; NO bought at 1 - bid uses the YES bid size), from the books logged on the leaf's own rows (`book_yes_bid_size`, `book_yes_ask_size`).
- games_per_week: games with at least one leaf row over the span from the first to the last such start, span at least one week. Positions: one per ticker (the position gate), at its first leaf row. contracts_per_position: the far-touch size on that row, median with p25 as the careful number. weeks_remaining: now to 2027-01-10. net_per_contract: **lower bound +0.0448 to mean +0.0750**, from the look, a taker paper number.
- Limits, printed with the result: touch size only (ticks behind the touch are not in shadow rows and cost a worse price); paper at the taker price, while RIDE rests and never crosses today (`placement_branch.py`), so resting fills a fraction of this and is adversely selected; regular season only; same-game positions are one exposure and portfolio risk is not modelled (B-184).
- It is not a stake and not a forecast: no Kelly, no dollars at risk; it says how much this leaf could take at its measured net.

## Pre-registered expectation (modal outcome, stated before the data)
No alarm from either watch through the end of the regular season. The post-look games add about 10 per week to the leaf; the leaf's net is not expected to fall to 0. CLV is expected to be positive at the ask on the baseline and smaller after it. The capacity band is expected to span a low three-figure to low four-figure dollar amount a week at the touch. If any of these is wrong, it is reported as it is.

## Out of scope
Orders, sizes, switches, Kelly, the frozen look, any other leaf (the 3 others with an interval above 0 were not BH-rejected: correlated support, not independent confirmation), NHL and NBA.
