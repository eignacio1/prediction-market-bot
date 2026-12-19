# Session Handoff — 2026-12-19, W166.1

<!-- session-meta
task_id: W166.1
tier: STANDARD
timestamp: 2026-12-19T08:00:00Z
commit: see git log (branch w166-1-prop-shapes)
one_line_summary: W166.1: frozen (sport, stat) prop-shape route table (10 rows, routed/provisional/unmeasured) + selector wired into the challenger runner; reproduces NFL 163.2 and NBA 165.4 columns; box runs TO RUN (code must land first)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b) applied, B4
gap_delta: 10 measured (sport, stat) routes + 11 combo families now select the pricing shape (source: board_draws/prop_shapes.py ROUTES / COMBO_ROUTES); 0 before. Box prop rows: 0 (not yet run)
pattern_sweep: grep "board_challenger|engine_route_basis|prop_shape" src scripts tests -> consumers: run_board_challenger.py (now passes the hook), router.py (no read), running_inventory.py (switch classified), box_tasks.py (key sets the switch)
surface_delta: 0 (env switch PM_BOARD_PROP_SHAPES default OFF, classified in running_inventory; no cron/service)
-->

**Strategic Decisions This Session:** None.

**Base.** Built on #827 (163.1/163.3/164.2-164.5) plus #824's NBA result files; carries W165.5's unpushed commit (cherry-picked, conflict in challenger.py resolved). Land #827 and #824 first.

**The table** (`prop_shapes.ROUTES`; status rule in the module: ROUTED = separated win or market-matching generic on >=100 games; PROVISIONAL = thinner; UNMEASURED = flagged generic default):
| pair | shape | evidence | status |
|---|---|---|---|
| NFL RECYDS / REC | engine_rung (fallback generic) | W163.2 30g | routed |
| NFL RSHYDS / PASSYDS | hurdle lognormal / gamma | W163.2 29-30g | provisional |
| NHL goals / points | poisson | W164.4 227g | routed |
| NBA rebounds | engine_rung (fallback ZI-NB) | W165.4 42g | provisional |
| NBA points / assists / threes | lognormal / NB / poisson | W165.4 46g | provisional (all NBA = ride the market) |
W162.2's NBA stand-ins are superseded. The status rule is my definition (the wave header was not on disk): confirm or change it.

**Reproduction (from cached data):** NFL RECYDS engine_rung 1,178 rungs max |dp| 9e-9; RSHYDS hurdle 633 rungs 0; NBA rebounds engine_rung 486 rungs / 42 games max |dp| 9e-16, log loss .49592 = 165.4's json; NBA points/assists/threes equal 165.4's `better` (<6e-8). engine_rung tilts FROM the game-lines anchor weights (as 165.4 scored); `anchor()` has no base-weight argument, so `_two_bucket` applies the same min-KL tilt (equal to `anchor(player_rungs=True)` from a uniform base, tested).

**Challenger columns:** `prop_shape`, `prop_shape_evidence`, `prop_shape_route`, `prop_shape_status`, `prop_shape_p` (None when OFF). `run_board_challenger.py` passes the hook and reports `prop_rows` by `sport|stat|shape|route`. `board_draws_scratch_challenger` key now sets `PM_BOARD_PROP_SHAPES=on`.

**Verified:** prepush_check CLEAN (1,297 passed). Local Python is 3.9, so `tomllib` tests cannot collect here (pre-existing; CI runs them).

**TO RUN (window, after this PR is on main; outside 16Z-04Z, one per push):** commit `04_EXECUTION/BOX_TASKS/requests/<stem>.toml` for `board_draws_scratch_run`, then `board_draws_scratch_challenger`; read `results/` and report `prop_rows` by (sport, stat, shape). Not filed: the box runs main, which does not have this code yet. Only NBA is covered by those keys; NHL keys are 166.5's.
**Install line for the window:** none; the switch is set inside the key, nothing is installed.
**Not done / limits:** STRETCH parlay version table carried from W165.5 (COMBO_ROUTES; `w161_4_nfl_a` not wired, effective base). NFL engine_rung needs Kalshi-code player keys in the draws (164.2 gap) else it falls back and says so; NBA keys match (reproduced).
pillar: DEPTH D5(b), BREADTH B4. surface_delta: 0.
