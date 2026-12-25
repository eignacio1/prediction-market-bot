# Session Handoff — 2026-12-25T21:24Z — W181.8

<!-- session-meta
task_id: W181.8
tier: STANDARD
timestamp: 2026-12-25T21:24:00Z
commit: 1513204
one_line_summary: W181.8 MLB morning price built: lineup beats same-nine (7.41 vs 6.82 of 9); new rates miss the shift, shift ships
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (MLB)
gap_delta: MLB engine could price no future game -> prices a slate with no posted lineup (12_EXPLORATORY/mlb_181/slate_2026-06-28.json); not scheduled
pattern_sweep: n/a (no defect on main fixed)
surface_delta: 0
-->

## RESULT
`12_EXPLORATORY/mlb_181/RESULT_W181_8.md`; third look at 2026.
- Starters named right: 7.41 of 9, same nine as last time 6.82 (bar met). Spots within one: 5.85 against 6.23 for the last same-hand nine (model worse).
- Hit 1+ bias: 180.4 +.0108, level shift +.0070, shipped (180.4 + shift) +.0044. Strikeout 1+: +.0159, +.0065, shipped +.0077.
- New rates against the level shift: not clear on either (bar missed). The shift ships.
- A morning price loses .0008 (hit 1+) to .0015 (strikeout 1+) log loss on hitters; no clear loss on games (measured under the new rates).
- Cut-off check on the 2026-06-28 slate: exact.

## METHODS
M2 (starts and length before rates, refitted shrinkage), M1 (bias and log loss by line), M6 (whole lineups simulated; team totals not re-checked), M10 (frozen hashes, cut-off test). Checked: same-day information, early season, starters off the list, doubleheaders.
LIBRARY: M2 - when who plays is unknown, price across draws and report the loss against knowing it; here it cost hitters more than a rates refit gained.

## TO RUN
None. No box key, no install. March commands: `scripts/run_mlb_challenger_2027.py morning` and `posted`.

## OPEN FOR THE WINDOW
- March list is in the result (all due 2027-03-18): daily lineup routes and future-date games into the runner, team ratings as of day, scheduling.
- EXP-MLBCH27 draft covers version 1; the operator decides which version's hitter lines it freezes.
- R&D: declare new rates, last-three-starts length and same-hand batting spot as one new version.

## NOT VERIFIED
- Lineup and starter routes from the server; server time and memory.
- Kalshi contract terms PDF not read in full.
- The shipped morning price was not scored against the final price; team totals in the scenarios not checked.
- No injury or roster list is read.
