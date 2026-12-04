# Session Handoff — 2026-12-04T0800Z (W141.5)

<!-- session-meta
task_id: W141.5
tier: STANDARD
timestamp: 2026-12-04T08:00:00Z
commit: see git log (session/20261204T070833Z-w141-5-placement-brief)
one_line_summary: W141.5: placement decision brief for Look 2: recommend NOT switching; rule's extra fills net -8.6c, earliest-arm dates do not move once crossing cost is charged
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION, PROOF
gap_measure: E1, E2, P3
gap_delta: none (read-only; no switch). P3 earned-arm calendar at rule rate: 2027-02 only if crossing is free, 2027-05 (= today) at the measured cost
pattern_sweep: placement switch / lifetime: grep PM_PLACEMENT_BRANCH, pb.is_on, cancel_after in src/ scripts/ tests/ deploy/; only arm_orders.py applies it (global, no parity)
surface_delta: 0 running components; +1 allowlisted read-only box task (placement_brief_read)
-->

## Recommendation
**Do not switch H-EXEC-5 placement on now or at Look 2 as built.** Brief: `12_EXPLORATORY/placement_decision/BRIEF.md`.

## The three numbers it rests on
1. 309 of 320 (97%) sampled unfilled NBA orders saw no trade at all in their 60 s life; +1 tick met a trade in 4 of 222 eligible, +2 ticks in 1 of 117. Improving buys no fills.
2. Rule-flagged crossable NBA orders that did not fill (992, 62 games) would net **-0.086** per contract after the taker fee, 90% interval [-0.137, -0.035].
3. Calendar: rule games-with-a-fill 8.24 -> 19.5 a week; +10c leaf pooled 2027-02 if crossing is free, **2027-05 (same as today)** with the measured 3.4c cost; +5c never.

## Found, not fixed (surfaced, one session one deliverable)
- `PM_PLACEMENT_BRANCH=on` is global: H-EXEC-5's prereg says game-parity assignment, none exists in `arm_orders.py`. No concurrent control.
- The branch's 20 s lifetime applies to `rest` too, so every arm (MOMENTUM = 167 of 299 H-EXEC-4 forward fills) would change lifetime.
- Not registered as GG numbers in this session (needs the gap-log owner); say so to the window.

## What I did not verify
No crossed order was ever placed (all counterfactual, far-touch fill assumed when logged size covers it; 743 of 1,804 flagged orders excluded); trade sample 80 per cell; close is the archive quote, not H-EXEC-4's candle close; no multiplicity correction; 1.9-week window; caps not re-applied. Full list in the brief.

## One thing pending
Merge (CI). Look 2 re-run: dispatch box task `placement_brief_read` after merge deploys, then compare to `data/placement_brief_read_20261204.json`.

## Close-out addendum
PR #687 merged (squash) on green `guard`/`test` for the pre-final-merge head; the last head's checks were still pending at merge. Window error W83 logged (conflict markers pushed to the PR branch, fixed, never on main). Not registered as GG: the global placement switch with no parity assignment, and the 20 s lifetime applied to every arm; the window should register both before any switch.
