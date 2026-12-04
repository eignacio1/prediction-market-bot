# Session Handoff — 2026-12-04 (W140.3)

<!-- session-meta
task_id: W140.3
tier: MICRO
timestamp: 2026-12-04T05:50:00Z
commit: 1933a59
plan_deliverable_moved: no
one_line_summary: W140.3 answered GG-2022 (export dropped held-out games on 146 of 251 leaves), fix + --out flag, V2 brief; arms byte-identical, frozen map untouched.
gg_touched: GG-2022, GG-2010
vision_pillar: DEPTH
gap_measure: D6 layer 5
gap_delta: what-if only: box d6_read 12-03 03:20Z 19 -> 21 wired (NBA_SPREAD T1, NHL_GAME_TOTAL T1); not re-run on the box
pattern_sweep: W139.2's sweep (only coverage.py and d6_trace_read read the export's test field)
surface_delta: 0
-->

- **Answer:** yes, the export dropped them. 251 leaves have held-out games in results.json; 146 exported `test: None` (144 NO_BET, 2 unscored routed arms). NBA_SPREAD T1 67/67/67, NBA_TEAM_TOTAL T1 67/66/66, NHL_GAME_TOTAL T1 `na` leaves 66/66/14. Moneyline T1 leaves (all thin, fit `{}`) carry 3 NBA leaves >= 10 games.
- **Fix:** `held_out()` (W139.2, cherry-picked here, original branch unmerged) + `--out DIR` (W140.3). Tests: arms identical over >5,000 fixed rows; scored leaves unchanged; default path pinned.
- **Frozen v1** sha `14cb271e...` unchanged, `retro_route/leaf_map.json` == `decision_trees/leaf_map.json`. A new export has a different sha, so it cannot replace v1 mid LEAF-MAP-FWD.
- **What-if D6:** 19 -> 21 (NBA 7->8, NHL 7->8). Layer 5 is a game count in code, not a net; two cells would wire on NO_BET / unscored leaves. Operator question.
- **Brief:** `12_EXPLORATORY/leaf_map_export/V2_BRIEF.md`. Findings: v2 map cannot be read by `d6_layers` (no `thin`/`fit`/`test`); moneyline thin leaves have empty `fit`, so stumps stay None even with coverage.
- **Not verified:** box D6 not re-run; box free memory / process count for the memory cost; why thin leaves carry no fit; GG-2022 left OPEN (closes when the fix merges and the box reads 21).
- **Window error (self):** ran an unscoped `git stash` in my own worktree, popped it at once (only my two files were in it). Logged as W82 in WINDOW_ERROR_LOG.
- **Merged:** PR #677 (`1933a59`). Resume: `cat 12_EXPLORATORY/leaf_map_export/V2_BRIEF.md`.
