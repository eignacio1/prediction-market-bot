<!-- session-meta
task_id: W147.4
tier: STANDARD
timestamp: 2026-12-05T22:15:00Z
commit: 6b27630
one_line_summary: W147.4: NBA prop order rows now carry the size_for record (D6 layer 6); stake unchanged (flat $1 demo, Kelly 0); cluster cut logged, applied only behind PROPS_SIZE_FOR_CUTS (OFF); PR #733 awaiting merge decision
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D6 NBA props, layer 6 (wired count)
gap_delta: none measured yet - needs box deploy, 147.1 merged, then d6_read
pattern_sweep: n/a (no defect fixed)
surface_delta: none (no new cron/service/workflow; one new default-OFF switch PROPS_SIZE_FOR_CUTS)
-->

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

## Strategic Decisions This Session
| Decision | Detail |
|---|---|
| Cluster cut ships OFF | size_for's same-game cut is logged, never applied unless PROPS_SIZE_FOR_CUTS=on; a demo cap change is the operator's. |

**One thing pending:** operator answer - merge PR #733 with CI `guard` red (gaps-by-arm index; also red on main), or fix it first. `test` passed. Not merged; follow-up T-NNN: merge #733, deploy_truth_read, d6_read, read `size_for_would_cut` on the box.
**Resume:** `cd PM-worktrees/20261205T213112Z-w147-4-props-size-for && gh pr view 733`
