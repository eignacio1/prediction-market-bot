# Session Handoff — 2026-12-05 (W146.2)

<!-- session-meta
task_id: W146.2
tier: MICRO
timestamp: 2026-12-05T17:45:00Z
commit: b3ef873 (PR #729), 7e241a4 (PR #726)
plan_deliverable_moved: yes
one_line_summary: W146.2 built the LEAF-MAP-V2-FWD scorer (arm table, T-A, T-E) exactly as pre-registered and made POT_OF_GOLD reachable from a leaf map; first box reads: 1,052 forward rows, 0 tests at judged n, 0 looks.
gg_touched: GG-2051 (fixed), GG-2057 (opened)
vision_pillar: PROOF / DEPTH
gap_measure: D6 layers 4-5 (measured arm per leaf ready for the next map; every arm reachable)
gap_delta: no D6 count moved (nothing reached judged n); capability: the scorer exists and ran on the box; pot of gold is reachable from a leaf map
pattern_sweep: arm_override consumers (router.py filter / depth / prop splits) and every reader of router_candidates.<name>.arm: the override reaches all candidates (GG-2057); only this scorer is fixed
surface_delta: 0 processes, 0 crons; +1 read-only box task (leaf_map_v2_forward_read; writes only exp_output/LEAF_MAP_V2_FWD/result.json)
-->

- **Built:** `quant/leaf_map_v2_forward.py`, `scripts/leaf_map_v2_forward_read.py`, box task `leaf_map_v2_forward_read`, `12_EXPLORATORY/leaf_map_v2/POT_ADDENDUM.md`, empty `LEAF_MAP_V2_FWD_LOOKS.json`, HYPOTHESIS_DOCTRINE row (LEAF-MAP-V2-FWD / POT), `LeafMap.decide` POT_OF_GOLD branch (GG-2051). Tests: `tests/test_w146_2_leaf_map_v2_forward.py` (18); CI green on both PRs.
- **As pre-registered:** challenger leaf as logged (Erratum 1: sha pinned, non-null leaf_id), forward = start after 2026-12-04T15:05:40Z, seed 141, judged n 15 per leaf / 60 pooled, counts only below n, scored once, the arm table is the T-E pair set, T-A is paired (NO_BET contributes 0).
- **Interpretations I made where the PREREG is silent (flag if you disagree):** (1) BH runs in three separate families: E (the frozen four arms), EP (pot, addendum), A (T-A leaves); pooled T-A is outside BH. (2) T-A judged n counts games with a row where the challenger arm differs from v1's frozen-map arm. (3) The pot arm's population starts at `POT_START` 2026-12-05T18:00:00Z (pushed 16:45Z, before it). (4) **The arm is read from the frozen artifact by leaf id, not from the log** (see GG-2057).
- **Found by the first box read (GG-2057, OPEN):** the challenger map is NO_BET on all 900 leaves, yet 93 of 1,052 forward rows logged RIDE (90) / MOMENTUM (3). `router.route` lets the live `filter_splits.json` KEPT splits override a leaf's arm and the candidate block logs the override. Same for router_v2, nhl_v2, mlb_2027 and the rest: their logged arm mixes map and split. The scorer counts these as `logged_arm_differs_from_map_arm_split_override`. `shadow_route.py` / `router.py` are not touched.
- **Box reads (read 2026-12-05T17:34Z, fixed code):** challenger sha matches; 1,052 forward rows after dedupe; arm mix all NO_BET; 83 leaves with games, **max 4 games in any leaf, 0 at judged n (15)**; 442 tests (415 pairs, 24 T-A, 3 pooled), 0 reached; **0 first looks, 0 earned pairs, arm table empty (0 leaves)**. Modal outcome as pre-registered; no T-A or T-E result exists.
- **Measured:** peak RSS 38 MB at 33.8k synthetic rows (13 MB baseline, ~0.7 KB per row, so ~65k rows reaches 60 MB); 21 s; stdout 40 KB cap with the full result in the box file.
- **NOT verified:** (1) The 263 rows with `no_challenger_block` (counted, cause not checked; I assume rows logged before the code deployed). (2) That the output cap holds with real looks at n (tested on synthetic: 40 KB). (3) Memory on the box beyond ~1,000 rows: the 1,052-row run is far under the bound, the 60 MB figure is extrapolated. (4) Settled NHL rows join via `data/shadow/nhl` as W145.4 does; no NHL forward row was checked by hand. (5) The Python 3.9 box ran the code; the Mac suite ran on 3.9 and CI on 3.11. (6) The POT arm is not on the box until the first game after 2026-12-05T18:00Z settles.
- **Next:** when any leaf reaches 15 games (NBA / NFL first), run `leaf_map_v2_forward_read`, copy `new_looks` into `LEAF_MAP_V2_FWD_LOOKS.json` the same session (if the printed block says looks are not printed, the full set is in the box result file; do not re-score). A switch still needs LEAF-MAP-FWD read out, an earned T-E pair, and the operator's approval. Fix GG-2057 (log the map's own arm beside the post-split arm).
