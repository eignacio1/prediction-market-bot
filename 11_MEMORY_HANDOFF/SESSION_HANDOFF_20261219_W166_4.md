<!-- session-meta
task_id: W166.4
tier: MICRO
timestamp: 2026-12-19T09:35:00Z
commit: 5815732
one_line_summary: W166.4: NBA props scorer + 2026-27 universe + 2 box keys; rebounds engine shape holds on 84 games (rides market); box run TO RUN
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH, PROOF
gap_measure: D5(b), P2
gap_delta: none (rebounds route: engine shape beats best generic on 84 games, not the mid; 177 games 2026-03-20..04-13; 12_EXPLORATORY/props_collect/result_w166_4_local.json)
pattern_sweep: n/a (no defect fixed; merge conflicts in append-only logs resolved keep-both)
surface_delta: 0 (two on-demand box keys, no always-on component)
-->

# W166.4 handoff (NBA props shape, Sonnet) — 2026-12-19

**Purpose / measure:** DEPTH D5(b) / PROOF — does rebounds route to the engine shape. **Moved:** rebounds engine_rung beats best generic family on log loss and Brier (Δ −0.023 [−0.050, −0.003]; −0.005 [−0.010, −0.001]) on 84 games, up from 42, still no beat of the mid. Points / assists / threes: ride the market. `RESULT_W166_4.md` in `12_EXPLORATORY/props_collect/`.

**Not done (be plain):** the box collection did not run — #827 (collector + `props_collect_nba_2025_26`) landed on `main` only mid-session, and the 2026-27 universe and `props_score_nba` are in this PR, so a request now would run the old collector. Sample is 177 games, 2026-03-20..04-13; no 2026-27 game scored; stretch done on the same 177 games (points×threes joint − indep Δ log loss −0.027 [−0.057, +0.001]; points×rebounds −0.002; nothing clears zero).

**Built:** `score_nba.py` (+ `shape_nba`, `engine_nba`, `nba_inputs`, `build_inputs_nba`), 2026-27 universe from the ESPN schedule in `collect.py` (generic columns only after the 2026-11-06 floor), box keys `props_score_nba` (engine columns cached per game, 600 s deadline, resumes) and `props_build_inputs_nba` (detached). Tests: `tests/test_w166_4_nba_props_score.py` (5). Merge conflicts from #827's logs resolved by keeping both sides; gap-arm index regenerated.

**TO RUN (window), after this PR is on `main` (#827 already is); one request per push, outside 16Z–04Z:**
1. `props_collect_nba_2025_26` — repeat each day 07Z–16Z until `status_nba.json` says done (~1,370 games incl. 368 of 2026-27, ~1.9 games/min ≈ 12 h; chunks resume).
2. `props_build_inputs_nba`, wait, then `props_score_nba` (rerun until `deferred_to_rerun` is gone; it prints PARTIAL until collection is done).
3. Send the rebounds evidence id above to 166.1's route table.

**surface_delta:** +2 on-demand box keys, no new always-on component. **pattern_sweep:** n/a. **Pushback:** the common rules say push requests to `main`, but the keys aren't on `main` yet; requests pushed before this PR lands would run the 2025-26-only collector, so I pushed none.
