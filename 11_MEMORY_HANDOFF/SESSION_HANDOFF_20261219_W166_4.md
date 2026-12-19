# W166.4 handoff (NBA props shape, Sonnet) — 2026-12-19

**Purpose / measure:** DEPTH D5(b) / PROOF — does rebounds route to the engine shape. **Moved:** rebounds engine_rung beats best generic family on log loss and Brier (Δ −0.023 [−0.050, −0.003]; −0.005 [−0.010, −0.001]) on 84 games, up from 42, still no beat of the mid. Points / assists / threes: ride the market. `RESULT_W166_4.md` in `12_EXPLORATORY/props_collect/`.

**Not done (be plain):** the box collection did not run — `props_collect_*` keys and the collector live only in open PR #827, not on `main`. Sample is 177 games, 2026-03-20..04-13; no 2026-27 game scored; stretch (points×rebounds, points×threes) not done.

**Built:** `score_nba.py` (+ `shape_nba`, `engine_nba`, `nba_inputs`, `build_inputs_nba`), 2026-27 universe from the ESPN schedule in `collect.py` (generic columns only after the 2026-11-06 floor), box keys `props_score_nba` (engine columns cached per game, 600 s deadline, resumes) and `props_build_inputs_nba` (detached). Tests: `tests/test_w166_4_nba_props_score.py` (5). Merge conflicts from #827's logs resolved by keeping both sides; gap-arm index regenerated.

**TO RUN (window), after #827 and this PR are on `main`; one request per push, outside 16Z–04Z:**
1. `props_collect_nba_2025_26` — repeat each day 07Z–16Z until `status_nba.json` says done (~1,370 games incl. 368 of 2026-27, ~1.9 games/min ≈ 12 h; chunks resume).
2. `props_build_inputs_nba`, wait, then `props_score_nba` (rerun until `deferred_to_rerun` is gone; it prints PARTIAL until collection is done).
3. Send the rebounds evidence id above to 166.1's route table.

**surface_delta:** +2 on-demand box keys, no new always-on component. **pattern_sweep:** n/a. **Pushback:** the common rules say push requests to `main`, but the keys aren't on `main` yet; I did not push requests that would fail.
