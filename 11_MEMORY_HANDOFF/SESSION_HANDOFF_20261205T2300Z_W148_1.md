# Session Handoff — 2026-12-05T23:00Z (W148.1)

<!-- session-meta
task_id: W148.1
tier: STANDARD
timestamp: 2026-12-05T23:00:00Z
commit: see PR #739
one_line_summary: W148.1: earned-leaf taker demo orders (cross to the far touch) built OFF behind PM_EARNED_LEAF_TAKER; refuses before Look 2; ab_read drops them; no live order placed
gg_touched: GG-2060, GG-2061, GG-2062 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1/E2 on the earned leaf (the order path now exists; E1 stays 0 until the window turns it on after Look 2)
gap_delta: none yet (built OFF; no fill)
pattern_sweep: placement tag drop checked in ab_read.look_3_cut + read_ab (the two A/B consumers); grep of src/ scripts/ for other readers of `placement` that pool orders: only join.model_records (GG-2060, Look 2 closure, not edited)
surface_delta: 0 (one new module, no cron, no service, no box task)
-->

**Trigger:** block complete. Draft PR #739. Merge on green, then `deploy_truth_read`.

## The switch line
`PM_EARNED_LEAF_TAKER` (ORDER switch, default OFF, commented in `deploy/demo_fill.env`, not in `LOGGING_KEYS`). In code it refuses before **2026-12-08T10:00Z** even when ON. **ON alone still places nothing:** the NFL per-leaf withholding (`is_nfl_per_leaf`) returns before the taker's call and has no switch (GG-2062). The 12-08 flip is: leaf-scope the lift (one line) + uncomment the switch + deploy.

## Needs your decision / flags for Earl
- **The 20 s order lifetime** is my build parameter; the PREREG is silent. It is the crossed-order lifetime `placement_v2` derived, and the one W144.3's branch already uses. Alternative: 60 s (today's). Said in `12_EXPLORATORY/earned_leaf/TAKER_W148_1.md`.
- **The lift is not leaf-scoped as D3 reads** (GG-2062): lifting the withholding for all NFL per-leaf leaves puts resting orders on every other NFL leaf. The PREREG s8 option 2 (this leaf only) needs one line; the window's call.
- Read beside this: archive CLV for the leaf is -0.53c at the ask and +0.01c at the mid (W147.3). The taker pays that half-spread by design; the +0.075 is a settlement number, not closing-line movement.

## Proofs
- **Replay (switch OFF):** `tests/fixtures/w148_1_replay.py`, 40 rows (32 NBA/NHL + 8 NFL: the leaf favouring NO and YES, a neighbour leaf, the leaf with a FADE arm, a non-per-leaf NFL row, the leaf id on an NBA row, a wide book). Golden recorded under an `origin/main` export of `src/` (the old code, verified it had no `earned_leaf_taker`), both with the withholding as shipped and lifted. With the switch unset / off / dry / "1" / "true" / "ON please", every order field, submit call and cancel is byte-identical (14 parametrised cases). ON with the withholding in force is also identical.
- **ON, lifted, after Look 2:** exactly 4 of 40 rows change (the leaf's RIDE rows); price = far touch both sides (NO: `price_yes` = yes_bid, YES: yes_ask), lifetime 20 s, stake equal to today's, no `ab_arm`/`T_switch`, `closing_line` key names carry the shadow row's values. Every other submit call byte-identical. With the placement-branch A/B ON, the other orders' A/B fields are unchanged and taker orders are in no half.
- **Exclusion:** `ab_read.look_3_cut` drops `placement == "earned_leaf_taker"` BEFORE the no-T_switch early return, and `read_ab` skips them before counting; with T_switch None and set, the kept records and every other info key are identical to a run without them; with no taker orders no key is added.
- **Skip counts by reason (GG-1935):** `earned_leaf_taker.skip_counts` over the order log. On the fixture: withheld 4 (`hypothesis closed (EXP-W110.5 ...)`); lifted with one event capped: `demo_book_event_cap` 1, placed 3, placed_taker 3. **No live numbers: no live order exists.**
- **Look 2 import check:** `exec_fills_export` closure contains `arm_orders.py` by import only (Look 2 reads logs; it never calls `act`); my diff there is one import and the body of `act`. It does NOT contain `ab_read.py` or `placement/join.py` (I did not edit join). Neighbouring suites pass (`test_w145_2` Look 2 byte-identity included).

## NOT verified
- **No live order is placed here.** The crossed order's fill, the fee charged, and the depth at the touch are unmeasured; `submit_order` with a far-touch `mid_price` is the same path W144.3's `branch_cross` uses and has not been exercised live either.
- That `demo_fill_policy.decide`'s mid-gap rule (`DEMO_FILL_MAX_MID_GAP` 0.05) lets a leaf row through at its real books (the replay mocks `decide`; the real one returns `yes_bid`/`yes_ask` in `meta`, checked by reading it). `arm_funnel_read` is where that shows once the lift lands.
- CI result (draft PR); GG ids 2059-2061 were free on `origin/main` at 22:40Z, re-check the uniqueness script at merge since W148.3 / W148.5 are live.
