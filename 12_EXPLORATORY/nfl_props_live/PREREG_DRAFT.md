# H-PROPS-NFL-ARM-1 (DRAFT, W175.1, 2026-12-23): which arm, if any, pays on NFL player props

**Status: DRAFT.** Not frozen, not registered. The window freezes it (or not) and adds it to HYPOTHESIS_DOCTRINE. No outcome has been read
for it. It changes nothing in H-PROPS-SHAPE-1, which is frozen.

## Question (one per arm, pooled over anytime TD, receiving yards, receptions, rushing yards)
Is the arm's mean net result per $1 contract, after taker fees at the logged price, above zero?

| Arm | Row's `candidate_arms` key | Price paid |
|---|---|---|
| ride (buy the side above 50c) | `ride` | ask of that side |
| fade (buy the other side) | `fade` | ask of that side |
| model side (buy the side the shape price favours over the mid) | `model` | ask of that side |

`rest` (a resting bid on the model side) is logged and **not tested**: a row holds no quote path, so a fill cannot be shown.

## Rows, unit, score
- One row per contract: the logged row in the latest band reached (T3, else T2, else T1) with that candidate priced. Unbanded rows are excluded.
- Result: value paid for the side (the settled value, so a did-not-play contract counts at what it paid) minus price minus fee
  (`quant/money.py`), in dollars per contract. A contract with no settlement value is counted and reported, not scored.
- Unit: the **game**. Mean and interval by `quant/inference.cluster_bootstrap`, one-sided, alpha 0.05 / 3 = 0.0167.
- Reported beside each arm, never deciding it: by stat, by band, players missed by name, void and did-not-play counts.

## Sample and date
`games_needed(sd 0.5, rows_per_game 100, icc 0.10, effect 0.04, alpha 0.0167, power 0.80)` = **150 games**. The ICC of 0.10 is an
assumption carried from the H-PROPS-SHAPE-1 draft, not measured on these rows. At 2c the same inputs need 601 games; at icc 0.05 and 4c, 82.
- About 45 games are left in the 2026 season (weeks 17, 18, playoffs), so **this season cannot answer it**.
- One look, on **2027-11-15**, once 150 games are logged; if fewer are logged it moves to 2028-02-15. No score is read before it.
- T3 has no scheduled runner for NFL kickoffs today (see RESULT_W175_1), so T3 rows are expected to be zero.

## Modal outcome (stated before any row)
All three arms fail: ride and fade lose about half the spread plus fee, and the model side loses more on TD, where the engine's price was worse
than the mid on 133 held-out 2025 games (log loss +0.0305, 95% 0.0060 to 0.0535). A failed arm closes this hypothesis only (parked for R&D).

## A pass means
The arm becomes a candidate for a demo order test under its own frozen pre-registration. No order, stake or Kelly value changes here.
