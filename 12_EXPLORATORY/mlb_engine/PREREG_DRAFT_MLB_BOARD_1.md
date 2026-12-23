# PREREG DRAFT: H-MLB-BOARD-1, router(engine p) vs router(serving p), pooled across the four MLB game families (W160.3) - DRAFT FOR EARL, NOT FROZEN

**Last reviewed:** 2026-12-15. **Status: DRAFT.** Nothing here is frozen until it is approved by name (the window may approve under the 12-08 22:14 PT delegation; a change of
what *serves* a cell is Earl's). **No forward row was read to write this**; MLB is idle until the 2027 season and the numbers below come from the 2026 look-back store
(`RESULTS_W160_3.json`) and from arithmetic. Serves B-198 (unit of testing: split / mechanism level, pooled, sequential, decision date this season) and DOCTRINE §1.

## 1. The mechanism
**H-MLB-BOARD-1.** Replace only the probability fed to layer 1 of the existing router: the engine's draws (`mlb_engine.board_draws_v1`, park factors and bullpen fatigue
on or off as frozen below) instead of the serving MLB pre-game model. Same leaf map, same arms (ride, fade, momentum, pot of gold, no bet), same costs, same rows.
The test is whether **the route chosen with the engine's p earns more net per game, after costs, than the route chosen with the serving p**, pooled over
MLB_MONEYLINE, MLB_RUN_LINE, MLB_GAME_TOTAL and MLB_TEAM_TOTAL. It is a split-level test (which p the router sees), not a per-leaf test.

Out of scope here, deliberately: families with **no serving price** (batter total bases, home runs, strikeouts, RBI, starter strikeouts, first five innings) take the engine as
their first and only price under their own shadow PREREG at Kelly 0 (COMMON_RULES_W160 "fast lane"); the batter-hits ladder has a serving price (T4M-PROJ) and joins this test
only after 160.1's runner logs it. Nothing here changes what serves a cell.

## 2. Rule, unit, rows (to freeze)
- **Rows:** pre-game shadow rows of the four families with `start_time_utc` >= F (F = first 2027 regular-season first pitch, not yet published; **guard**: F is the first
  pitch after this file is merged and after 160.1's runner is ON, whichever is later). Dual-p routing records only (160.1's record carries both p and both routed arms for one row).
- **Position:** each route's own arm decision on the row; a row where either route says no bet contributes 0 to that route (it did not trade). Paper rows at the touch, **not fills**.
  Kelly 0, demo only, no order.
- **Unit: the game.** Per-game statistic = mean over the game's rows of (net of the engine-p route - net of the serving-p route), after the exact taker fee. A game with
  identical routes on every row carries difference 0 and is **counted and reported** (the share of games whose routes differ is a reported result, not a footnote).
- **Pooled statistic:** equal-weight mean of the per-game differences over games with at least one row where the two routes differ.
- Engine inputs stamped per row (`inputs_stamp`), including **lineup source**: the test requires `lineup_source = posted` (a pre-game feed). The 2026 backtest used as-played
  lineups (a stated small leak); **no decision may be taken on rows with `as_played`.** If no free posted-lineup feed exists by opening day this is a registered gap and the test does not start.

## 3. Power and decision dates (arithmetic, not a measurement)
Per-game sd of the route difference is **unmeasured** (no dual-p rows exist). The smallest |mean difference| per contract the game count can see at 80% power, one-sided 0.05
(about 2.5 x sd / sqrt(n), STEPBACK_W150_1's convention):

| per-game sd \ games with a differing route | 300 | 600 | 900 | 1,500 |
|---|---|---|---|---|
| 0.10 | 0.0144 | 0.0102 | 0.0083 | 0.0065 |
| 0.20 | 0.0289 | 0.0204 | 0.0167 | 0.0129 |
| 0.30 | 0.0433 | 0.0306 | 0.0250 | 0.0194 |

The sd is **replaced by its measured value from the first 100 differing games** before any boundary is fixed (a variance read, not a mean read), and the freeze records it.
**Calendar (estimate, unverified):** the 2026 store has 2,429 games over 187 days = 13.0 per day. If 70% of games have a priced row and half of those differ between routes,
300 / 600 / 900 differing games arrive about 2027-05-30 / 2027-08-03 / 2027-10-08 (counting from a 03-25 opener at 13.0 x 0.7 x 0.5 = 4.6 per day; 900 falls after the regular season): **so the decision date this season rests on a differing-game
share well above half; if the measured share is lower the test cannot reach 600 by September and is re-scoped to the family level before it starts, not stretched.**
Looks: three, at 1/3, 2/3 and the full planned n, Lan-DeMets O'Brien-Fleming-type spending as H-POOLED-1; boundaries computed by the same recursion at freeze.

## 4. What counts against it (stated, backward only)
The 2026 look-back (`RESULTS_W160_3.json`, `RESULT_W160_3.md`) is a calibration read of the engine against Statcast outcomes, not a net-per-arm read. It reports bias per family with
its minimum detectable size; where the engine's mean p sits off the realised frequency, a router that treats p as calibrated is mis-fed and the test is likely to route the
engine toward no-bet in those leaves. That is a routing result, not a stop.

## 5. Dependencies, costs, switch
160.1: the dual-p routing record, the one runner and ledger, one default-OFF switch with one memory line. This block builds no runner and adds no live component (surface_delta 0).
The window switches it on in its switch-on order once memory is green (COMMON_RULES_W160 rule 5). Nothing in `src/` here runs on the box.

## 6. Not decided here
Whether park factors and bullpen fatigue are on in the frozen test (the 2026 backward read says what they did; the freeze states the setting), and the final boundary values.
