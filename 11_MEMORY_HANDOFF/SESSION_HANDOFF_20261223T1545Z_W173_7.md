# Session Handoff — 2026-12-23T15:45Z

<!-- session-meta
task_id: W173.7
tier: MICRO
timestamp: 2026-12-23T15:45:00Z
commit: bd7cb9d
one_line_summary: W173.7 luck test: a fair market arms 123.5 leaves vs the map's 113; under the recommended BH10 bar 0 of 113 pass
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2
gap_delta: none (simulation; no cell verdict issued). RESULT_W173_7.md
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/bet_selectivity/RESULT_W173_7.md`. All outcomes simulated; no real result read.
- A fair market: today's rule arms **123.5 leaves [111, 136]**; the real map arms **113**.
- Recommended rule: **false-discovery control at 10% (BH10)**, only positive score. Fair market: 0.33 false leaves a map. +2c world: finds 0.21 of 18, 0.32 false. +4c: 1.06 of 18.
- Real 113 on stored stats: **0 pass, 0 bets a night**. Runner-up (single-leaf 90%): 7 leaves, 24 bets.
- Games a leaf needs for a true 2c (80% power): ~1,100 tested alone at 90%, ~4,700 searched among 176 (BH10). Median leaf has **58**.
- Bets per game: **one**. Runner-up's 1-in-100 night goes from -$10.28 to -$4.11 at $1 a bet.

## METHODS
M4/M10: the real `route` procedure re-run on 2,000 fair and planted maps; rule picked on 20 slates, reported on 20. M6: game-clustered SE, run at half and double (capped, all contracts identical) correlation; same ranking. M1: `partial_pool`. `check_route.py` matches `route` leaf for leaf.

LIBRARY: M4 - simulate the map builder on a fair market before trusting an armed count; mean>0 arms ~124 of 365 leaves by luck.

## TO RUN
Nothing. No box key, no install, no switch.

## OPEN FOR THE WINDOW
- Refit trees (173.x) should pass this bar and report armed counts against a fair-market run of their own builder. `bet_rules.py` is reusable.
- The serving map is indistinguishable from luck on its fit numbers. It still places demo orders; this block changed nothing. **Operator 12-23: "Not an issue - bring it forward for proper analysis in the SW."** For the SW to analyse.
- 365 leaves over 535 games cannot find 2c: fewer leaves or a history prior.

## NOT VERIFIED
Stored fit means carry the old fee; per-arm games not stored; held-out 30% not simulated; model-fade arm simulated as a coin; 462 bets a night is taken from W173.5.
