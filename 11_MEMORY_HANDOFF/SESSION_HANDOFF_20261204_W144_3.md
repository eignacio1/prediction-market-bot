# Session Handoff — 2026-12-05T07:40Z (W144.3)

<!-- session-meta
task_id: W144.3
tier: STANDARD
timestamp: 2026-12-05T07:40:00Z
commit: 3fe6997
one_line_summary: W144.3: placement A/B by game parity + rest orders keep 60 s lifetime, built OFF, off-replay byte-identical; PR #711 merged
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1, E3
gap_delta: none (built off; nothing placed differently)
pattern_sweep: grep lifetime_s / placement_branch / PM_PLACEMENT_BRANCH in src scripts tests -> only arm_orders, shadow_route (logging), placement_brief_read (reads option only); no other consumer needed a change
surface_delta: 0
-->

## What changed
`placement_branch.py`: game-parity `ab_arm`, `assignment`, `placed_before_switch`; rest `lifetime_s=None` (60 s), cross 20 s. `arm_orders.py`: with `PM_PLACEMENT_BRANCH=on` + look + valid `PM_PLACEMENT_T_SWITCH`, branch games follow the branch, control games as today; orders carry `placement`, `ab_arm`, `T_switch`. PREREG: `12_EXPLORATORY/exec_placement/PREREG_W144_3_AB.md`. Shadow rows: rest `lifetime_s` now null (not 20).

## Proof
Off/unset/on-no-look/on-no-T_switch/pre-switch replay of 32 rows == golden recorded under pre-change code (`tests/fixtures/w144_3_off_golden.json`). On: split by game, rest keeps default lifetime, only crossed = 20 s. 37 placement tests pass; CI green; PR #711 merged (3fe6997).

## Strategic Decisions This Session
None — implementation-only (DECISION_LOG row logged). Nothing switched.

## Switch request (Earl, after Look 2 on 12-08)
Approve `PM_PLACEMENT_BRANCH=on` + `PM_PLACEMENT_T_SWITCH=<UTC>`; half of games cross on FADE/MODEL_FADE; demo, Kelly 0; brief expects more fills, worse net per fill.

## NOT verified
Not run on box/real fills; Look 3 runner does not yet call `placed_before_switch`; no A/B reader by `ab_arm`; local py3.9 lacks tomllib (2 unrelated test files, 1 hypothesis check).

## One thing pending
Wire `placed_before_switch` into the Look 3 runner and build the A/B reader before any switch.

## Resume
`git log origin/main -1`; read this file and PREREG_W144_3_AB.md.
