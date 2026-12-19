# PREREG DRAFT — H-EXEC-BACKFILL-POOLED-1: a pooled execution test on backfilled costs, calibrated monthly against demo

**DRAFT FOR EARL. NOT FROZEN. NO OUTCOME OF A SEALED POPULATION WAS READ.** Written 2026-12-18. **Last reviewed:** 2026-12-18. Rules: HYPOTHESIS_DOCTRINE Part I (I.6, B-198 pooled at split level), GG-527 (a backfill is not execution evidence).

## 1. Why
Demo gives ~35 fills a week against 310 per arm family (163.3): no arm family is judged this season. The backfill (W164.5) prices the same decisions against history, for every game, in weeks not seasons.
This test turns it into a **pooled, sequential, labelled** execution test whose own evidence is the monthly demo calibration, so a backfill that drifts from demo stops being trusted.

## 2. Unit and pooling
Pooled per arm family (RIDE, FADE, MODEL_FADE, MOMENTUM, POT_OF_GOLD) across sports and market families (the mechanism: "this arm crossing the touch / resting at it, after the fee"), leaves reported, never judged. Unit = game.

## 3. The measure (one, primary)
**H-EXEC-BACKFILL-POOLED-1.** For an arm family, mean net per contract after the exact taker fee, 1 contract at the archived far touch, game-clustered, > 0, one-sided alpha 0.05, sequential
(O'Brien-Fleming spending as H-DEMO-BOOK-EXEC-1 section 3), weekly, on decisions the router makes from the freeze forward. **Resting (sure) is secondary and reported as a range**, never the test.
Population = decisions outside every other frozen test's own population at the time (sealed.SEALS), or, where they overlap, read only through that test's look. n_target: derived from the measured per-game sd of the taker net at the first look, 80% power at +0.03; stated at the freeze.

## 4. Calibration gate (monthly, against demo)
First Tuesday each month: `exec_backfill_calibrate_read` on the month's orders. The test is READ only while, per arm family, **(a)** the LOWER-prediction agreement on resolved, decidable orders >= the level frozen at the first calibration (set from the first run, not guessed here),
**(b)** the over-fill share on resting orders is reported and the resting column is shown only with it, **(c)** the taker price gap (demo minus predicted) has a game-clustered interval inside +-1 cent. A family that fails the gate is "not told" that month; the number is printed, never dropped.

## 5. What it cannot say
Backfilled takers measure the cost of crossing history's book, not the demo's (GG-2073) and not a real book's: size at the touch for > 1 contract is `unknown_depth` unless sampled. Resting is a range and understates adverse selection.
Nothing here licenses a family, loosens a guardrail or moves Kelly off 0.

## 6. Pre-registered modal outcome (before any row)
Most arm families do not survive taker costs (the fee plus the spread is ~3-5 cents against edges of ~1-2); the pooled interval spans 0 or sits below it for FADE and RIDE; at most one family (MOMENTUM, which filled 10.7% on demo) is told positive. Routing result: those families go to ride / no bet as takers in these leaves; hypothesis closed (H-EXEC-BACKFILL-POOLED-1, <family>, parked for R&D) only for the family that fails.
