# W135.2 handoff — PAM archetypes as candidate router splits (flag OFF)
vision_pillar: DEPTH D5(b) NBA + D6 layer 3 (PAM as a candidate split, unjudged). surface_delta: +0 runtime (library + flag, default off). pattern_sweep: filter_supply only; no other adapter touched.

## Built
- `decision_trees/pam_splits.py`: one adapter over any `pam/schema.py` record set (PIT: effective_from <= D < effective_until and recorded_at <= D). Families map for NBA; identity for NFL (test reads NFL PIT records).
- `filter_supply.py`: `FilterSupply(pam=, pam_inputs=)` + `_with_pam`, only reached when `PM_PAM_SPLITS` is on. Adds keys only; never raises.
- Candidates per cell: SPREAD/GAME `pam_lineup_mix@side`; TOTAL/TEAMTOTAL `pam_lineup_mix@total`; PTS/REB/AST `pam_player_x_opp@player`.
- Registered in code (`PAM_CELLS`), NOT in `filter_splits.json`: that file holds scored entries and none exist; lookups are `untested` (cannot change an arm). Test pins no pam entries there.
- PREREG `12_EXPLORATORY/pam_splits/PREREG.md` + `judged_n.py`; HYPOTHESIS_DOCTRINE row H-DEPTH-PAM-7. Judged n at 3c: 1,717 games/side leaf, 1,073/total leaf, 716 player-games/prop leaf. Modal: NOT YET JUDGED through 2026-27.
- Tests `tests/test_pam_splits.py` (PIT, NFL shape, flag-off == nba_adapter, router_fields flag off == pre-change, flag on keeps arm).

## Router hook for the window (W135.3)
None needed to log. To let a PAM leaf ever move an arm: score it, then add kept entries to `filter_splits.json` (existing kept rule). Wire a point-in-time roster/minutes provider into `FilterSupply(pam_inputs=...)` and ship NBA PIT records to the box (gitignored); without them every leaf is `unknown`.

## NOT verified
- Full test suite (only PAM, filter-supply, leaf-map, router, candidate-arm tests ran green; `tests/test_silent_arms_coverage.py` fails at collection, also with my changes stashed). A broader `-k` run was still in the background.
- No real NBA PIT records or roster provider exercised (synthetic records only). Judged-n rows/game and ICC are assumed grids.
- D5(b) NBA before/after not recomputed (`scripts/distance_to_optimum.py` not run).
- Not pushed, no PR, no VPS action.
