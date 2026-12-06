# FLIP_W149_2 — the 12-08 flip as a switch (W149.2, SW-10 D3 / D12 / D13, GG-2063)

**Last reviewed:** 2026-12-06 (W149.2). Nothing is switched by this file or by the commit that adds it. Every switch line ships commented (OFF).

## What changed in code
`arm_orders.act` used to return at `is_nfl_per_leaf` with no way to lift it. It now asks `nfl_per_leaf_withheld(row, router, arm, now)`, which reads one new
order switch, `PM_NFL_PER_LEAF_SCOPE` (override file, else env, like every other arm-order switch):

| value | behaviour |
|---|---|
| unset, `withhold_all`, anything unrecognised | today, byte-identical to the W148.1 golden (fails closed) |
| `earned_leaf` | the withholding is lifted for the earned leaf's RIDE row only, and only while `PM_EARNED_LEAF_TAKER=on`. With the taker off the leaf stays withheld (it can never get a resting order). Every other NFL per-leaf row stays withheld. |
| `lift_all` | D3 as written: every NFL per-leaf row is released. The earned leaf's RIDE row is still taker-only (withheld if the taker is off). |

Before `2026-12-08T10:00Z` (the taker's own `NOT_BEFORE`) every value behaves as `withhold_all`: same reason string, plus a `nfl_per_leaf_scope_refused` field on the skip row.
Order switch, not a logging key (`logging_switches.LOGGING_KEYS` does not list it; a test pins that).

## Which line is in force
Operator D13 (12-06 13:29 PT): **leaf only** → `PM_NFL_PER_LEAF_SCOPE=earned_leaf`. If Earl later answers "all", the line is `lift_all`. If no answer is on file, D3 as decided 12-03 ("withholding off after Look 2") reads as `lift_all`; the later D13 answer overrides it, so use `earned_leaf`.

## Order for the window's 12-08 11:40Z run (no hand edits to code)
1. **Look 2 read** (H-EXEC-4, 10:00Z). Confirm it is recorded before anything below.
2. **Deploy** (ships 148.2 and Wave 149 together). Then `deploy_truth_read`; stop if code on the box ≠ main.
3. **One step, both switches together** in `deploy/demo_fill.env` on the box (uncomment both lines, then the normal restart for the arm-orders service):
   ```
   PM_EARNED_LEAF_TAKER=on
   PM_NFL_PER_LEAF_SCOPE=earned_leaf
   ```
   (`lift_all` replaces the second line only if Earl says "all". The taker line is on in both cases.) Never set the scope without the taker: for the leaf that is a no-op by design, and for `lift_all` it releases other leaves while the leaf stays withheld.
4. **First-order readback** (box task): read the arm-order log for the first `arm_order` row with `placement == "earned_leaf_taker"`; check `leaf_id`, `far_touch_paid` = the side's own ask, `taker_lifetime_s` 20, stake = today's flat demo stake, `ok`. Also confirm zero `arm_order` rows for any other NFL per-leaf leaf (`earned_leaf`) and `skip` rows still carrying the withholding reason for them.
5. **Rollback:** comment both lines (or set the scope line commented, which alone re-withholds everything) and restart the service. Commenting the scope line is sufficient and the fastest; the taker line then reaches no row because the withholding returns first.

## Replay proof (`scripts/w149_2_scope_replay.py`; the W148.1 slate, 7 NFL rows, mock client and book)
Rows: n1/n2/n7/n8 = the earned leaf's RIDE rows; n3 = neighbour leaf; n4 = the leaf id with a FADE arm; n5 = NFL, not per-leaf.

| setting | placed / 7 | taker-tagged | skipped by withholding |
|---|---|---|---|
| unset, taker off | 1 (n5) | 0 | 6 |
| unset, taker on | 1 | 0 | 6 |
| earned_leaf, taker off | 1 | 0 | 6 |
| **earned_leaf, taker on, after cutoff** | **5** | **4** (n1,n2,n7,n8; `placement="earned_leaf_taker"`) | 2 (n3, n4) |
| lift_all, taker off | 3 (n3,n4,n5) | 0 | 4 (the leaf's four) |
| lift_all, taker on, after cutoff | 7 | 4 | 0 |
| earned_leaf, taker on, **before** cutoff | 1 | 0 | 6, each with `nfl_per_leaf_scope_refused` |
| lift_all, taker on, **before** cutoff | 1 | 0 | 6, same |

The taker orders carry no `ab_arm`/`T_switch` and are dropped by `ab_read` (W148.1 test, unchanged and green).

## What enters H-EXEC-4's population (book ARM_ORDERS) from Look 3 (12-15)
Fixture counts, not a forecast: placed NFL orders per setting that are *not* taker-tagged, i.e. what stays in the judged population once D14's exclusion is in code:
`unset` 1 · `earned_leaf` 1 (+4 taker, excluded) · `lift_all` 3 (+4 taker, excluded). So `earned_leaf` adds nothing new to the population; `lift_all` adds the other released per-leaf orders (n3, n4 here).
**D14 (12-06 13:29 PT, accepted): taker orders are out of H-EXEC-4 from Look 3.** The amendment file is on main; the **code** exclusion (`join.py` / `exec_fills`) is B-196, due after Look 2 and before Look 3. Until it lands, taker orders placed from 12-08 would be counted in a Look 3 read. Nothing in `join.py` / `exec_fills` changes here (GG-2061, `cancel_60s` label, after 12-08).

## Not verified
No live or demo order was placed; the replay uses a fake client and fake book. `pol.decide`'s mid-gap skip, the exposure/day caps and a real Kalshi book (a 10c-wide leaf book such as n7 still crosses in the replay because `decide` is mocked) are unexercised. The 20 s taker lifetime is still W148.1's flagged build parameter.
