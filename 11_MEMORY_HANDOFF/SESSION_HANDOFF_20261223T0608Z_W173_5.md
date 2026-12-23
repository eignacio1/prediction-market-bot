# Session Handoff — 2026-12-23T06:08Z — W173.5 same-night tail risk

<!-- session-meta
task_id: W173.5
tier: STANDARD
timestamp: 2026-12-23T06:08:00Z
commit: f5b3d2e
one_line_summary: W173.5: a 1-in-100 night is 1.68x what sizing assumes; same-game cut built behind PM_SAME_GAME_DRAWS (OFF)
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: risk half of SW-12 goal 4 (no E1..E3 value measured)
gap_delta: none
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 (one default-OFF switch, no cron, service or workflow)
-->

## RESULT
`12_EXPLORATORY/slate_risk/RESULT_W173_5.md` (from `out.json`, `dollars.json`; EXPLORATORY, no outcome read).
- 462 armed bets a night (NBA, NHL game lines, 46 nights) are worth about 81 independent ones.
- 1-in-100 night at 1 unit: 108 assumed, 182 measured (1.68x). Swing 2.35x.
- Switch on: swing 30.0 against 33.6 assumed, on about half the stake.
- phi is 0.90 or more on 0.90% of same-game pairs, so `MERGE_PHI` rarely binds.
- At $20 a bet the largest game is $2,227 ($1,065 on), over the $1,000 per-game cap.

## METHODS
M6, M8, M9: two latent normal factors a game fitted to price ladders, 20,000 draws a night. Checked: marginals stay the market's; no tail dependence in a Gaussian copula (stress case 187 units); ladder fit is in-sample.

## TO RUN
Nothing. No box key, no install.

## OPEN FOR THE WINDOW
- Turning `PM_SAME_GAME_DRAWS` on is the operator's call. At $1 it mostly skips duplicates (contracts round to at least 1).
- GG-192 stays OPEN: C4 still has no per-game limit. Limit changes need an ADR revision.
- B-184 is partly answered (same-game measured; cross-game factor assumed). I did not edit the backlog.
- Props are unmodelled, so props risk is understated.

## NOT VERIFIED
- Order logs: the figures are what today's router arms, not what was ordered.
- Whether one ticker is ordered twice at two times (6,064 repeats armed; I found no per-ticker check).
- Live demo cap setting and NFL per-leaf scope on the box.
- The switch in a live run.
- Market depth.

## PARKED 2026-12-22 (operator closed the laptop; delete this section when resumed)
Not pushed, no PR, claim open. Expert sheet committed. Left: (1) `PYTHONPATH=src python3 12_EXPLORATORY/slate_risk/es.py` (stopped before it wrote es.json); (2) add ES and the pro-rata haircut to RESULT; add the METHODS review and `LIBRARY: M8 - ...` lines here; (3) fetch and merge origin/main, prepush_check, push once, PR, session_landed_check, close claim.

