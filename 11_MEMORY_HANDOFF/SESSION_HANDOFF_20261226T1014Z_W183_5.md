# Session Handoff — 2026-12-26T10:14Z

<!-- session-meta
task_id: W183.5
tier: STANDARD
timestamp: 2026-12-26T10:14:00Z
commit: 7c79322
one_line_summary: W183.5: one view to many structures built; rule missed the bad-night bar (0.436 v cut 0.315 per unit); budget log OFF
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E2
gap_delta: none (nothing switched on; replay only, 12_EXPLORATORY/structures_183/RESULT_W183_5.md)
travelled: down (one game's joint to every line and pair) and across (same code NBA, NFL, NHL); no live cell decides differently; next: player-to-margin links, so props can join a game's budget
pattern_sweep: n/a (no live defect fixed; added the missing job_memory_fit row for PM_NHL_ENDGAME that the inventory regeneration surfaced)
surface_delta: 0 (one log-only switch, PM_ONE_BUDGET, OFF)
-->

## RESULT
**Bar not met.** 46 nights, NBA + NHL game lines, 1-in-100 loss per unit staked: today 0.399, `PM_SAME_GAME_DRAWS` cut 0.315, chosen 0.436 (`nights.json`). Bets a game 32.51 to 1.84; 596 structures a view. Mean bad night in units 181.6 / 71.5 / 10.4, worst 428.3 / 160.8 / 17.9; smaller only because less is staked. NFL (withheld picks, apart): 0.308 / 0.262 / 0.465, 42.9 to 2.37 bets.
Refusals: same bet twice 642,769; pair refused or untested 107,745; cost outside band 18,108; same opinion 1,329; near-certain pair 338. Three games (`games.json`): NBA 110 to 1, NFL 78 to 2, NHL 15 to 3. All NBA and NHL player structures refused: no player-to-margin link.

## METHODS
Declared rule, no fitting, no result column read (M6, M8, M10). Choosing and scoring draws use different seeds but one copula, so this is risk shape, not profit.
LIBRARY: M8 - fewer, same-leaning legs raise bad-night loss per unit; the variance cut beat structure picking here.

## TO RUN
Nothing. `PM_ONE_BUDGET=log` needs the operator's approval and a box memory reading.

## OPEN FOR THE WINDOW
- `PM_SAME_GAME_DRAWS` (OFF) beats both books on this measure; turning it on is not this block's call.
- Player-to-margin is unmeasured for NBA, NHL, NFL passing and receiving.
- Five streams keep their own caps.
- `RUNNING_INVENTORY.json` was regenerated and picked up other waves' entries; possible merge conflict.

## NOT VERIFIED
Nothing run on the box. No combo venue quote, so multi-leg is listed and never chosen. Fill depth not read. `picks_from_choices` has seen no real choices file. Stored engine draws not used. Local numpy 2.4.6 (CI pins below 2.0). Prepush dropped 79 tests of modules that read a changed file.
