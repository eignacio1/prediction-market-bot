# Session Handoff — 2026-12-05 (W145.2)

<!-- session-meta
task_id: W145.2
tier: STANDARD
timestamp: 2026-12-05T08:40:00Z
commit: PR #720
one_line_summary: W145.2: Look 3 cut at T_switch + A/B reader by ab_arm, two read-only box tasks (ab_read, look_3_cut); Look 2 imports untouched
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1, E3
gap_delta: none (nothing placed differently; no A/B order exists yet)
pattern_sweep: grep ab_arm / T_switch / placed_before_switch in src scripts tests -> only arm_orders (writer), placement_branch, and the two new readers
surface_delta: +2 read-only box tasks (ab_read, look_3_cut); no cron, no service
-->

## What changed
`src/prediction_market_bot/c5_execution/placement/ab_read.py` (new): `load_ab_fields` (own read of orders.jsonl by order_id), `look_3_cut`, `resolve_t_switch`, `read_switch_request`, `read_ab`. Scripts `scripts/ab_read.py`, `scripts/look_3_cut.py`; both in `box_tasks.TASKS`; `look_3_cut` is in `MEM_WAIT_EXEMPT` (its first line is the JSON header the Look 3 parser reads). Nothing Look 2 imports was edited (`git diff origin/main` on exec_fills.py, look_1_run.py, exec_fills_export.py, fill_join.py is empty; Look 1's runner over the committed fixture hashes to `tests/fixtures/w145_2_look2_golden.json`, recorded before the first edit).

## How it works
- T_switch = the orders' own `T_switch` AND the recorded switch request `12_EXPLORATORY/exec_placement/SWITCH_REQUEST.md` (a line `T_switch: <ISO UTC>`; absent today). Any order with `ab_arm`/`T_switch` and no request, two different values, request != orders, or a request no order carries: REFUSED, exit 2, no rows.
- `look_3_cut` drops orders at or after T_switch (`placed_before_switch`) and any order labelled branch/control. Output = `exec_fills_export` format plus a `look_3_cut` block (dropped counts). No switch anywhere: identical to the Look 2 export (tested).
- `ab_read`: FADE + MODEL_FADE comparison (pooled, per sport, per sport x arm x family x side), game-clustered bootstrap on each half separately, Primary 1 one-sided 0.05, Primary 2 non-inferiority delta 0.02, BH q 0.10 over the cells that reached n. Fill rate is not printed below 2,108 orders per half; net is an interval always, verdict "unjudged" below 15,462 filled contracts per half; harm only on the OBF boundary. RIDE / MOMENTUM / POT_OF_GOLD printed as an invariance check. NBA MODEL_FADE 2-6 h crossed: judged only at 310 filled contracts and >= 30 games in the branch half, one test, no BH.

## Switch request (Earl, after Look 2 on Tue 12-08 10:00Z)
"Approve `PM_PLACEMENT_BRANCH=on` and `PM_PLACEMENT_T_SWITCH=<UTC time, after Look 2 is recorded>`. Half the games (by hash) cross the spread on FADE / MODEL_FADE orders; the other half are placed as today. Demo only, Kelly 0. Expect more fills and a worse net per fill; the A/B reads it. Look 3 onward drops every order from that time." The window then commits `SWITCH_REQUEST.md` with that `T_switch` line in the same push as the env change, so the Look 3 cut and the env cannot disagree.

## CI / merge status (09:05Z)
PR #720 NOT merged. Full suite passed (all tests), Docs Guard green after merging main; the only red is `Enforce skip ceiling (GG-179)`: 19 skips vs ceiling 18. The 19th is `tests/test_w128_5_data_offload.py::test_run_outside_window_does_nothing`, which skips whenever CI runs 09:00-15:00 UTC (`scripts/data_offload.py` `WINDOW_UTC = (9, 15)`). Not this block's; every PR run in that window trips it (needs a GG: make the test window-independent or raise the ceiling for it). Re-run CI at or after 15:00Z, then merge and run `deploy_truth_read`. Not done yet: the merge and `deploy_truth_read`.

## NOT verified
- Neither task has run on the box against real fills or the real log (no A/B order exists; `ab_read` would print "no A/B yet"). The venue-joined path is tested only on synthetic records.
- Interpretation to confirm: the pre-registered n (2,108 / 15,462 per arm) is applied per half at EVERY reported cell, so a sub-cell is judged only when it alone reaches n; the pooled FADE+MODEL_FADE line is the one that reaches n first. BH runs over the cells that reached n, per primary. PREREG s2 does not say whether n binds per cell or pooled.
- Two tasks, not one: item 2 (the cut) needs its own export because box tasks take no arguments and `exec_fills_export` cannot be edited.
- py3.9 only locally; the switch-request reader is a regex, not TOML, for that reason.
- Look 3's local runner (`look_1_run.py`) is not wired to call `look_3_cut`; Look 3 simply reads the `look_3_cut` task's rows instead of `exec_fills_export`'s.

## Resume
Read this file, `ab_read.py`, PREREG_W144_3_AB.md s2-s3.
