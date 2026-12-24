# W176.6 result: one permit per demo order

Spec and expert sheet: `SPEC.md`. Switch `PM_ORDER_PERMIT`: off (default) | log | on. Nothing was run on the box; no settled result was read.

## What it does on day one
- **No leaf is PROVEN** (W173.7, W174.1: 0 pass). Every permit is MEASURING(test) or NONE.
- **The per-game limit changes no arm order today.** LEAF-MAP-FWD covers every routed arm order and is exempt, so frozen tests keep all their
  orders. The limit (5.00 USD of worst-1% loss per game) bites only on streams with no exempting test: engine arm (cron paused), ride (MLB idle),
  scorer rest (not wired, cron paused). The block expected the cap to be what changes a night; as built it is not.
- Open choice for the window or Earl: take `cap_exempt` off LEAF-MAP-FWD. It scores shadow rows, not orders, so its test data would not change.
  H-EXEC-4 reads demo fills and is frozen; a capped arm order would be a fill it never sees. Not done. The box replay prints both.

## Order paths
| Path (`submit_order`) | Caps of its own | Test file | Kill switch | Permit |
|---|---|---|---|---|
| `decision_trees/arm_orders.py` (also submits the earned NFL leaf; `earned_leaf_taker` only plans) | demo book per event / day (`ARM_BOOK_CAPS`, base 5 / 50), cash pre-check | test_arm_orders, gg1942, w133 | `shadow` + client | wired |
| `decision_trees/props_arm_orders.py` | event 51, day 408, $1 | test_w130_2 | `shadow` + client | wired |
| `decision_trees/props_shape_orders.py` (cron paused) | event 139, day 3616, $1 | test_w167_2 | `shadow` + client | wired |
| `decision_trees/engine_arm_orders.py` (cron paused) | event 54, day 2320, $1 | **none found by file name** | `shadow` + client | wired |
| `decision_trees/ride_orders.py` | event 500, day 150, copied from real-money constants (GG-2008) | test_ride_orders | `ride_board` + client | wired |
| `decision_trees/scorer_rest_orders.py` (cron paused; 176.5's) | event 25, day 400, $1 | test_w175_4 | `shadow` + client | entry only; call below |
| `c5_execution/shadow_flat_stake.py` | cash pre-check only | **none found by file name** | `shadow` + client | **ungated**, GG-2171 |
| `c5_execution/paper_trader.py` (paper runners) | its own C4 path | test_paper_trader | its `kill_band` + client | **ungated**, GG-2171 |
| `scripts/w65_2_cancel_canary.py` | one 1c contract, then cancel | none | client | none: a hand-run venue check, not a bet |

- "Test file" is by file name in `tests/`; other tests may exercise a path. `kalshi_client.py:487` is a docstring example, not a path.
- **GG-2008:** the ride board has no test entry, so under `on` only a PROVEN ride order goes. Its log rows carry no leaf, so none can be: **ride
  places nothing under `on`**. Under off / log its copied caps stand and GG-2008 stays open.
- MLB fees in `ride_cells.toml` overstate the cost; MLB is idle and they were not used.

## Calls still to make (not my files)
`scorer_rest_orders.py`, after the dry-mode return and before the INTENT row and submit:

    send, why = opm.check("scorer_rest", {**base, "ticker": ticker, "side": "yes", "price_yes": price, "stake_usd": STAKE_USD}, now)
    if not send: skip with reason "permit_none:" + why

No test names that stream, so under `on` it places nothing until one is added to `order_permit_tests.toml` with a budget.
`shadow_flat_stake.maybe_place` needs the same call before its submit, with stream `"shadow_flat_stake"` added to `order_permit.STREAMS`, and a
named test if it is to keep ordering. It carries the ADR-0072 placement test's orders, so that test needs its own entry first.

## Props in the exposure model
`slate_exposure.py` now prices player props with the measured links (same player across stats, teammate, player with team total, passer with
receiver). An unmeasured pair is fully linked in the direction that makes the loss worse. An unlisted stat stays unmodelled and counted.

## Box task (TO RUN, after merge, outside 16Z-04Z)
`order_permit_replay_read`: commit `04_EXECUTION/BOX_TASKS/requests/<UTC>_order_permit_replay_read.toml` with `task = "order_permit_replay_read"`.
Read-only. Last 7 days: orders by stream / permit / test, reasons an order would be withheld, each night's orders and worst 1% before and after,
once as committed and once with LEAF-MAP-FWD under the limit. No fill, settlement or outcome field.

## What to switch first
`PM_ORDER_PERMIT=log` in the demo override, after the replay reads clean. Do not set `on` before the replay, the scorer-rest call and a ruling on the
two ungated paths.

## Not verified
- Nothing on the box: the replay, log sizes, memory, and time per order. `check` re-reads every order log for each order; under log / on that cost
  grows with the logs and was not measured on the 1 GB box.
- The replay was proven only on one constructed row per stream in that stream's log format. It reads accepted orders only and decides with no
  evidence file.
- Open legs include resting orders that were cancelled or never filled, and games already over still match by their own game code only. This errs
  toward withholding.
- The 5.00 limit is not measured against any outcome. Two end dates in the budgets file were set by this block and have no committed source:
  EXP-NBAPROPS-002 2027-04-30 and LEAF-MAP-FWD 2027-02-15 (a review date). The window should confirm both.
- Test game budgets count from wiring, so they undercount games already used; the end date governs.
- Whether the paper runners place orders today.
- Two tests outside this block's files changed by one line: `test_ride_orders.py` (its fixture answered "on" to every switch) and
  `test_slate_exposure.py` (its unmodelled example is now a stat that is still unmodelled).

Also edited, not owned: `scripts/job_memory_fit.py` gained two unsized rows, `switch:PM_ORDER_PERMIT` and `switch:PM_SCORER_REST` (the second appears because regenerating the inventory picked up a switch already on main). Neither was measured for memory.
