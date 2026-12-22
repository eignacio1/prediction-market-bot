# PDTP edge assessment (W170.5, 2026-12-22): SW-12's starting point

**Answer.** No durable edge is demonstrated. On the evidence in hand the taker book as built does not clear its costs, and more forecasting depth on main lines is the least likely fix. The best untested place is the **price-setter's side of retail-shaped products** (long combos, thin derivative markets), where the money would come from the counterparty's price, not from out-forecasting the market. Aim the waves at falsifying that cheaply.

**Marks.** `[A]` = assumption or my judgment. `EP` = `EVIDENCE_PACK_SW11.md`; `+169` = its 169 addendum. At writing, no 170.1-170.4 result was on main.

---

## 1. Deconstruction (PDTP 01-02)

**Decision.** By SW-12 (date not set `[A]`), choose what the next ten waves aim at, using held-out net after costs per leaf, detectable effect and decision date.

**Ambiguity.** "Edge": positive net per contract after fees and fills. "Durable": survives a forward, pre-registered look. "The build": where lanes go, not an architecture change; trees and arms stay (DOCTRINE).

**Subproblem Log**

| # | Question | Depends on | Method (library) | Evidence standard | Main failure mode |
|---|---|---|---|---|---|
| S1 | Does our information add to the price? | S6 | proper scores, encompassing blend (M1, M2) | held-out log loss vs mid | beating generic mistaken for beating market |
| S2 | Where is the price biased, and who collects? | S3 | calibration by product, price, horizon (M6, M7) | outcome minus price, night-clustered | bias smaller than costs |
| S3 | Can we trade at the measured price? | - | tape replay, adverse selection (M3) | real prints | demo or snapshot artefacts |
| S4 | Does timing or news arrival pay? | S3 | paired replay (M5) | forward paired look | cost saving read as return |
| S5 | How much, at what tail? | S2, S3 | depth, night-level exposure (M8) | dollars per night | one night sinks the book |
| S6 | Can the season decide it? | - | power, BH, sequential (M4) | stated effect and date | too many cells, too few games |

**Glossary.** Taker: crosses the spread; general fee 0.07·p(1−p), 1.75c at 50c, 0.63c at 90c (`fees_exact/results_W92_2.md`; series multipliers differ). Maker: posts the price; lower or zero fee on many series. RFQ: request for a combo quote. Encompassing: does the price already contain the model's information?

**Data needed.** Settled combo prints with volume `[A: volume obtainable free]`; leg mids at the same moment; trade tape for thin markets; our logged forecasts with mids.

**Reference classes.** Retail parlay books; favourite-longshot bias (FLB) in exchanges; public-data models against closing lines.

## 2. Sub-solutions and confidence (PDTP 03-04)

