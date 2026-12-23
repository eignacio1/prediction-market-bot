# Session Handoff — 2026-12-23T20:40Z (W175.5)

<!-- session-meta
task_id: W175.5
tier: STANDARD
timestamp: 2026-12-23T20:40:00Z
commit: ac97b2e
one_line_summary: W175.5: props rows can carry player context leaves; none separates on 2,016 scorer rows; availability unscored (PR 896)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b), D6 layer 3
gap_delta: none (nothing wired or scored per leaf per arm); Muse consumer map 5 to 6 consumers, one of them a corrected stale row (MUSE_CONSUMERS.toml)
pattern_sweep: n/a (no live defect fixed; two name aliases added)
surface_delta: 0
-->

## RESULT
- `decision_trees/props_context.py`: six leaves or a named reason, point in time. 6 tests pass.
- Coverage (`12_EXPLORATORY/props_context/coverage.md`), type / role: NFL 2025 80 / 72%, NFL 2026 53 / 26%, NHL 2025 100 / 100%, NHL 2026 87 / 62%. `mate_out` on Muse slates: NFL 54 of 82, NBA 211 of 214 team-games, NHL none.
- No leaf kept at 10% false discovery (`leaf_table.md`): routed to no split, parked for R&D.
- Cheap rows (mid 20c or less) as one group, bid+1c if filled: +3.8c [+2.2, +5.4], 1,242 rows, 618 games.
- Muse readers gained: NBA `lineups-*`; NFL `inactives-*` was already read, map corrected.

## METHODS
M9, M2, M1, Benjamini-Hochberg per table. Checked: post-decision files (test), unmatched names (2 misses, both aliased), PAM rebuild parity (266 = 266 NFL records at 10-01). Detail in `RESULT_W175_5.md`.
LIBRARY: nothing new

## TO RUN
No box key and no install. After 175.1 lands: wire `HOOK.md` (switch `PM_PROPS_CONTEXT`, classify it in `running_inventory.py`). `SportData` has no box loader yet; that is the first piece.

## OPEN FOR THE WINDOW
- Freeze or drop `PREREG_DRAFT.md` (H-PROPS-CONTEXT-1): 640 known cheap rows, about 320 games, for an 8c difference. NFL alone is slow; NBA needs its own props row writer.
- Candidates only: NFL cheap star (110 games at 10c) and underdog (57); both repeat earlier cuts.

## NOT VERIFIED
- Fills: bid+1c assumes every bid fills.
- PAM boundaries were fitted on seasons that include the scored ones.
- Usage trend is touches and scores, not snaps. NBA has type and availability only.
- Nothing ran on the box.
- `test_prepush_selects_data_tests::test_a_broken_data_file_or_a_leftover_marker_is_refused` fails here and on origin/main.
