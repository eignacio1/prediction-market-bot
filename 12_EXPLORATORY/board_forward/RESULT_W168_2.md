# W168.2 — first forward score on rows the bot logged itself (DESCRIPTIVE, REPORT ONLY)

2026-12-21. Code: `scripts/board_ledger_settle.py` (settlement copies), `forward_score.py` (this folder). No route is changed by anything here.

## State: no forward number yet
No board challenger ledger exists on the machine this was built on, so **0 rows were settled and 0 scored here**. Any logged rows are on the box.
`scripts/run_board_challenger.py` is registered as never scheduled, so the box ledger holds only what manual runs wrote, possibly nothing.

To get the numbers, in order: box keys `board_ledger_settle_run`, `board_ledger_settle_read`, `board_forward_score_read`. The third prints the table.

## What the table will hold (fixed before any row was seen)
- One row per market: the latest logged row before the game start stamped on its draws. Rows with no stamped start are dropped and counted.
- Per sport × series: engine (`anchored_p`, the price 167.4 called the engine) vs generic vs the logged mid; log loss, Brier, 90% game-clustered
  bootstrap (b = 2000), games and legs. Raw engine log loss beside it. All cells are compared on the same rows.
- Generic for game lines = 167.4's stand-in, anchored to the logged bid/ask of the same tickers in the same run. Combos use the logged stand-in joint.
  Player rungs have no stand-in: the routed prop shape is shown in that column and labelled "shape" (it is sometimes the engine itself).
- Dropped: H-POOLED-1's spread and puck line games from 2026-12-14 (their results are never requested). Period spreads are dropped too.
- DESCRIPTIVE: no family has a registered judged n for this score.

## How it will compare with 167.4 (`../board_anchor/RESULT_W167_4.md`)
- Same stand-in, same log loss, same interval method. 167.4 rebuilt prices from the archive after the fact; this reads what the bot wrote at the time.
- **Moneyline differs:** 167.4 held the moneyline out of the anchor. The runner's anchor includes it, so a logged moneyline `anchored_p` sits close to
  the mid by construction, and e − m there says little. Read `e raw` for the moneyline. Main spread and total rungs are anchored the same way in both.
- 167.4's horizon is fixed per game; this takes whatever time the last manual or scheduled run happened.
