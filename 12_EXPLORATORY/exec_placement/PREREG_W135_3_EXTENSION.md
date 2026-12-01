# EXP-EXECPLACE-001 extension: the placement branch inside the tree (W135.3)

**Last reviewed:** 2026-11-30. **Status:** PRE-REGISTERED before any forward row carries the field. Separate file because `PREREG.md`
(W133.2) is frozen; nothing in it is edited. Demo only, Kelly 0, no real capital (Hard Rule 2).

## What is added
Every routed row's router block now carries `placement_branch` (`decision_trees/placement_branch.py`): option `rest` / `cross` /
`skip`, the YES-frame price it would place at, the 20 s lifetime, and the numbers behind it (`edge_vs_mid`, `half_spread`,
`taker_fee`, `cross_net`). It is logged whether `PM_PLACEMENT_BRANCH` is on or off; logging places nothing.

## Rule (one test, derived)
Cross iff the arm is an edge arm (FADE, MODEL_FADE), the book rule allows it, and `edge_vs_mid > taker_fee + half_spread`. That is
`placement_v2.cross_net >= 0` (own_p - own_ask - fee, own_ask = own_mid + half_spread). Fee = `quant.money.fee_rate(..., "taker")`
= M x 0.07 x P(1-P) (`quant/kalshi_fees.json`; PDF 2026-07-07, web 2026-10-27). Else rest at the own-side touch. Skip only on a
non-two-sided book or a measured `no_place` rule (>= 20 games, written reason; none exists today).

## Scoring (on forward logged rows, no order change needed)
Per (arm x family x side) cell, over rows where the branch said `cross`: counterfactual net = own_outcome - own_ask - taker_fee
per contract, compared with the realised result of what was actually placed (rest at the touch). Reported as descriptive until
a cell reaches the judged n already fixed in `PREREG.md` (fill-rate n 2,108 per arm; net non-inferiority n 15,462 fills per arm).
No score is read below those n. A cell that loses is "hypothesis closed (EXP-id, parked for R&D)", never a cell closed.

## Switch-on (not done by W135.3)
Needs ALL of: the H-EXEC-4 first look recorded (`LOOK_1.md`), the operator's named approval of `PM_PLACEMENT_BRANCH=on`, and the
box task that sets it. Until then orders are placed exactly as before (proved by test on a fixed fixture).

## Not claimed
No fill-rate or P&L improvement is claimed. The branch is a logged challenger; its value is unmeasured.
