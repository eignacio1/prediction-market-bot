# Session Handoff — 2026-12-25T06:28Z

<!-- session-meta
task_id: W179.2
tier: STANDARD
timestamp: 2026-12-25T06:28:00Z
commit: 9aca4fc
one_line_summary: W179.2: NBA prop filters fed again, minutes logged (OFF), order job :42 (install pending); minutes and opponent earn
gg_touched: GG-2175, GG-2184
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION, DEPTH
gap_measure: E1, D5(b)
gap_delta: E1 none yet (install pending); D5(b) two NBA prop factors pass held out as price terms, neither applied in a tree (12_EXPLORATORY/nba_props_179/JUDGE.json)
pattern_sweep: sport-label comparison (NBAENG) in filter_supply for_row, depth_for_row and PAM inputs fixed by one label map; candidate pick fixed 12-24 before this block
surface_delta: 0 (one cron line moved :47 to :42)
-->

## RESULT
12_EXPLORATORY/nba_props_179/RESULT_W179_2.md. Held out on 2025-26, 18,409 player-games (JUDGE.json), log loss vs the engine price:
minutes given who is out -.01207 [-.01301, -.01113], earned; opponent on top -.00057 [-.00071, -.00043], earned, small; player type
-.00020, Holm p .17, and crew +.00001, not earned (both hypotheses closed, parked for R&D). Money on 1,464 past quotes, 127 games
(MONEY.json): net per bet engine -2.1c, plus minutes -2.5c, plus opponent -1.6c; no paid side detected (smallest visible 4.2-4.7c).
Order job at :47 misses 561 of 778 games left, at :42 none: about 37 a week. Filter supply now reads NBAENG rows.

## METHODS
M12 (one prop end to end, ONE_PROP.md; scripts/nba_prop_slate.py), M2 (minutes first), M4 (four filters, Holm), M10. Fit frozen
(FIT.json) before judging; game-clustered; point-in-time injury report 4 h before tip; frozen candidate takes filters=None, tested.
LIBRARY: M12 - a row label written by one engine (NBAENG) can silently empty every filter that compares the sport; assert real values on a saved slate.

## TO RUN
1. Read the :39 props row job's run time on the box; it must end before :42.
2. props_arm_orders_install (needs Earl's approval by this name). Proof: props_arm_orders_counts_read shows orders on an on-the-hour tip.
3. PM_PROPS_CONTEXT=on, then PM_PROPS_TONIGHT=on, in deploy/demo_fill.env. Proof: context and tonight.exp_min on NBA prop rows.

## OPEN FOR THE WINDOW
- Minutes and opponent earned as price terms: a tree split or an engine change is a dated step (the engine change moves EXP-047 probabilities).
- Opponent term needs live field-goal attempts / shot locations in the box store.
- No bar check of "80% of props per filter" for crew: no runtime referee source, left off.

## NOT VERIFIED
- Run time of the :39 job; the box fetching the injury report; no order seen since the label fix.
- tests/test_generate_project_state.py /project route times out here and on origin/main (GG-2184).
- Two test files cannot collect on this Python (CI covers); prepush cut 173 tests of modules that read a changed file.
