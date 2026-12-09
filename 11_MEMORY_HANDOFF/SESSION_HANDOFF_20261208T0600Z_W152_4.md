<!-- session-meta
task_id: W152.4
tier: STANDARD
timestamp: 2026-12-08T06:00:00Z
commit: PR #758
one_line_summary: W152.4: earned-leaf taker fills are their own row in every descriptive reader (fill_join.tables was the E1-E3 source GG-2064 missed); join cancel label from the order's lifetime; GG-2064 and GG-2061 closed; PR HELD, READY FOR WINDOW MERGE AFTER LOOK 2
gg_touched: GG-2064 (closed), GG-2061 (closed), GG-2065 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1 / E2 / E3 stay honest after the 12-08 10:50Z flip: no taker fill inside ALL, a sport, a book, a RIDE cell or a RIDE cell's selection term
gap_delta: GG-2064 and GG-2061 OPEN -> RESOLVED (per-gap evidence in the gap log); GG-2065 opened (LOW); OPEN 166 -> 165; evidence tests/test_w152_4_taker_readers.py (21 tests)
pattern_sweep: grep over src/ scripts/ 12_EXPLORATORY/ .claude/ deploy/ 04_EXECUTION/visual_dashboard for every call of the join / model / fill_join / fill_model / fill_cause functions and every reader of logs/arm_orders/orders.jsonl; every one is in the list below with how it keys a cell
surface_delta: 0 (no cron, service, switch or workflow; behaviour differs only when an order tagged earned_leaf_taker exists, i.e. never before 2026-12-08T10:00Z)
-->

# Handoff W152.4: taker fills are their own row

**READY FOR WINDOW MERGE AFTER LOOK 2.** PR is held: merge after #755 and 152.1. Six changed files are in Look 2's import closure (below), so do not merge before 2026-12-08 10:00Z is read.

## What was wrong
After the flip, RIDE / NFL / KXNFLSPREAD orders carry `placement = "earned_leaf_taker"` (cross to the far touch, 20 s, expected to fill). Every reader below keyed a cell without placement and would have pooled them with resting RIDE orders: fill rate, E2 and the selection (E3) term would all have mixed a crossing order with resting ones. GG-2064's list was incomplete: **`fill_join.tables` is the E1-E3 source** (fill_join_read -> distance_to_optimum) and was not on it.

## The trace (GG-072): every reader, how it keyed a cell, what was done
| Reader | Keyed a cell by | Now |
|---|---|---|
| `fill_join.tables` (-> `fill_join_read`, `distance_to_optimum` E1-E3, `state_of_the_bot`) | sport x family x arm x side, + sport, + ALL | taker out of every book / sport / ALL; own `earned_leaf_taker` rows (label "NFL spread earned-leaf taker"), key present only when one exists |
| `fill_join_read.render` | prints the above | `TAKER ...` line after the books, only when one exists |
| `distance_to_optimum.parse_fill_join` / `execution` | parses the printed text | parses `TAKER` lines; E1, E2, E3 print "OWN ROW, not in ALL: NFL spread earned-leaf taker: ..." |
| `join.per_arm` (-> `arm_orders_read.joined`, `demo_fill_forward_report`, `props_arm_orders_read`) | arm x epoch (option mode: + placement) | own row `<arm>|earned_leaf_taker|<epoch>` with `label`; every other row byte-identical |
| `model.fill_table` / `selection_table` / `summary` (-> `arm_orders_read.joined`) | arm, arm x sport, arm x leaf | taker is its own cell (`<cell>|earned_leaf_taker`) |
| `model.option_table` / `option_net_clustered` | same, compares resting placements inside a cell | taker dropped, so `no_place.n` and the cross estimate are the resting orders' |
| `fill_model.cell_key` / `fill_model` (-> `placement_fill_read`) | arm x family x hours | own cell, always listed (not cut by `min_orders`), never partially pooled with the arm's resting cells |
| `arm_orders_read.counts` / `fills_report` (raw rows) | epoch x arm x sport; arm x epoch | own key |
| `demo_fill_forward_report.arm_orders_report` (raw rows) | arm x epoch | own key |
| `fill_cause.analyse` / `sport_totals` | sport x family x arm x side | own book `RIDE [earned_leaf_taker]`, outside the sport totals |
| `capacity_read.fills_table` | arm x sport; sport x market_type x band x arm | arm becomes `RIDE [earned_leaf_taker]` |
| `arm_funnel_read.fills_by_cell` / `fill_games` | sport x family x arm; sport x family | own cell, listed on its own line; not in the games count |
| `placement_brief_read.build_rows` | sport x arm x hours of RESTING orders | taker orders leave it, counted under `earned_leaf_taker` in the drop counts |
| **Traced, unchanged on purpose** | | |
| `d6_read` / `coverage.order_evidence` | (market_type, band) -> a boolean "a fill outcome was measured" | no rate; a taker order is a measured fill |
| `profit_bands.fill_mechanics` | arm fixed effects, pre-cut | `FILL_CUT_UTC` 2026-11-20: never reads a post-flip fill |
| `exec_fills`, `look_1_run`, `exec_fills_export*`, `exec_fills_count_read`, `look_3_cut*` | `records` only | not edited; D14 exclusion stays in `look_3_cut`; export rows proven unchanged by `test_frozen_export_rows_do_not_see_the_new_record_key` |
| `placement/ab_read.py`, `scripts/ab_read.py` | A/B halves | not edited; the taker is in neither half and `look_3_cut` drops it |
| `visual_tree_data._parse_fill_join` | own regex, ALL/NBA/NFL/NHL/MLB lines | unchanged: the NFL line is now taker-free, but the page shows no taker row: **GG-2065** |

