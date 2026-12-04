# Session Handoff — 2026-12-04 (W141.2)

<!-- session-meta
task_id: W141.2
tier: MICRO
timestamp: 2026-12-04T08:00:00Z
commit: see PR
plan_deliverable_moved: yes
one_line_summary: W141.2 built the leaf map challenger (900 leaves, 0 armed) as a pre-registered shadow candidate beside frozen v1; orders follow v1 only; D6 layer 5 what-if 23 -> 31 cells by game count, 23 -> 0 by net.
gg_touched: GG-2010, GG-2022
vision_pillar: DEPTH
gap_measure: D6 layers 4-5
gap_delta: file-rule only, box not re-read: layer 4 30 -> 42 cells, layer 5 (game count) NBA 7->12, NFL 9->10, NHL 7->9; wired count unchanged (layers 6-7 come from the box)
pattern_sweep: router_candidates consumers (weekly.py, candidate_arms_read, web_dashboard, nhl_depth_recount, props_arm_orders) iterate keys generically; 2 tests that pinned the exact key set updated
surface_delta: 0 processes; +1 candidate key logged per row, +0.85 MB heap per candidate-loading process
-->

- **Built:** PREREG `12_EXPLORATORY/leaf_map_v2/PREREG.md` (+ HYPOTHESIS_DOCTRINE row LEAF-MAP-V2-FWD) committed first; then `build.py` and `leaf_maps/leaf_map_challenger_w141.json` (sha `c9817e45...0134b`), MAP_VERSIONS key `challenger_w141`, candidate `leaf_challenger_w141` in `shadow_route.CANDIDATES` (all sports, default on with PM_CANDIDATE_ARMS). v1 `14cb271e...` and v2 `79f46cb4...` untouched; `PM_LEAF_MAP_VERSION` not set.
- **Leaves and arms:** 900 keys (v2's: v1's 365 + 535 unseen). Arm = router v2's: **all 900 NO_BET**. Record shape = v1's, so `d6_layers` reads it (v2's lacked `thin/fit/test`). Moneyline T1-T3 leaves now exist, so GG-2010's `leaf_not_in_map` is gone for the challenger (test: NBA/NFL moneyline rows find a leaf). Thin leaves carry per-arm fit means; cells' stump root = NO_BET for 12 NBA, 12 NFL, 9 NHL, 9 MLB cells.
- **Byte-identical proof:** tests run 4 rows (NBA/NFL moneyline, NHL total, NBA spread) with candidates off vs on; the v1 `router` block is identical, `orders: "off"`. A broken challenger logs ERROR and does not block the row.
- **D6 decision line (operator, layer 5; definition NOT changed):** file rule, no box evidence.
  - Reading A, game count (today's code: a leaf with `test_n_games >= 10`): v1 NBA 7 / NFL 9 / NHL 7 = 23 cells; challenger 12 / 10 / 9 = 31. Layer 4: 30 -> 42 cells (stumps). The brief's box what-if (19 -> 21 wired) is a different number: it needs layers 6-7 on the box.
  - Reading B, held-out net per routed arm (a scored `test_mean` on an arm other than NO_BET): v1 23 cells (the same 7/9/7); challenger **0**, because every challenger arm is NO_BET. A NO_BET leaf has no arm to hold a net for.
  - So A credits NO_BET leaves with games; B credits nothing until a map earns an arm. Recommendation: keep A for the stump rule (it says "tested, routed to no bet") but report B beside it every time, and do not count the A-only cells as "earned". Your call.
- **Memory cost (measured):** +0.85 MB Python heap (peak 1.07), +1.7 MB max RSS, per process that loads candidates (`_cand_ev`, cached). Includes a second `ride.load()` per candidate. Box free memory NOT re-read (GG-2014: GREEN 12-03 13:40Z); count of box processes that load candidates NOT measured.
- **NOT verified:** (1) The thin-leaf fit comes from the local scratch corpus (108,439 rows) which does not reproduce `results.json` (106,430): no cutoff matches (best 105 of 365 leaves differ). Seen leaves keep results.json's values; only the 189 thin leaves' means differ in provenance (`fit_src` tag). Rebuild on the exact W110.5 rows if you need it exact. (2) Box D6 read and `deploy_truth_read` after deploy: see PR status below. (3) The forward population starts after the box deploy time; not yet recorded. (4) The full test suite ran only on a keyword slice (561 passed; 1 network-timeout test and `test_silent_arms_coverage` fail to import on this Mac's Python 3.9, no `tomllib`); CI is the real run.
- **Found, not mine:** `EXP_MLBENGINE_SPLIT_2027_FORWARD_PREREGISTRATION_2026-11-25.md` has no registry row (hypothesis_registry_check); local checkout `w120-2-candidate-arms` is 843 behind main with a dirty tree, so I worked in a fresh worktree.

## Close addendum (deploy verified)
- **PR #683 merged** `2984b15`. `deploy_truth_read` 20261204T1505Z (`BOX_TASKS/results/`): box HEAD `85ba7cb1` = origin/main and contains `2984b15`; t4-mlb and pmbot-web-dashboard run box HEAD code.
- **Forward start time for LEAF-MAP-V2-FWD (PREREG "Population"): games with `start_time_utc` after 2026-12-04T15:05:40Z**, the first verified read. Conservative: the box may have had the code earlier, never later.
- **Still not verified:** that a box shadow row actually carries `router_candidates.leaf_challenger_w141` (deployed != logging; GG-163). Next window: read one box row per sport (NBA/NHL/NFL) for the key, `arm: NO_BET`, and sha `c9817e45...`; also `box_memory_read` after the next shadow tick.

## Close addendum 2 (PR #688, b013252)
- Box read 20261204T1507Z: NBA challenger 406 rows all NO_BET; NHL 194 rows, **9 logged RIDE** (band-less rows skip the map and the logger recorded the legacy tree). Fixed in #688 (challenger logs NO_BET, `leaf_id` null, `map_not_applied_no_band`); prereg Erratum 1 excludes the old rows (arm RIDE + null leaf_id). `router_v2`/`nhl_v2` carry the same artifact, untouched (894 NHL RIDE of 4287).
- Box HEAD `1426047b` contains the fix. **Not verified:** the 15:25Z read showed no new challenger rows (406/194 unchanged), so the fix is unseen on rows; NFL has no challenger rows yet. Next: `candidate_arms_read` after the next NHL/NFL shadow run; expect NHL count > 194 with RIDE still 9.
- Stray: a `--help` probe of `claim_session.sh` wrote a claim row `--help` (closed with a note).
