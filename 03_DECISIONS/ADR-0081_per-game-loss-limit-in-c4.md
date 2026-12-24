# ADR-0081: A per-game loss limit in C4

**Status:** PROPOSED (W176.6). Not in force. `_HARD_LIMITS` is not edited; the demo permit (`PM_ORDER_PERMIT`, default off) is separate from this.
**Date:** 2026-12-23 **Last reviewed:** 2026-12-23 **Pillar:** EXECUTION (E2)
**Relation:** closes, on acceptance, the gap GG-192 and ADR-0054 §5 describe: nothing sits between one ticket and the whole book.

## Context
C4 caps one event (`max_single_event_exposure_usd`), deployment and drawdown. One game is many events (spread, total, moneyline, each player
prop), so ten tickets can pass the event cap and lose together. About 462 bets a night behave like 81 independent ones (W173.5).

## Decision (proposed)
1. Unit: the game, as `slate_exposure.game_key` defines it, across every market, event and stream.
2. Measure: the loss in the worst 1% of simulated outcomes of all open legs of the game (`slate_exposure.game_worst_usd`). A pair with no measured
   link is treated as fully linked in whichever direction makes the loss worse. A leg that cannot be priced counts its whole stake and, if the
   game cannot be measured, no order.
3. Limit, derived, not copied: **L = the largest per-game worst-1% such that a full slate built from games at L has an expected shortfall
   (`slate_exposure.report`, same worst 1%) no larger than the daily loss limit, `MAX_DAILY_LOSS_PCT` x the bankroll at the time.** It is computed
   from the replayed night shapes (`order_permit_replay_read`) when real capital is considered, and recomputed when the slate shape changes. No
   dollar value is written here.
4. Fail closed: no book read, no price or no config means no order.
5. A frozen test's order is not exempt from a real-money limit. Real capital does not run a frozen test.

## Consequences
The demo value (5.00 USD, `order_permit_tests.toml`) is one demo event base applied to the game. It is a measurement setting, not this limit, and it
must not be carried to real money (GG-1935 is the same mistake in the other direction). A stream that does not pass through the limit cannot be part
of a real-money case.
