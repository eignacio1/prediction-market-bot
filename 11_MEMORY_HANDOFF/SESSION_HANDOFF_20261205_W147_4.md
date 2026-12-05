# W147.4 — props order rows carry size_for (D6 layer 6, NBA props)
Last reviewed: 2026-12-05. PURPOSE: DEPTH (D6 wired, NBA props). PR #733 (draft until `test` is green).

**What changed (one file of code):** `decision_trees/props_arm_orders.py`. Every eligible prop row (after the kept-leaf check, before any later skip) carries
the empty-book `size_for` (`row_sizing.row_decision`); an order that reaches sizing carries the order-book decision (`size_for`, `context: props_order_book`,
`size_for_would_cut`, `size_for_cut_applied`). Caps size_for sees = the props book's own PREREG s3 caps (51 event / 408 day, arm budget = day cap), so no new cap.
Placed stake = flat $1, Kelly 0. Skip reasons unchanged. coverage.order_evidence credits layer 6 from these rows (test added).

**Proof, orders unchanged:** replay of 1,500 synthetic prop rows (scratchpad replay.py, old = origin/main module, new = this branch, switch OFF): outcomes,
reasons, stakes, sides, prices and submit calls identical (741 orders each).

**Cluster cut (item 2):** size_for's same-game cluster cap WOULD cut a prop stake to 0 when the same market and side is already open (e.g. a T2 order
then a T3 order on one ticker the same day, or two leaves on one row). Shipped behind `PROPS_SIZE_FOR_CUTS` (default OFF; a demo cap change is the operator's);
OFF it only logs `size_for_would_cut`. Synthetic replay with the switch ON: 741 -> 300 orders (overstated: the synthetic mix repeats tickers heavily).

**Not verified:** (1) the real frequency of would-cut on the box log (read `size_for_would_cut` in logs/props_arm_orders/orders.jsonl after deploy);
(2) D6 wired before/after: d6_read needs the box and 147.1 merged; run it after deploy, expected effect is layer 6 for the props cells whose rows are logged;
(3) deploy_truth_read after merge; (4) CI `guard` (gaps-by-arm index) is red on main too, not from this change.
