# Operator digest, 2026-12-18, W163.5 (NHL prices)

- The NHL price builder used to refuse every game. It can now price them: I built and froze the NHL model fit and the pre-game inputs it needs.
- On my machine, a full 11-game night builds with nothing skipped, in about 9 seconds and well under the box's memory cap.
- Not finished: it has not run on the box yet. That needs the PR (#818) merged, then one box check after 04:00Z. Until then the gap stays "partly resolved".
- One thing for you: the training-window pre-registration draft (`12_EXPLORATORY/nhl_board_inputs/PREREG_DRAFT_NHL_FIT_WINDOW_1.md`) awaits your OK. No real money touched; orders stay off.
- Moves: DEPTH (NHL engine prices) and BREADTH (NHL families).
