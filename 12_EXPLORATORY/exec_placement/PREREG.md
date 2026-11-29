# H-EXEC-5 / EXP-EXECPLACE-001 pre-registration - does the placement challenger raise fill rate without costing net per filled contract? (W133.2)

**Status:** FROZEN at commit of this file, before any challenger order exists. Challenger code: `src/prediction_market_bot/decision_trees/placement_v2.py`
(default OFF, imported nowhere). Demo only, Kelly 0 (Hard Rule 2). Written 2026-11-28 (SW-10).

## 1. Why (the cause read, not a guess)
Box read `results/20261129T0212Z_fill_cause_read.md` (3,848 post-epoch orders, 51 books; E1 = 258/3,715 settled-joined = 6.9%). Every resting order sat at
its own-side touch or one tick inside. In the sampled unfilled orders 385/400 NBA and 79/80 NHL saw NO public trade at or through the limit in the 60 s
life or the 120 s after. Moving 1-3 ticks inside met a print for ~0 of 160+ eligible orders. Fills come inside ~0.5 s or not at all (one fill in ~210
after 20 s). The cause is the market (no flow at our price, deep queue), not placement distance and not lifetime. Sampling is best-effort (trade fetch
unauthenticated, 40 per book, top 12 books): descriptive, not a verdict.

## 2. The challenger (arm B) versus the incumbent (arm A)
- A (incumbent): rest at the own-side touch, cancel at 60 s (ADR-0072).
- B: lifetime 20 s (first bin holding >= 99% of observed fills); edge arms only (FADE, MODEL_FADE) cross the far touch when own-side model p - far-touch
  price - exact taker fee (`quant/money.fee_rate`) >= 0; all other arms rest at the touch (offset 0 everywhere: measured flow gives no offset a positive gain,
  `best_offset`). Per-book table: `BOOK_RULES` in the module; each row carries its derivation.

## 3. Assignment and outcome
- Assignment by game: hash(game_id) parity, fixed in code before switch-on. Both arms get the same books and the same model edge; one game, one arm.
- Primary 1 (fill rate): filled orders / orders placed, per book and per sport. Primary 2 (net): net per filled contract after the fee actually charged,
  settled outcome, per arm x family x side. Unresolved is excluded, never counted as unfilled (fill_join rule).
- Pass: B's fill rate exceeds A's AND B's net per filled contract is not below A's by more than the margin delta = 0.02 per contract (non-inferiority,
  one-sided 0.05). delta derivation: about a quarter of E2 (+0.075, descriptive); a loss larger than that erases the whole measured margin.
- Held out: only orders placed after switch-on count. Judged per arm; game-clustered; BH q = 0.10 across arms.

## 4. Judged n (80% power, one-sided 0.05, z = 1.645 + 0.842, sd 0.5 per contract, design factor 2)
- Fill rate: detect +3 points over 6.9%: (2.487)^2 x (0.069x0.931 + 0.099x0.901) / 0.03^2 = 1,054 orders per arm, x2 clustering = 2,108 orders per arm.
  At ~175 orders a day (3,848 in ~22 days) split two ways, ~24 days.
- Net non-inferiority: n per arm = 2 x (2.487)^2 x 0.25 / 0.02^2 = 7,731 filled contracts, x2 = 15,462 per arm. At 7-10% fill rates that is
  ~150,000+ orders per arm: NOT judgeable pooled inside a year at today's volume. So net is read as an interval at every look and reported as
  "unjudged" until n; a challenger whose net interval excludes a loss > delta may be stopped early for harm (OBF boundary as H-EXEC-4). ESTIMATES.

## 5. Switch-on gate
Off until (1) H-EXEC-4's first look (2026-12-01) is recorded in `12_EXPLORATORY/edge_location/exec_fills/LOOK_1.md` (code checks the file exists), (2) the
operator approves ARM_PLACEMENT_V2=on by name, (3) W133.1's changes to arm_orders.py are merged so the wiring is a separate reviewed PR.
**Earliest possible switch-on: 2026-12-01 (after the look is written), realistically the week after.** Looks weekly, Tuesday 10:00 UTC, like H-EXEC-4.

## 6. What would change this
A later read showing flow at 1-3 ticks inside (best_offset > 0) updates BOOK_RULES in a new dated file, not this one. A losing look closes this test only
(parked for R&D), never a cell or arm.
