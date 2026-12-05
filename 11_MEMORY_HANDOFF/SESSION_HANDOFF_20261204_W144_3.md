# Handoff W144.3 - placement A/B + rest-lifetime fix (built OFF)
vision_pillar: EXECUTION (E1/E3). gap_measure: none moved (built off). surface_delta: 0 (no new cron/service; code behind an existing switch).
pattern_sweep: grepped src/ scripts/ tests/ for `lifetime_s`, `placement_branch`, `PM_PLACEMENT_BRANCH`: only arm_orders, shadow_route (logging), placement_brief_read (reads `option` only) consume them.

## What changed
- `placement_branch.py`: `ab_arm()` (game parity, sha256 `placement-ab-v1|game`), `assignment()`, `parse_t_switch()`, `placed_before_switch()`; `branch()` rest now has `lifetime_s=None` (today's 60 s); cross keeps 20 s.
- `arm_orders.py`: with `PM_PLACEMENT_BRANCH=on` + look recorded + valid `PM_PLACEMENT_T_SWITCH`, branch games follow the branch, control games place as today (branch logged as `placement_branch_counterfactual`). Orders carry `placement`, `ab_arm`, `T_switch`, `ab_game`. On with no valid T_switch: as today, `ab_blocked`.
- PREREG addendum `12_EXPLORATORY/exec_placement/PREREG_W144_3_AB.md` (population from T_switch, judged n, modal outcome, MODEL_FADE 2-6 h named as candidate not finding, H-EXEC-4 Look 3 exclusion).
- Behavior note: the logged shadow `placement_branch.lifetime_s` for rest rows is now null instead of 20 (shadow rows only; no order affected).

## Proof
- Off == byte-identical: `tests/test_w144_3_placement_ab.py` replays a 32-row slate (`tests/fixtures/w144_3_replay.py`) and compares to `w144_3_off_golden.json`, recorded by running the same slate under the PRE-change code (git archive of base 3d050ec). Passes for switch unset, `off`, `on` without look, `on` without/with garbage T_switch, and orders before T_switch.
- On = split on the fixture: one game one arm, both halves present, control orders equal golden, rest orders cancel with None, only crossed orders carry 20 s.
- 37 tests in the two placement files pass; 473 passed in the wider placement/arm/router/sizing sweep.

## Switch request text (for Earl, after Look 2 on 12-08)
"Approve `PM_PLACEMENT_BRANCH=on` with `PM_PLACEMENT_T_SWITCH=<UTC time the box task runs>` in deploy/demo_fill.env. Half of games (by hash) cross the spread on FADE / MODEL_FADE when the model edge clears fee + half spread; the other half rest as today. Demo only, Kelly 0. Expected per the brief: more fills, worse net per fill. H-EXEC-4 Look 3 onward excludes orders from T_switch."

## NOT verified / not done
- Nothing switched; no box task written; not run on the box or against real demo fills.
- The Look 3 runner does not yet call `placed_before_switch` (exec_fills.py is frozen; wiring belongs to the Look 3 runner). Must be done before any switch.
- No A/B analysis reader exists yet (fill rate / net by ab_arm); needed before T_switch + ~22 days.
- Local Python is 3.9: `test_silent_arms_coverage` and `test_w143_5_disk_rate` fail collecting (`tomllib`), and one Hypothesis health check in `test_t280` fails; unrelated to this diff, CI result is the check.
- The 50/50 split is by hash of game, so the live half-sizes are only roughly equal; not measured on real slates.
