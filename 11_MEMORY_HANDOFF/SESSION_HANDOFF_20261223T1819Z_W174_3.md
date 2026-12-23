# Session Handoff — 2026-12-23T18:19Z

<!-- session-meta
task_id: W174.3
tier: MICRO
timestamp: 2026-12-23T18:19:00Z
commit: 95cd9b0
one_line_summary: W174.3: first-scorer boards are not exclusive in settlement; board seller at the ask not clear of zero on 36 judge boards
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2
gap_delta: one exploratory verdict (DESK-EXCL-BOARDS, not shown, parked); no registry change
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/exclusive_boards/RESULT_W174_3.md`, `tables.json`, `season_boards.json`.
- **Exclusivity not proven.** 3 NFL boards paid two yes lines; fair-price settlements put 184 of 393 NFL and 469 of 1,212 NHL boards over $1.
- Sums at 2 h, medians bid/ask: NFL 0.60/1.14, NHL 0.02/1.25.
- Bids beat $1 plus fees on 1 of 79 boards (26FEB08SEANE), +8.6c to +13.3c a set; proven size **$0**.
- Seller at the ask, 36 judge boards: **last in line +10.5c [-35, +52]** ($80 on $756); first in line +16.7c [+3.6, +30] ($461 on $2,761). Bar not met. Hitting bids: -35c [-64, -8].
- Dollars a night at 100 a line: NFL $18 to $54, NHL $0 to $87.
- Season boards: no board's bids beat $1 plus fees.
- Calls: about 3,554 of 3,600.

## METHODS
M7/M6/M3/M4: settlement sums read first; real-print replay with best and worst queue; 90% bootstrap clustered by board; no de-vigging. Failure modes checked: quotes from different moments, fills not being the board, lines paying outside one winner, one-board concentration (the 20c+ flow bucket is 88% one board).
LIBRARY: M6/M7 - first-scorer boards are not exclusive in settlement: sum settlement_value, not result=="yes"; maker fees differ by series.

## TO RUN
Nothing.

## OPEN FOR THE WINDOW
- `money.fee` has no KXNHLFIRSTGOAL row and charges a maker fee the venue's series record says is absent. Low; matters only if NHL scorer offers get scored.
- Two candidate pre-registrations, not drafted: offers resting from 6 h (+42c [+7, +76], a secondary cut); longshots under 10c only.

## NOT VERIFIED
61 of 140 boards never pulled; queue position and depth; candle quotes up to 6 h old; schedules and raw pulls are local, not committed.
