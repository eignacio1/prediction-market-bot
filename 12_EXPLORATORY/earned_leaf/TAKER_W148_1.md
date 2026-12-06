# The earned leaf's taker orders: what was built, and its one build parameter (W148.1)

**Written:** 2026-12-05. **Last reviewed:** 2026-12-05. **Status:** BUILT, OFF. Implements placement B of `PREREG_QUALIFICATION_DRAFT_W146_1.md` (accepted, SW-10 D12). Kelly 0. Demo only. No real capital (Hard Rule 2). Amends no ADR and no pre-registration.

## What it does
For the leaf `NFL|NFL_SPREAD|T3|4|down`, arm RIDE, on NFL only, when `PM_EARNED_LEAF_TAKER` reads exactly `on`:
- **Price:** the side's best ask at order time, the far touch (YES at `yes_ask`; NO at `1 - yes_bid`, i.e. `price_yes = yes_bid`), from the book `demo_fill_policy.decide` already read for this order. A book that is not two-sided and strictly inside (0, 1) is a logged skip (`earned_leaf_taker_book_unusable`).
- **Size:** `arm_orders.sized_stake`, unchanged (PREREG s4 "No new size"; no cap invented). Orders still pass `book_caps`, `cap_reason`, `cash_skip_reason`, the exposure and position gates BEFORE the taker is consulted.
- **Lifetime:** `placement_v2.LIFETIME_S` = **20 s**.
- **Tag:** `placement = "earned_leaf_taker"`, no `ab_arm` / `T_switch`. The A/B reader drops it by that tag.

## The build parameter the PREREG is silent on: the 20 s lifetime
The PREREG fixes the price (the far touch) and the size (today's) and says nothing about how long a crossed order may rest. A crossed order at the ask either fills at once or the touch moved. 20 s is the lifetime `placement_v2` derived for crossed orders (W133.2) and the one W144.3's branch already schedules for them; the alternative, today's 60 s, would leave an order that no longer sits at the touch resting for a minute. **Flagged for Earl in the handoff**: it is a parameter of the test (a longer lifetime could fill at a worse touch and lower the net), not a change to the PREREG's win rule.

## What stands between the switch and an order
1. In code the taker refuses before **2026-12-08T10:00Z** (H-EXEC-4 Look 2 read) even when ON. The row then takes today's path; the order carries `earned_leaf_taker_refused`.
2. The NFL per-leaf withholding (`arm_orders.is_nfl_per_leaf`) returns BEFORE the taker's call. It has no switch: **ON alone places nothing**. SW-10 D3's lift is a code change (GG-2061).
3. `ARM_ORDERS=on`, the demo host, the kill switch, the listing, size, caps, cash and placement-policy gates.

## What each order row carries
`closing_line`'s key names, with the SHADOW row's values (`market_ticker`, `ts_utc`, `mid`, `yes_bid`, `yes_ask`, `start_time_utc`), so `quant.closing_line` can score it; plus `far_touch_price_yes`, `far_touch_paid` (own-side frame), `taker_book_yes_bid/ask` (the book at order time), `taker_lifetime_s`, `taker_fee_est` (evidence only; the fee actually charged comes from the fill).
**CLV-at-fill needs the fill price joined in** (`fill_join` records, by order_id). `earned_leaf_taker.clv_at_fill` does that join as a pure function (small, tested on fixtures); no reader calls it yet (GG-2060).

## Turning it on (the window's, not a session's)
After Look 2 is read (12-08 10:00Z): leaf-scope the withholding lift (GG-2061), uncomment `PM_EARNED_LEAF_TAKER=on` in `deploy/demo_fill.env`, deploy, `deploy_truth_read`, then `arm_funnel_read` for skips by reason. Turn off = comment the line.
