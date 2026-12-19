# SESSION HANDOFF — W163.3 — 2026-12-18

<!-- session-meta
task_id: W163.3
tier: STANDARD
timestamp: 2026-12-18T19:30:00Z
commit: see PR
one_line_summary: W163.3: DEMO_BOOK_CROSSING=edge (built OFF, golden-tested), demo_cross_read box key, PREREG draft gets taker / resting as population labels
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1-E3 (a taker population can now exist next to the resting one; none measured yet)
gap_delta: E1 none measured; step 1 book-state numbers NOT read this session (box ssh is confirm-gated; the key is queued for the window)
pattern_sweep: callers of pol.decide: arm_orders (wired), props_arm_orders, shadow_flat_stake, paper_trader (NOT wired; they see no change: crossing_on() is read only inside arm_orders.act)
surface_delta: +1 read-only box key (demo_cross_read), +1 order switch (DEMO_BOOK_CROSSING, absent = OFF); no cron, no service
-->

## What was built
- **Switch `DEMO_BOOK_CROSSING`, only the exact value `edge` turns it on, and only while `DEMO_BOOK_PRICING=demo_book` is also on.** Absent / anything else = OFF.
- **Rule** (`demo_fill_policy.crossing_plan`, pure; wired in `arm_orders.act` after the earned-leaf taker, before the placement policy / A/B): cross at the far touch of the DEMO book, 20 s lifetime, when ALL of: book is the demo book and two-sided
  (never cross a one-sided book); far-touch size is known and > 0; arm is FADE or MODEL_FADE; `own_p - far_touch_price - taker_fee > 0`, strict (= edge over mid - half-spread - fee > 0). Else it rests exactly as today.
  RIDE / MOMENTUM / POT_OF_GOLD rest: they enter on tree state and have no model edge to pay a spread with (same doctrine as `placement_branch`).
- **Order rows when ON:** `placement = demo_cross` for a crossed order, `demo_placement = taker | resting` (earned-leaf taker counts as taker), plus `demo_cross_reason / net / edge_vs_mid / half_spread / taker_fee / far_touch_size`. No `ab_arm` / `T_switch`.
  When OFF: no new key anywhere.
- **Golden:** `tests/test_w163_3_demo_crossing.py` replays the 40-row W148.1 slate with the switch absent / `on` / `EDGE` / `cross` / crossing-without-pricing and compares to the golden recorded under pre-change code: byte-identical (both withholding states).
  ON: only edge-arm rows with net > 0 change; every other call and every size equals the switch-off run. Threshold ties, one-sided, empty and unknown far size, both sides covered. 128 tests across the neighbouring suites pass.
  Two files in `tests/` fail to COLLECT on this laptop's Python 3.9 (`tomllib`); unrelated, CI runs 3.11+.

## Step 1 and 3: the numbers
- **Measured (from the 12-18 funnel read, box 17:25Z, night 12-17, one night):** 308 orders, 5 filled (1.6%), 3 of 5 fill rows takers, 370 skipped `demo_book_empty`. Night 12-18 so far: 133 orders, 53 empty, 0 fills.
- **NOT measured yet: demo touch spread / size, distance of our price from the touch.** They need the box order log and I cannot ssh from here. Queued: `04_EXECUTION/BOX_TASKS/requests/20261218T190000Z_demo_cross_read.toml`, key `demo_cross_read`
  (outside 16Z-04Z). It prints per arm family: spread ticks, own / far touch size buckets, our price's distance from our own touch, the BREAKEVEN edge (half-spread + exact taker fee), crossable share at assumed edges 0.02 / 0.05 / 0.10,
  fully-fillable share (far size >= contracts wanted), resting fills per order, and the DERIVED E1 per week. Order rows do not carry the model probability, so the crossing share is a grid over an assumed edge, not a forecast.
  Cross-check available later: once the switch is ON, `demo_cross_net` is logged per order.
- **Derived from night 1 only (labelled so):** ~5 fills a night over all arms is ~35 a week; the PREREG draft needs 310 fills per arm family. Even if all four families were equal that is ~9 a week each, ~35 weeks. Unless the box read shows a large crossable
  share among FADE / MODEL_FADE with real far-touch size, **the projection does not reach n this season, and the answer routes demo execution measurement elsewhere** (the draft's own scenario table already read r 0.5, f 5% as 15 to 21 weeks). Do not read this as the
  branch's result: it is one night of resting orders.
- Prior evidence not re-derived: no arm and placement clears zero after costs yet (FADE crossing +16.6c on 20 games, interval spans 0). Crossing is a measurement route, not a claimed edge.

## PREREG draft (not frozen) — edited, marked as `1b`
`12_EXPLORATORY/demo_pricing/PREREG_DRAFT_DEMO_BOOK_EXEC_1.md` section 1b: judged populations are (arm family x placement), never pooled; `T_cross` = first row with `demo_placement`; E3 only for resting; taker E2 is a test of the model's edge after the taker fee,
which the branch selects on. For Earl to accept or reject before any freeze.

## The flip (Earl, demo only, Kelly 0). Do NOT flip before the box read above is in and 1b is accepted.
Add this one line to `deploy/demo_fill.env` (needs `DEMO_BOOK_PRICING=demo_book`, already there), then deploy:
`DEMO_BOOK_CROSSING=edge`
Undo: delete the line. A flip starts the `taker` population at `T_cross`; the resting stream (and H-EXEC-4's overlap) continues for non-crossed orders.

## Not done / flags
- **STRETCH not done:** `props_arm_orders.py` shares `decide()`, but its rows carry no `p_yes` edge for the crossing test, it is outside this block's owned files, and its arms have no pre-registered edge to pay a fee with. It sees no change.
- Judgment call: edge = the arm's own model edge over the mid (as `placement_branch` does), so tree-state arms never cross. MOMENTUM had the best resting fill rate (10.7% pre-flip); it is untouched.
- The existing `PM_PLACEMENT_BRANCH` A/B also crosses edge arms but needs a recorded look and a T_switch; the new switch is independent, and a crossed order skips that A/B (tagged `demo_cross`, like the earned-leaf taker). If both are ON, this one takes the order.
- CI / merge: Hard Rule 17, not waited on.
