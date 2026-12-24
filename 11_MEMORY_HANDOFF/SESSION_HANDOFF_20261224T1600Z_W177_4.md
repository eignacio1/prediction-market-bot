# Session Handoff — 2026-12-24T16:00Z — W177.4

<!-- session-meta
task_id: W177.4
tier: STANDARD
timestamp: 2026-12-24T16:00:00Z
commit: 55654d3
one_line_summary: W177.4 paper stake by evidence built, default OFF; passes its rule but loses in every planted world (floor)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: D6 layer 6 (risk / sizing), paper only
gap_delta: none
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 running components; +1 switch PM_PAPER_STAKE (default OFF, classified)
-->

## RESULT
Rule: an unproven routed pick gets the $1 floor, an unrouted one nothing; a leaf positive on unseen games gets a fraction of Kelly on its shrunk edge (5x floor only if judged forward plus two agreeing reasons); $5 a game and $100 a night at the worst 1%, on $1,000 paper.

2,000 seasons per world, mean P&L $ (flat / plain Kelly / half / rule), `12_EXPLORATORY/paper_stake/WORLDS.md`:

| world | P&L $ |
|---|---|
| fair | -2510 / -782 / -538 / -235 |
| +2c | -2240 / +209 / +92 / -189 |
| +4c | -1995 / +4772 / +1314 / -125 |
| wrong leaves | -2507 / -797 / -554 / -241 |

Declared pass rule: PASS, but hollow. The rule loses everywhere; without the floor it makes +$175 at +4c (unplanned diagnostic). NBA real history: flat -$450, rule -$403 (`HISTORY.md`). Best leaf: NFL spread T3 80c+ price down, ride, JUDGED, paper $4. Detail: `RESULT_W177_4.md`.

## METHODS
Shrunk edge with a price-floored standard error, Kelly times a certainty factor times a ruin-derived fraction, then correlated limits; SPEC committed before code. Checked: winner's curse (separate fit/unseen/forward draws), win-heavy leaves, many strikes on one game, placed order unchanged with the switch on.
LIBRARY: M8 - a floor stake on unproven bets can swamp the sizing rule; compare against flat through the same limits and report the floor's cost separately.

## TO RUN
Nothing. No install, no box key; the switch stays OFF.

## OPEN FOR THE WINDOW
- Should unproven picks carry $1 on the paper book? Changing it needs a new pre-registered run.
- $10 tickets are impossible under the $5 game limit; raising it is the operator's call.
- `reasons` (W177.2) is not on this branch; check the larger-ticket path in the joined run.

## NOT VERIFIED
- Prices are touch plus fee, not fills. Reader never run on a box log.
- Shadow ledger rows do not carry the fields. NBA history leaf ids differ from serving ids (saved slate reads all measuring).
- Decay status of the best leaf. Simulated night density against demo volume.
- `test_prepush_selects_data_tests.py::test_a_broken_data_file_or_a_leftover_marker_is_refused` fails on origin/main too (PRE-EXISTING).
- `test_generate_project_state.py::TestProjectRoute::test_project_served_with_back_link_and_cached` also fails on origin/main (PRE-EXISTING).
- Prepush cut 91 tests of modules that read a changed file; those did not run.
