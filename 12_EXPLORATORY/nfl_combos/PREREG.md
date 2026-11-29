# COMBO arm pre-registration — NFL same-game combos (W133.4, EXP-NFLCOMBO-001)

**Last reviewed:** 2026-11-29. Committed **before any NFL combo row exists and before any NFL combo outcome is read**. Measures: BREADTH **B4**
(parlay families logging 1 -> 2 once installed; 0 added by this PR, the writer is NOT installed) and DEPTH **D3** (+1 challenger pre-registered).
Same pot-of-gold arm as the NBA pre-registration (`12_EXPLORATORY/pot_of_gold/COMBO_PREREG.md`, which this mirrors where it applies). Pricer:
`src/prediction_market_bot/nfl_engine/combo_price.py`. Writer: `scripts/nfl_combo_shadow.py` (`PM_NFL_COMBO_SHADOW`, default off). Install:
the named box task `nfl_combo_shadow_install`, **not run**, operator approval by name after the box is GREEN.

## What the engine draws, and what it does not
One joint distribution per game: board v2's (home margin, total) pmf, anchored to the game's nflverse pre-game spread and total lines. A combo
is priced by **exact enumeration** over that support (no Monte Carlo, `mc_se` 0): the sum of probability where every leg holds, a NO leg negated.
Dependence is whatever the board carries; `p_product_of_legs` and `lift` are logged beside it.
Priced leg types: moneyline, spread, game total, team total, win-margin bucket. Everything else is logged `unpriced: <reason>` and counted:
player yards / receptions / TDs / attempts / completions / interceptions, first TD, first-half and first-quarter markets, precise totals, the
`...PROT` player-prop variants. A combo with any unpriced leg has `engine_p` null and is **never scored**; `p_priced_subset` (an upper bound on the
combo) is logged for the coverage count only.
Strike convention: ticker N means value >= N (verified on live markets 2026-11-29). Moneyline ties pay neither side here; the Kalshi tie rule is
unverified, so every ML-leg row carries the flag `ml_tie_rule_unverified` and is excluded from the scored rows until it is resolved.

## What a row is
One row per (combo market, run) for a game kicking off in 0-24 h: `engine_p`, `p_priced_subset`, `p_product_of_legs`, `lift`, `ess`, legs
priced / unpriced with reasons, the quote showing (`yes_bid`, `yes_ask`, or none), `fee_at_ask_default` (taker 0.07 p(1-p) to the centi-cent,
combo multiplier **unverified**), `edge_yes_after_fee`, `edge_no_after_fee`, `arm`, `minutes_to_tip`. Unquoted combos are logged at a 5% hash
sample. Settlement is read later from the market `result`. The writer reports each run's `kalshi_combos_seen`, `pages`, `truncated`
(true = the paged list was cut at the page cap; coverage is then partial and says so) and its own memory.

## Scored rows (frozen filter)
`engine_p` not null · no flags · an ask or bid showing · the market settled. One row per combo per window: nearest **T-120 min** (105-135) and
nearest **T-30 min** (20-40). Forward rows only; no archive row is back-scored.

## Arms and net after costs (per contract, $1 payout)
- **pot_of_gold:** YES ask <= 0.15 and `engine_p >= ask + fee + 0.03`. Net = 1[yes] - ask - fee. (The longshot class of fade_yes.)
- **fade_yes:** same rule with ask > 0.15.
- **fade_no:** buy NO at 1 - bid when `engine_p <= bid - fee - 0.03` (standing bid needed). Net = 1[no] - (1 - bid) - fee.
- **ride:** buy YES at the ask whenever one shows, no model; the baseline every leaf's fade must beat. Net as fade_yes.
- **no_bet:** 0.
No fill is assumed beyond the shown size; this shadow measures no fills (execution evidence needs demo orders, a separate step). The tree
that picks the arm is this flat rule until a tested split exists; the leaf arm is judged per leaf, below.

## Leaves (fixed grid, no tuning)
legs {2-3, 4+} x has a team-side leg (ml / spread / team total) {yes, no} x window {T-120, T-30} = 8 leaves. Per leaf the arm with the best held-out
net after costs wins; "does not beat the market" is a routing result (the leaf rides or no-bets), not a stop. No cell, market or arm closes: a
losing look closes only that test ("hypothesis closed, parked for R&D").

## Judged n (variance-derived)
Per-contract net sd ~ sqrt(p(1-p)) ~ 0.4 at p ~ 0.2. Separating a mean net of +0.05 from 0 at 95%: n = (1.96 x 0.4 / 0.05)^2 ~ 246, so
**judged n = 250 scored rows per leaf from at least 40 distinct games** (combos in one game share an outcome; the interval is cluster-robust
by game and the look reports the game count). The first 40% of game-days are description-only; the verdict reads the remaining 60%. No score is
read below judged n.

## Can it be reached this season? No — and the numbers
Measured 2026-11-29 on the live list (full counts in the W133.4 handoff): of 400,000 open combos paged (list not exhausted), 5,138 are NFL
same-game; **62 were fully priced (1.5%)**, because ~95% carry a player-prop leg the engine does not draw; 5 of the 4,024 in-schedule combos
showed a bid or ask. At ~16 games a week and ~6 weeks left (regular season ends Sun 2027-01-10), the quoted, fully priced scored rows
available are a handful, nowhere near 250 per leaf. **This season produces a coverage measurement (how many combos are priced, how often a
price shows), not a verdict.** The first look with a chance of judged n is **after Week 10 of the 2027 season (Tue 2027-11-16)**, and only if
the quoted-and-priced share rises; if it stays near 0.1% of combos the look reports quote availability only, as the NBA one did.

## Activation proposal (operator, not this PR)
Approve `nfl_combo_shadow_install` by name once the box is GREEN. Surface delta on install: +1 cron (every 2 h at :23 on Sun/Mon/Thu/Sat; ~400
public Kalshi list pages a run, ~250 MB peak RSS measured locally); memory and page count are in the run line. Nothing else changes.
