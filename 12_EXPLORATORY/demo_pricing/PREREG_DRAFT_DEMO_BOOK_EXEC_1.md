# PREREG DRAFT — H-DEMO-BOOK-EXEC-1: demo orders priced off the demo book, E1 / E2 / E3 per arm family, pooled, sequential (W162.4)

**DRAFT FOR EARL / THE WINDOW. NOT FROZEN. NO OUTCOME, SETTLEMENT, PRICE OR P&L OF A DEMO-BOOK ORDER WAS READ OR JOINED.** Written 2026-12-18. **Last reviewed:** 2026-12-18.
Required by the operator's 2026-12-09 ruling (`DECISION_DEMO_PRICING.md`): orders priced off the demo book are a NEW population and need their own PREREG before they are judged. `DEMO_BOOK_PRICING=demo_book` went ON
2026-12-17 (#808; commit 2e7660e at 05:28Z; operator 12-16 20:57 PT "Yes do it"). Rules: `HYPOTHESIS_DOCTRINE.md` Part I (I.6 unit of a new forward test, B-198). Reader: box key `demo_book_funnel_read` (counts only).

## 1. Population (what is judged, what is not)
- **Judged:** every order whose log row carries `book_at_submit.book_source = "demo"`, from the first demo-book row (`T_flip`, the first row `demo_book_funnel_read` finds in either order log; fixed in the freeze commit)
  forward. Paths: router arm orders, NBA prop orders, shadow flat-stake and paper-trader orders (every path that calls `demo_fill_policy.decide`). Production is never a fallback, so a production-priced order cannot be in it.
- **Arm family** (the pooling unit, section 3): RIDE, FADE, MODEL_FADE, MOMENTUM, POT_OF_GOLD (the router's arms; MODEL_FADE is its own family as in H-EXEC-4's Look 3). Prop orders and flat-stake orders are counted and
  reported as their own families (`props`, `flat`) and are judged only when they reach the same n.
- **Not judged:** orders before `T_flip` (production-priced; they stay H-EXEC-4's). Skips (`demo_book_empty`, `demo_book_read_failed`) are not orders: they are counted per night as the funnel's own number, never imputed.
- **Separate from H-EXEC-4, which stays exactly as frozen.** This draft does NOT take any row after the flip out of H-EXEC-4. H-EXEC-4's population rule (post-epoch arm orders with a fill after 2026-11-20T20:00Z) still
  admits post-flip fills, so **the two tests overlap on post-flip fills**. They are never pooled; every look reports the overlap count. **Decision 2026-12-18 (operator delegated to the window): H-EXEC-4 is NOT cut at the flip**; the overlap is reported, never pooled.

### 1b. Placement as its own population label (W163.3 DRAFT EDIT, 2026-12-18, for Earl; the 162.4 draft is not frozen, so this edit is allowed)
`DEMO_BOOK_CROSSING=edge` (built OFF, W163.3) adds a taker branch: an edge arm (FADE, MODEL_FADE) crosses the demo book at the far touch when `own_p - far_touch - taker_fee > 0` (strict) and the far touch shows a known size > 0; otherwise it rests at
the touch as today. While the switch is ON every demo-book order row carries `demo_placement` = `taker` or `resting` (absent when OFF; an order with no label is `resting` by construction, since only the OFF stream exists before the flip).
- **Judged populations are (arm family x placement), never pooled across placement.** A taker's fill is chosen by us, a resting fill is chosen by the counterparty: the E2 and E3 meanings differ (a taker has no adverse-selection term to estimate; a rest does),
  so pooling them would average two different mechanisms. `taker` includes the router's earned-leaf taker (`placement = earned_leaf_taker`), reported as its own sub-line.
- **`T_cross`** = the first row carrying `demo_placement`, read from the log like `T_flip` and fixed in the freeze commit. Orders before `T_cross` are `resting`. No row is re-labelled afterwards.
- **E1** is reported per placement: fills per order, with the far-touch size bucket for takers. A crossed order that finds the far touch short of its contracts is a partial fill, counted as filled, with `partial` flagged from the fill rows.
- **E2** (the one test) is per (arm family x placement); a taker's fee is the taker fee (`fee_cost_dollars` from the fill record, else the schedule's taker fee), a resting fill's the maker fee, as section 2. n_target is the section-3 number for each population separately.
- **E3** is estimated for `resting` only. For `taker` it is not defined (the order fills when it crosses); the taker line reports the counterfactual win rate of orders the branch would have crossed but did not (switch OFF rows), labelled COUNTERFACTUAL, no verdict.
- **Selection note:** the branch crosses only where the model's edge pays the cost, so a taker population is selected on the model's own edge. Its E2 is a test of that edge paying after costs at the far touch, not of "crossing" in general.
- The branch's three thresholds (strict `> 0`, far size known and > 0, edge arms only) are fixed in code (`demo_fill_policy.crossing_plan`) and are not tuned on this population.

## 2. The three measures (one per question E1-E3), all per arm family
- **E1, fills per order against the book the order met.** `filled orders / orders sent`, a filled order = one the venue shows >= 1 fill row for (authenticated `/portfolio/fills`, joined on `order_id`). Reported with the book it met:
  `own_touch_size` bucket (0-10, 10-50, 50+) and spread at submit, from `book_at_submit`. **Estimation, no verdict:** the 90% interval half-width for a rate p is 1.645 x sqrt(p(1-p)/n); n = 271 orders gives <= 0.05 at any p.
- **E2, net per fill after the fee charged. The ONE test (primary).** Per contract: `won - fill_price - fee_per_contract`, the fee the fill record carries (`fee_cost_dollars`), else the exact schedule fee for that fill's
  maker / taker flag (`join.fee_of_fill`), as H-EXEC-4 section 2; rows that fell back to the schedule are counted. Unit = game (`event_ticker`). Void / unsettled counted, never imputed.
  **H-DEMO-BOOK-E2.** For an arm family, pooled across its sports, families and leaves, mean net per filled contract > 0 after costs, game-clustered, one-sided alpha 0.05, sequential.
- **E3, win rate on fills vs non-fills (adverse selection).** Among settled orders of an arm family: `P(the order's side wins | filled)` minus `P(side wins | not filled)`. A non-fill's outcome is COUNTERFACTUAL (the contract it
  would have bought, settled): labelled so everywhere (GG-527 spirit: not a fill, not P&L). Game-clustered 90% interval; **estimation, no verdict**; a negative difference (fills win less than non-fills) is adverse selection.
