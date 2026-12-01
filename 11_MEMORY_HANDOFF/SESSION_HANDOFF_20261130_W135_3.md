# W135.3 handoff: placement branch in the decision tree

**Measure moved:** EXECUTION E1/E2 and DEPTH D6 layer 7 (logged challenger only; nothing placed differently). surface_delta: +1 module, 0 live components.

## Branch rule (`decision_trees/placement_branch.py`)
- **cross**: arm in {FADE, MODEL_FADE}, `placement_v2.rule_for` allows it, and edge_vs_mid > taker_fee + half_spread. Identical to `placement_v2.cross_net >= 0` because cross_net = own_p - own_ask - fee = (own_p - own_mid) - half_spread - fee. Fee = `money.fee_rate(series, own_ask, "taker")` = M x 0.07 x P(1-P), `quant/kalshi_fees.json` (PDF 2026-07-07, web 2026-10-27). RIDE/MOMENTUM/POT_OF_GOLD never cross (no model edge to pay a spread with).
- **skip**: book not two-sided/inside (0,1), or a measured `no_place` rule (>= 20 games + reason) in `config/placement_rules.json`. That file is empty, so only the bad-book skip is live today.
- **rest**: otherwise, own-side touch (today's price). All BOOK_RULES offsets are 0 (test enforces).
- Lifetime 20 s is logged; applied only when the branch is on.

## Logged field
`router.placement_branch` on every routed row (`shadow_route.route_row`), flag on or off: option, price_yes, lifetime_s, reason, cross_net, edge_vs_mid, half_spread, taker_fee, arm, side, family. None for NO_BET/unrouted; `{"option":"error"}` if it ever fails (never raises).

## Flag-off proof
`tests/test_w135_3_placement_branch.py::test_flag_off_orders_identical_to_unset_and_to_on_without_look`: fixed fixture; submit kwargs, order row and schedule_cancel args identical for unset, `off`, and `on` without LOOK_1; no `placement_branch` key in the order row. Targeted suite (404 tests touching router/arm_orders/doctrine) passes.

## Switch-on needs
1. H-EXEC-4 first look recorded (`12_EXPLORATORY/edge_location/exec_fills/LOOK_1.md`, due 12-01 10:00Z; does not exist yet). 2. Operator's named approval of `PM_PLACEMENT_BRANCH=on`. 3. A box task to set it. Prereg: `12_EXPLORATORY/exec_placement/PREREG_W135_3_EXTENSION.md` (H-EXEC-5's own PREREG is frozen, untouched).

## NOT verified
- Full test suite (this Python 3.9 lacks `tomllib`; `test_silent_arms_coverage.py` cannot import, pre-existing). Only the targeted 404-test subset ran.
- The on-path against a real book/fills (mocked only).
- Measured rules naming `cross`/`rest_inside` are ignored by the branch; only `no_place` is honoured.
- RUNTIME_REGISTRY/CI checks, DECISION_LOG entry and session-claim close not done.
