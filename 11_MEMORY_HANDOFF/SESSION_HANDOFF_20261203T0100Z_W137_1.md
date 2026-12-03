# SESSION HANDOFF — W137.1 split pooling (PROOF / DEPTH D6 layer 3)

Branch `session/20261203T004014Z-w137-1-split-pooling` from origin/main 229d896. Flag `PM_SPLIT_POOLING`, default OFF.

## How router v2 pools today (from code)
Per arm, a Gaussian tree over key prefixes (sport > family > band > price bin > move). theta_child = theta_parent + N(0, tau_d^2), tau_d^2 by DerSimonian-Laird with floor 0.005^2. Leaf means are game-clustered; variance is cluster-robust, moderated toward the family omega2 (k=10), times a family design effect. `fit_tree` does exact two-pass message passing; `predict` gives an unseen node its deepest ancestor plus tau^2. Each node (depth >= 2) has an e-process; `path_log_e` averages the path nodes' e-processes; `route` needs P(net>0) >= 0.90, mean > 0, path E >= 10. `filter_supply` candidates did NOT reach it: they are logged `untested` (`leaf_map.FilterSplits`), and settled rows carry only `router.filters_fired` names, not leaf values. The tree stopped at the move bin.

## How pooling works now (flag on)
`weekly.series_of` adds one series per split, `<sport>|split:<name>`. Each row that carries the split gets key = its leaf key + `("<split>=<value>",)`, a child of its parent leaf. Rows with value unknown stay at the parent key. So each row is in exactly one node per split series, with no double counting. The existing model then does the rest: the child is shrunk toward its parent by tau^2, and its e-process averages with the parent's in `path_log_e`. No new statistics. Leaf values available today: `router.depth_leaves`, `nba_props.prop_leaves`, NFL `split_leaves`, NHL `split_leaves`.

## Flag-off proof
Fixed corpus (`tests/test_evidence_weekly` fixtures), sha256 of weekly.run report + state.json = `f73ac29c...c260 (floats rounded to 9 places; the first hash varied by platform)`, taken on pre-change code; identical after the edit, for unset, "0", "off" and "". Tests: `tests/test_w137_1_split_pooling.py` (9). With flag on: only the new series are added, a thin bad child lands strictly between its raw mean and the parent's and routes NO_BET/FADE, six thin children sharing a real +0.14 pool and one earns RIDE. Related suites (74 tests incl. evidence_*, pam_splits, archive_splits) pass.

## Power calendar (NBA game cells; `scripts/w137_1_split_calendar.py`, dated notes added to the four split PREREGs, no parameter changed)
8.24 games/wk (power_ledger H-EXEC-2), sd/game 0.495, leaf holds 1/2, 1/4, 1/8 of parent games.
- net +0.02/+0.03: none in 104 weeks, pooled or not.
- +0.05: alone none; pooled 94/97/98 weeks (2028-09/10).
- +0.10: alone 36 weeks (2027-08-11) / 72 / none; pooled 22/23/23 weeks (2027-05-05..12).
Pooling does not earn a small effect this season; it gets a large one to the family's pace. Consistent with router v2's own calendar (first earned arm 2027).

## filter_supply hook (NOT edited; 137.3 owns it)
PAM and archive leaf values live in the supply's `filters` dict and are never logged as values. Needed: in `shadow_route.route_row` (line ~306, the output dict) add `"filter_leaves": {k: str(v) for k, v in (filters or {}).items() if v not in (None, "", "unknown")}` behind a flag, and have `filter_supply` adapters keep the PAM/archive split values in that dict (they already pass through `filters`). `weekly.split_leaves_of` already reads `router.filter_leaves` and emits `split:filter.<name>`. Until then PAM and archive splits cannot be pooled.

## NOT verified
- No run on real shadow rows or on the box; only fixtures. How many leaves would actually carry each split is unknown.
- Calendar assumes the leaf shares the parent's true net (best case) and a constant 8.24 games/wk (arm-order games, not the whole slate); ignores the offseason; child e-process approximated with the parent's posterior as prior.
- "unknown" leaf rows stay at the parent: a child with no e-value dilutes the path average (source_min_depth 2), which I did not quantify on real data.
- Tau is estimated per depth, shared by all splits at that depth; mixing splits of different quality at one depth is not tested.
- Not wired into `scripts/run_evidence_weekly.py` reporting; flag read from env only.

## Close
vision_pillar: PROOF (leaves with an arm under router v2) + DEPTH D6 layer 3. gap_measure: leaves earning an arm; gap_delta: 0 today (flag off, no data carries filter leaves); effect is the calendar above.
pattern_sweep: grep `series_of(`, `PM_PAM_SPLITS`, `PM_ARCHIVE_SPLITS` in src/scripts/tests/docs; only `weekly.run` calls `series_of`; PREREG notes added to the four split files.
surface_delta: 0 runtime components (default-off flag, one analysis script).
Pushback: do not turn the flag on until the filter_leaves hook lands, otherwise PAM/archive splits are absent and it looks like they were tested. Surface: none red. Dependencies: 137.3 for the hook.