**S1 Prediction.** Engine beats the best generic on five game families and some props; it beats the market mid on none (EP §1; `board_anchor/RESULT_W167_4.md`). No prop stat beats mid. One [outside study](https://github.com/RasmusCodes/sports-quant) on 1,556 games found the Kalshi close encompassed every model. The blend (does engine plus mid beat mid?) has been run: NBA best weight zero or unhelpful in 8 of 8 testable cells, on only 26-37 games (`quant_w104_blend/RESULT.md`); MLB moneyline weight 0, total negative out of sample (`mlb_engine/RESULT_W106_4.md`); NHL moneyline no better, n 1,306 (`nhl_engine/results_W84.md`). Newer engines, NFL and props were not covered there. **Confidence 8/10** that out-forecasting main lines will not pay. Lower it: any family where a held-out blend clears zero.

**S2 Bias.**
- Own data: 13,877 settled combos over 45 nights are fair on average (price .106, hit .102). At 8+ legs: price .033, hit .024, other side net +0.73c [+0.11, +1.28] after taker fee. Post-hoc, not volume weighted, no NO-side spread (`pot_of_gold/RESULT_W169_1.md`).
- Outside: [Moshrefi](https://arxiv.org/pdf/2607.14430) finds cross-game parlays on Kalshi overpriced against the product of leg prices, growing with leg count.
- Outside: [Bürgi, Deng, Whelan](https://www.karlwhelan.com/Papers/Kalshi.pdf) find FLB, with small positive post-fee returns above 70c. Mostly non-sports; our H-EDGE-5 did not support it at the sports close.

**Confidence 5/10** that a long-combo markup exists; **3/10** that we can collect it `[A]`. Raise: forward night-clustered test plus quotes that would have been hit.

**S3 Execution.** Taker backfill over 535 games: RIDE +0.76c [−0.36, +1.83], FADE +0.68c [−1.14, +2.49], MOMENTUM +1.21c [−1.81, +4.34]. No cell passes q 0.10 (EP §2, +169). Resting never beat taking, but only 55 fills were sure and 1,092 possible among 51,420 decisions. The demo book is not production, and demo "resting" orders filled as taker (`demo_liquidity_why/ANSWER.md`). The quoting simulation lost before adverse selection (`h4_execution/RESULT.md`), on coarse snapshots. **Confidence 7/10** that taking at today's selection is near zero; **3/10** on anything about making.

**S4 Timing.** All seven DESK-WHEN survivors pass the paired gate; three still lose on own net. Pooled improvement: +0.14c [−0.05, +0.34]; RIDE +0.27c [+0.16, +0.37]. News latency not supported for NBA (H-EDGE-3). Forward preregs H-DESK-LATE-1 and MID-1 look 01-05 and 01-19. **Confidence 6/10** that late entry is a real saving; **2/10** that it is an edge alone.

**S5 Capacity.** Depth is touch size only; the $25 event cap binds; the 12-03 read was $163/day [−$213, +$539] at $10k (`capacity/RESULT_FILLS_W137.md`). The 8+ cell earns 0.73c on about 97c of collateral, with combos on one night sharing legs. **Confidence 2/10** on any dollar figure.

**S6 Power.** RIDE's interval implies a standard error near 0.67c on 535 games. Detecting +1c at 80% power (one-sided 5%) needs about 1,500 game clusters `[A: normal, 1/√n]`, per pooled question, not per leaf. **Confidence 8/10** that single leaves will not settle this season.

## 3. Synthesis and contradictions (PDTP 05-06)

**Cross-domain links.**
- S1 → S2: an engine that cannot beat a liquid mid can still price a product nobody prices carefully, using liquid mids as the anchor.
- S3 gates S2: a markup in prints is revenue only if our quote is the one hit, and the hit ones are the worst ones.
- S4 multiplies: timing adds to a positive selection and only shrinks a negative one.
- S5 × S6: longshot selling wins often and loses big, so intervals must cluster by night, as 169.1's do.

**Claim graph**

| Id | Claim | Grade | Supports / conflicts | What would change it |
|---|---|---|---|---|
| C1 | No model beats mid | strong (own, held out) | supports C6 | blend clears zero |
| C2 | Long combos are overpriced | moderate (one preprint, one post-hoc cell) | supports T1; conflicts C3 | forward prints at fair |
| C3 | Parlays not shown rich | moderate | conflicts C2 | as above |
| C4 | Resting never beats taking | weak (55 sure fills) | conflicts C5 | tape with queue bound |
| C5 | Makers beat takers | strong outside, general | conflicts C4 | sports-only maker returns |
| C6 | Engines are useful tree inputs | **unsupported** | needs S1 | a split that changes a route |
| C7 | Late entry helps | moderate, in confirm | supports T3 | 01-19 forward look |

**Conflicts.**

| Pair | Type | Resolution |
|---|---|---|
| C2 / C3 | population, method | **Stratify**: all combos fair; long ones possibly rich. 169.1 tests outcomes, Moshrefi leg products. |
| C4 / C5 | population, method | **Defer**: undetermined here, not refuted. C5's makers still [lose about 10% on average](https://cepr.org/voxeu/columns/economics-kalshi-prediction-market). |
| FLB outside / H-EDGE-5 | population | **Defer** to 170.1. |
| Demo fills as E1 evidence / demo book is not production | method | **Reconcile**: demo proves the order path only. |
| "Flow edges are likeliest" / "tested deployment edges are gone" | scope | **Reconcile**: those tests are closed; quoting was never tested. |

## 4. Adversarial pass and defense (PDTP 07-08)

**The skeptic's case.** The fee at mid-price exceeds most measured gaps. The market beats the engine everywhere. H-EDGE-1 to 5 are unsupported. No backfill cell survives multiplicity. The two money signals of EP §3 fell. Combo markup is the first thing funded market makers compete for, with faster quotes and correlation models; ours is not wired into the pricer. The box has 1 GB, snapshots are coarse, data is free. Even a true 0.7c on 97c collateral is small and fragile.

**The strongest case.** Recreational demand for long parlays does not need forecasting skill to sell to. Two independent looks point the same way on leg count. Fees are lowest at the extremes. It suits the operator's read: "beating buddy off his phone placing parlays, that's the first step" (10-16). The first test is free, uses public prints and runs nightly (about 140 8+ leg combos a night on 169.1's sample).

**Verdict.** **The skeptic wins today** for the taker book and main lines. It does not yet win for price-setting, which is untested. That is why T1 gets waves and no money.

**Narrowed claim.** "Cross-game combos of 8+ legs trade above fair value by more than a maker's fee and a collateral charge." Discriminating evidence: forward nights, volume weighted, night clustered, against leg mids and outcomes. Guardrails: paper only; any live quoting needs G6 and an ADR, because current risk limits were built for taking.

## 5. Ranked theses (deliverable a)

| Rank | Thesis and mechanism | Cheapest decisive test | What kills it |
|---|---|---|---|
| **T1** | **Sell long combos.** Retail overpays for many legs; price from leg mids, correlation where same-game. | Prereg a forward combo ledger from public prints: markup by leg count, volume weighted, night clustered; then paper quotes scored against later prints. | Markup lower bound under fee plus collateral charge at the judged n; or hit quotes are adversely selected; or volume too thin to matter. |
| **T2** | **Placement and timing**: act late where price improves; prefer cheap-fee bands. A multiplier, not a source. | Already running: looks 01-05, 01-19; MLB 04-27. | Paired lower bound ≤ 0 forward. |
| **T3** | **Anchored fair value on thin markets** (props, team totals, alt lines): liquid mids plus engine price what thin books quote carelessly. Arm is a tree split; take or quote. | Held-out blend vs mid on what was not covered: props, wide-spread markets, newer engines. | No family's blend interval clears zero, or the gain is under half-spread plus fee. |
| T4 | Making on single lines | Dense tape, queue-bounded replay | Sure-fill net below taking |
| T5 | Price-band FLB riding | 170.1 | No sports band net positive held out |
| T6 | Structure or news lag | 170.2, 170.3, 170.4 | Gaps inside two fees and spreads |
| T7 | Out-forecast main lines | existing preregs only | already routed to tree input |

**Re-rank:** the earlier blend nulls put thin-market anchoring below timing. T2 has the best chance of confirming; T3 has the larger prize and the weaker prior.

The earned NFL spread leaf, H-EXEC-4 and pooled frozen tests keep running untouched; they are the only live route by which the skeptic loses on the taker side.

## 6. Ten-wave sequence (deliverable b)

| Wave | Aim | Exit |
|---|---|---|
| 171 | T1 prereg; extend `combo_public_settle.py` into a ledger (volume, leg mids at print time); run 169.1's named reopen read. Budget the approved trade tape. | ledger fills nightly |
| 172 | T3 blend test on uncovered families; route 170.1-170.4 | family list, or none |
| 173 | T2: 01-05 looks; put a passing rule in the tree. Correlation into the combo pricer. | rule in or parked |
| 174 | T1 paper quoter: log the quote we would send | quotes scored |
| 175 | T4 and T3 replay on the tape: sure and possible fills | undecided share falls |
| 176 | T3 first cell end to end (D6), shadow, night-level risk in the sizing layer | one cell, 7 layers |
| 177 | T2 01-19 look; T1 adverse-selection read | keep or cut |
| 178 | Capacity: dollars per night for survivors | a dollar range |
| 179 | T1 first pre-registered look, when its n is met | pass / continue / park |
| 180 | Operator packet: build a G6 path for a micro quoting test, or re-aim | decision |

**Continues:** shadow logging on the board; frozen tests; EXP-044c, EXP-045, MLB-2027 preregs; demo arm orders as plumbing checks.
**Stops:** new main-line engine depth aimed at beating mids; new exploratory cell mining without a prereg; reading demo fills as execution evidence; breadth builds that serve neither T1 nor T3.
**Parked for R&D (hypotheses only):** single-line resting as tested; NHL puck line RIDE; H-COMBO-FADE-1 as written; NFL play-level proxy tests.

## 7. Two-week measures (deliverable c, read 01-05)

| Measure | Right aim | Wrong aim |
|---|---|---|
| Forward nights in combo ledger, volume present | ≥ 10 `[A]` | ledger cannot be built free |
| 8+ leg markup over leg product, median and by night | above fee plus collateral charge | at or below it |
| Families where held-out blend beats mid (90%) | ≥ 1, above costs | none |
| H-DESK-LATE-1 first look | paired positive | negative |
| Resting decisions with decided fill outcome | tape raises it | unchanged |
| Lanes aimed at T1-T3 | ≥ 70% `[A]` | drift |

None of these proves an edge in two weeks. They show whether each test can reach a verdict. If the first three all read wrong, the skeptic has won more ground: keep logging, stop building toward T1 and T3, and re-aim at SW-13 `[A]`.

## 8. Where the evidence pack's beliefs are wrong (deliverable d)

1. **"Likeliest edges are deployment/flow"** lumps taking with making. What was tested and fell was mostly taking.
2. **"Engines are valuable as tree inputs"** is unshown: the engine split changed 0 routes (`engine_split/RESULT_W169_4.md`) and nothing consumes `game_routes.py`. Test it (T3).
3. **"Biggest unknown is execution"** is right but understated: demo cannot answer it at any volume. Only tape bounds it, and only real quotes settle it.
4. **RFQ 92.7% answered** is stub behaviour, not demand.
5. **Timing "survivors"** are mostly cost reduction.
6. "Out-predicting main lines unlikely" and "all positives exploratory": agreed.

## 9. Blind spots (PDTP 09)

Combo collateral and settlement lag; correlated nightly losses; adverse selection on RFQ (the requester knows something); who else quotes; incentive payments ([combo program](https://help.kalshi.com/en/articles/15410257-combo-incentive-program), terms and dates unverified `[A]`); combo maker fee (Kalshi's [schedule](https://kalshi.com/fee-schedule) shows half of taker for correlated combos); volume in public combo data; print-time leg prices; in-game bias (where Moshrefi finds the sharpest distortion) lies outside our pre-game build; season seasonality; venue rule changes; box memory for tape; multiplicity across leg-count bands; operator time for a G6 path.

**Three that could flip the decision.**
- **No collectible volume.** Test: sum traded dollars in 8+ leg prints over 14 nights.
- **Markup is stale legs, not preference.** Test: re-price against leg mids within a minute of the print.
- **Quote winner's curse.** Test: compare outcomes of prints our paper quote would have won against the rest.

## 10. What the operator must decide (deliverable e)

1. Accept pausing new main-line engine depth for ten waves? It narrows the DEPTH pillar, so it is your call.
2. If T1 survives wave 179, do we build a G6 path for a small real quoting test? Without real quotes the fill question stays open. Nothing to decide on capital now.
3. Combo and tape capture compete for the box's memory: which gives way? `[A: it binds]`

## 11. Self-assessment (PDTP 11)

**Score 6/10.** Weakest point: T1 rests on one post-hoc cell and one preprint I read in part, both gross of what a quoter would face. **Residual risks:** combo markup not collectible; the blend nulls I cite are small-sample for NBA; 170.x results reorder T4-T6 or raise T5. **Would change my mind:** forward combo prints at fair (drop T1), a blend clearing costs on any family (T3 first), or a frozen pooled test passing (the taker book returns). **Next iteration:** fold in 170.1-170.4 and the 01-05 looks.

## 12. Execution risks in the sequence (deliverable f)

Sources: [window errors](../../04_EXECUTION/WINDOW_ERROR_LOG.md) W110-W120, [directives](../../04_EXECUTION/OPERATOR_DIRECTIVES.md).

| Recurred pattern | Where it sinks this plan |
|---|---|
| Steps written from the plan, not the state of the thing (W110, W111; same class as W105, W107) | 171 and 174-176 lean on box stores, a trade tape and box keys that may not exist |
| Data pulls never costed (W112) | Combo prints and tape history: a wave stalls in collection |
| Sent on unlanded work (W119) | 171 ledger → 174 quoter → 177 adverse selection is one chain |
| Fixes crowd out results (W114) | Recorder, ledger and quoter are all buildable without ever testing T1 |
| Test-scoped limit applied to everything (W113) | Sealing for T1's preregistration could starve other arms |
| Claims from memory or handoffs (D-24, "the most repeated window error") | A T1 or T2 verdict carried forward unread |

One more, by design: waves 173, 177 and 179 wait on future dates, which D-28 forbids inside a block. The window writes each look only after its data exists.

**Two operating changes** (checks, not new rules; the rule list is capped at ten):

1. **An `Inputs:` line per block, enforced by `wave_preflight_check.py`:** where each store, file or box key is, its main SHA or row count read today, and pull cost (calls × rate). A missing line fails the draft. Today the script checks that names exist, not that data does.
2. **One forward-look ledger**, read at every wave close: each look's date, required n, nights and rows captured so far, and capture job. A night with games and no rows is red. No look block is drafted below n, and a silently dead recorder costs one wave, not the whole window.
