# Session Handoff — 2026-12-23T17:38Z

<!-- session-meta
task_id: W174.5
tier: STANDARD
timestamp: 2026-12-23T17:38:00Z
commit: 263cdfd
one_line_summary: W174.5 ranked 234 Kalshi families by dollars; NHL player props 0 to 565 rows in dry run, switch OFF.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B1, B4
gap_delta: none (B1 and B4 unchanged; NHL player rows 0 to 565 in a dry run only, 12_EXPLORATORY/breadth_by_dollars/out/dryrun_on.json)
pattern_sweep: accented player names not matching Kalshi codes (found in this block's new code, fixed in player_layer_v1.kalshi_codes, both spellings); no sweep of other sports' name matching
surface_delta: 0
-->

## RESULT
- **Ranking** (`12_EXPLORATORY/breadth_by_dollars/BREADTH_W174_5.md`, `ranking.csv`): combos about $100M/day on the tape; no engine prices the cross-game kind. 197 of 234 rows are not in the registry ($20.5M/day).
- **Top ten to build:** NFL TD, receiving yards, rushing yards, receptions; NHL points; NHL goals and assists; NBA PRA; NFL pass TDs and rush attempts; first-half spread and total (needs period draws); NHL team total.
- **Of 91 unbuilt:** build 24, drop 18 (winning margins; NFL completions, interceptions, attempts, rush+receiving), 14 game-line bands last, 11 combos out of the build order, 24 MLB to March.
- **Missing from registry:** second combo series, first-half and quarter lines, NHL player props, champion futures, first scorer, PROT variants.
- **NHL fix:** rows 0 to 565 on five October games; team draws unchanged; peak memory 149 to 226 MB (Mac). Switch `PM_NHL_PLAYER_DRAWS`, default OFF. Model minus mid: goals -0.008, points -0.035.

- **What the bot does differently:** switch ON, NHL player prices are logged (no orders); if the fix fails, nothing changes.

## METHODS
M7 (dollars = contracts x price; buyer measured only where W172.1 sampled), M2 (W160.4 skater layer, no tuning), M9 (nothing after as_of; unmatched counted), M14 (price found under the leg's own key). Checked: contracts vs dollars, window stated, dropped names, off-path identity, Mac vs box memory.

LIBRARY: M7 - Kalshi /events returns most older settled MLB markets empty, so a zero there means unmeasured; combo dollars exist only on the trade tape.

## TO RUN
Nothing. No box key, no install.

## OPEN FOR THE WINDOW
1. NFL prop builds pay off only if built early: regular season ends early January.
2. Before `PM_NHL_PLAYER_DRAWS` goes on, stop `price.py` pricing combos with NHL player legs (GG-2155).
3. PDTP assessment stops breadth builds serving neither T1 nor T3; the build order is coverage, not a profit claim.
4. Edited outside the ownership table: `board_draws/box_sources.py`, `scripts/running_inventory.py`. `board_draws/legs.py` still says `players={}`.

## NOT VERIFIED
MLB dollars; assists and saves against quotes; box memory with the switch on; a non-holiday week; OT goals' share of the low bias; fee table for unlisted series; meaning of `taker_side` on combos; fill odds; hours estimates. `test_project_served_with_back_link_and_cached` times out here on this branch and on origin/main (pre-existing).
