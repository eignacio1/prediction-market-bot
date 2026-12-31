# Session Handoff — 2026-12-31T02:08:51Z (W188.1)

<!-- session-meta
task_id: W188.1
tier: STANDARD
timestamp: 2026-12-31T02:08:51Z
commit: 37eecf43
one_line_summary: W188.1: old vs new price race built, late news moves both, replay identical twice; second price still off, no result
gg_touched: GG-2223
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P3
gap_delta: none measured on the server; the race and its promotion rule exist (12_EXPLORATORY/price_race_188/SPEC.md)
travelled: NBA, NHL, NFL board cells get one score; late NBA and NHL passes now move both prices. EDM@WSH 12-28 late goalie: WSH win .567 to .599 old, .567 to .601 new; choices changed as shipped 0; if the new price led, model side differs on 98 NBA and 126 NHL markets, arm on 0. Next: baseball rows into the same score.
pattern_sweep: n/a (GG-2223 opened, not fixed)
surface_delta: 0 new jobs (price_race runs inside the installed results job; late second price is one step inside the two late passes)
-->

## RESULT
- Race built; not run on the server, so no sport has a verdict and the block is not finished (COMMON_RULES 6). Source: `12_EXPLORATORY/price_race_188/RESULT_W188_1.md`.
- Replay, identical twice (`REPLAY.json`): NBA 1,215 markets paired, 209 unpaired, old 17.75 new 17.56; NHL 336 paired, 1,472 unpaired, old 14.93 new 14.84 (lower is closer). NFL none. Both "too early". Unpaired means the first price had none.
- Late second price on the Mac: hockey 173 MB price, 152 MB rows. NBA late second not measured.
- Rule: NBA and NHL look at 75 and 150 games, first about the 10th game night after `PM_BOARD_SECOND_PRICE` is on; NFL at 48 and 96, 2027 about week 4.

## METHODS
Paired squared error per market, averaged inside a game, whole-game bootstrap, two fixed looks. Checked: unequal news, football racing the market against itself, early winners, sealed results. 20 rows match by hand.
LIBRARY: M9 - compare prices on the same ticker and row time, and average inside a game before across games.

## TO RUN
1. After merge, deploy and the second price on, one night later: `price_race_dryrun_read`, then `price_race_read`. No installs.

## OPEN FOR THE WINDOW
- Turn `PM_BOARD_SECOND_PRICE` on for NBA and NHL, or nothing is scored. `PM_BOARD_SECOND_LEADS` stays off until Wave 189.
- GG-2223: the morning settle reads sealed NBA prop results. Needs a fix and a call on 185.1.

## NOT VERIFIED
- Nothing on the server. NFL: no paired game; its new-margin file is read from code.
- NBA late pass moving both prices is proven by test only.
- Fail on main too: `test_turned_on_the_chain_has_one_runner_and_two_revivals`, `test_push_path_opens_a_draft_pr_with_every_fail_line` (this Mac).