Brier / log loss are not part of this test.

## 3. Pooling, boundary, power
- **Pooled per arm family** (B-198: the mechanism "rest at the touch of the demo book", pooled across the family's leaves, sports and market families; family is the unit, leaves are reported never judged). Sequential:
  weekly Tuesday 10:00 UTC (as H-EXEC-4), first look after >= 7 days of orders, a skipped look is reported. **O'Brien-Fleming** (`multiplicity.spend_obrien_fleming`), total one-sided alpha 0.05, information
  t = fills / n_target, the spent alpha at each look applied (conservative for correlated looks). Partial pooling, control variate and the CLV secondary are H-EXEC-4 sections 3 and 5 unchanged and NOT re-fit here; the
  control variate's isotonic map stays fit on pre-cut H-EXEC-4 fills only.
- **n_target for E2** (80% power, one-sided 0.05, sd 0.5 per contract: the H-EXEC-4 number, a coin's; the demo-book sd is not measured): effect +0.10 -> 155 independent fills, **310 with the game-clustering factor 2**;
  +0.05 -> 619, **1,238**; +0.03 -> 1,718, 3,436. The design factor 2 is an assumption until the forward intra-game correlation is measured.
- **Decision date (rule):** an arm family is judged at the first look where its fills >= 310 (detectable +0.10); a smaller effect is "not judged" at that look and the document says so; the look at 1,238 fills judges +0.05.

## 4. Orders and fills per week — DERIVED from arm orders BEFORE the flip (no full night since the flip exists; labelled derived, not measured)
Source: `order_attribution_read` of 2026-12-09 (`BOX_TASKS/results/20261209T0514Z_order_attribution_read.md`), arm orders sent per day x sport x family x arm, 11-18 .. 12-08 (21 days = 3 weeks, NBA 6,924 + NHL 1,740; no NFL
orders in it), all production-priced. Cross-check, `e1_restated_read` 12-17: local arm-order log, 11-18 .. 12-15, 2,943 / 2,540 / 3,181 / 3,143 orders a week.
| arm | orders in 21 days | orders per week | fills in those 21 days | pre-flip fills per order (DESCRIPTIVE, production-priced) |
|---|---|---|---|---|
| RIDE | 2,492 | 831 | 38 | 1.5% |
| FADE | 1,751 | 584 | 79 | 4.5% |
| MODEL_FADE | 2,353 | 784 | 59 | 2.5% |
| MOMENTUM | 2,068 | 689 | 222 | 10.7% |
| all four | 8,664 | 2,888 | 398 | 4.6% |
The demo-book population cannot be forecast from these: ON turns an order into a skip whenever the demo book is one-sided or empty (`demo_book_empty`), and the retention (share of candidate orders that still place) is
unknown until `demo_book_funnel_read` has run. **Scenario arithmetic (orders per week x retention r x fills per order f), weeks to n = 310 fills, then to 1,238:**
| arm family | orders / wk before the flip | r 0.5, f 2% | r 0.5, f 5% | r 0.5, f 10% | r 1.0, f 5% | r 0.1, f 5% |
|---|---|---|---|---|---|---|
| RIDE | 831 | 37 wk (149) | 15 (60) | 7 (30) | 7 (30) | 75 (298) |
| FADE | 584 | 53 (212) | 21 (85) | 11 (42) | 11 (42) | 106 (424) |
| MODEL_FADE | 784 | 40 (158) | 16 (63) | 8 (32) | 8 (32) | 79 (316) |
| MOMENTUM | 689 | 45 (180) | 18 (72) | 9 (36) | 9 (36) | 90 (359) |
| all four pooled (reported, not the unit) | 2,888 | 11 (43) | 4 (17) | 2 (9) | 2 (9) | 21 (86) |
Cells = weeks to 310 fills (weeks to 1,238 in brackets). Reading: if half the candidate orders still place and 5% fill, each arm family reaches 310 fills in 15 to 21 weeks (early April to mid-May 2027, so FADE and MOMENTUM land after the NBA and NHL regular seasons end); at 10% retention nothing
is judged this season. NBA and NHL regular seasons end in mid-April (ASSUMED), NFL's in February, so a slower pace than r 0.5, f 5% means "not judged this season" for that arm family, printed at the look. The first
real numbers replace this table at the first look (section 6).

## 5. Pre-registered modal outcome (P3, written before any row)
Two things at once: (1) **E1 comes in well under the pre-flip 4.6% for the arms that rest at a thin touch**, and the funnel shows a large share of candidate orders lost to `demo_book_empty` (GG-2073's cause was thin demo
books); (2) **no arm family reaches 310 fills before the first two looks**, so E2 reads COLLECTING with an interval that spans zero. Reason: ~2.7 fills a day were landing in the three weeks before the flip, and the flip removes orders
(skips) before it adds fills. A "result" here is mostly a rate: how many orders the demo book will take.

## 6. Preconditions and what runs when
1. `demo_book_funnel_read` (box key, read-only, counts only) runs after 04Z on 2026-12-18 and then daily to the first look: it fixes `T_flip`, prints orders / `demo_book_empty` / `demo_book_read_failed` / filled orders /
   taker share per night, and replaces section 4. It joins no outcome column. The window runs it; the freeze commit names its `T_flip` and the first nightly numbers.
2. Look 1 reads nothing but counts and E1. E2 / E3 are first read only at a look where an arm family has >= 10 settled fills in >= 5 games (H-EXEC-4's cell minimum).
3. Frozen before the first read: this document, `scripts/demo_book_funnel_read.py` and its test, the fee rule above. A change is a dated addendum written before the result it would alter.
4. `props_arm_orders_read.PRICE_SOURCE` and `arm_funnel_read`'s two new skip reasons were listed in `DECISION_DEMO_PRICING.md` as flip-time follow-ups; `arm_funnel_read` already classes both, `props_arm_orders_read.PRICE_SOURCE` already
   carries the demo label. Not touched here.

## 7. Guardrails
Kelly 0, demo host only (`BOT_ENV=live` refuses the demo read), $0, no real capital, the stake and the 60 s cancel unchanged. No Look-4 or later H-EXEC-4 row was read; H-EXEC-4 Look 3 (12-17) is unchanged. "Does not beat the
close after the fee" routes the arm family's placement for demo; it closes this test only ("hypothesis closed (H-DEMO-BOOK-EXEC-1 E2, <arm family>, parked for R&D)").