## GG-2061
`join.lifetime_of` (taker_lifetime_s / placement_branch.lifetime_s / lifetime_s) -> `join.cancel_rule_of` -> `cancel_<n>s`; `load_placed` carries one scalar. A 60 s rest order's record has exactly the keys it had. A 20 s order now fails `same_cancel_rule`, so it is out of the rest_touch estimate (fixture: n 2 before, 1 after).

## Before -> after on the fixture (5 resting + 3 taker orders, real `fill_join.run`, fake venue)
- RIDE / NFL / spread / yes book: **3 of 4 filled (0.75) pooled -> 1 of 2 (0.50) resting**; taker row: 3 of 3 filled, E3 win on fills 0.6667.
- ALL: 8 placed pooled -> 5 + 3 on its own row (counts add up; `orders_joined` 8).
- `per_arm` RIDE row: 7 orders pooled -> 4 + 3. `model` RIDE cell: 7 -> 4 + 3. A log with no taker order: every output byte-identical (tests compare JSON).
- Fee fallback in `fill_model.net_per_filled` is now the taker fee for `earned_leaf_taker` and `branch_cross` as well as `cross` (only used when a fill row carries no fee).

## Look 2 freeze (Common Rule 2), checked by an import-graph walk from the frozen roots
Changed files IN the closure (held): `join.py`, `fill_join.py`, `model.py`, `fill_model.py`, `arm_orders_read.py`, `demo_fill_forward_report.py`. Outside it: `fill_cause.py`, `fill_join_read.py`, `distance_to_optimum.py`, `capacity_read.py`, `arm_funnel_read.py`, `placement_brief_read.py`, the test, the gap log + arm index.
**Flag for the window:** `model.py` and `fill_model.py` are in the closure (fill_join -> fill_model -> model) and are not named in 152.4's file-ownership line; they are GG-2064's items (2) and (3), so I changed them. Same merge hold covers them. `exec_fills.py`, `look_1_run.py`, `exec_fills_export.py`, `look_3_cut*.py` untouched.
The only change a frozen scorer can see is one new key, `lifetime_s`, on a record of a crossed or taker order; none exists before the flip, and the exporter reads fixed columns.

## Checks run
`tests/test_w152_4_taker_readers.py` 21 passed. 62 existing test files that touch these modules: 916 passed; the 1 error is `test_w143_5_disk_rate.py` (`tomllib`, this machine runs Python 3.9; unrelated). `gg_id_uniqueness_check` OK, `generate_gap_arm_index` run. PR #758: CI green (guard, test). New code is Python 3.9-safe (the box).

## Not verified
- **The first live taker rows.** None exist before 2026-12-08T10:00Z; the window reads them after the flip (`fill_join_read` should print one `TAKER NFL spread earned-leaf taker` line, and ALL / NFL / RIDE book counts should drop by exactly that line's `placed`).
- Nothing was run against the box's real log or the live demo API; all evidence is the fixture and the existing suite.

## Strategic Decisions This Session
None from the operator. Judgment calls the window may overrule: `arm_funnel_read`, `capacity_read`, `fill_cause`, `placement_brief_read` were not on 152.4's list but pool the same way, so they are fixed here; `d6_read` left as is (boolean, no rate).

TO RUN: none. Resume: `gh pr checks 758`; merge after #755 and 152.1, after Look 2 (2026-12-08 10:00Z) is read.

## Merge status (Step 8.5)
NOT merged by design: PR #758 is held until Look 2 is read (2026-12-08 10:00Z) and #755 / 152.1 land; the window merges it. Closure row will read MERGED: NO until then. Stray branches: see the sweep line in the operator digest.
