# Session Handoff — 2026-12-26T09:10Z

<!-- session-meta
task_id: W183.3
tier: STANDARD
timestamp: 2026-12-26T09:10:00Z
commit: e8ebf5d
one_line_summary: 24 prop, parlay and team-total cells have choices; none armed; parlay price gap traced to engine joint; switch OFF
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH, DEPTH
gap_measure: B4
gap_delta: cells with scored choices among the 24, 0 to 24 (built, OFF; 0 armed; live rows unchanged) — 12_EXPLORATORY/player_choices_183/RESULT_W183_3.md
travelled: down to 24 cells (13 NBA props, 9 NFL player, NBA parlay, NHL team total); across 12 of them borrow NBA price ranges, marked. One real row, KXNBAPTS-26APR12ORLBOS-ORLWCARTER34-10 T2 - before NO_BET "no tested rule"; after (switch on) NO_BET "no leaf proven" with RIDE -9.1c, FADE -1.5c, MODEL_FADE -1.7c. Should go next to football prop quotes as they settle
pattern_sweep: exploratory write fence and whole-file-read check hit my new scripts; fixed in all four, prepush CLEAN
surface_delta: 0
-->

## RESULT
- All 24 cells have choices with all five arms. **0 leaves armed**, pot of gold included. 12 own data (NBA), 12 borrowed.
- 45 of 433 scored arms are above zero; none with a 90% lower bound above zero.
- Parlay: our joint said 25.7%, 36.8% hit (125 quotes, gap +11.1c [4.1, 18.1]). Market legs: +0.26c [-1.12, 1.86] on 1,635 other public tickets. Different tickets; cause is inferred.
- Pot of gold, buying 15c or under: props +1.0c (se 8.8, 26 games); game lines -3.5c to -7.9c; parlays +0.1c [-1.1, 1.5].
- Replayed night 2026-04-12: 251 rows, 251 got a choice, 0 changed arm.
- Source: `12_EXPLORATORY/player_choices_183/RESULT_W183_3.md`. This is passed and OFF: not finished.

## METHODS
M4 (pooling across the four stats, game-clustered errors, last 30% of games held out) and M6/M7 (parlay: legs against links). Checked: longshot rule from a few hot nights, parlay priced by multiplying, arm skipped as unlikely. 200 quotes matched box scores.
LIBRARY: M4 - a game-clustered error on a handful of games that all won is near zero; floor it at sqrt(p(1-p)/quotes).

## TO RUN
Nothing. No box key, no install. `PM_ONE_MACHINE_PLAYERS` stays off; its memory use is unmeasured.

## OPEN FOR THE WINDOW
- Turning the switch on changes only reasons and parlay pricing, not picks. Window's call.
- Accepted pair links look understated on pairs ticket buyers choose (+4.2c over 2,277 pairs, post-November). Refit candidate on earlier pairs.
- Low-priced props: 20-26% of 15-35c quotes have a YES bid of 5c or less. Resting orders there are untested.

## NOT VERIFIED
NFL and NHL rows not replayed (none in the quote file). The 125 quotes have no leg list. No second source on parlay settlement. The parlay log assumes T3 (ticker has no tip time). W122 table may include post-November games (read, not fitted). Nothing run on the box.
