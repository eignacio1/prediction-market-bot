# Evidence pack for the PDTP run: where does this bot's edge come from?

**Written:** 2026-12-22 by SW-11 (Waves 159-169). It's the input for W170's PDTP block, which runs Opus in a fresh session (operator
12-21 21:59 / 22:01 PT). Every number names its source. **What this pack is not:** an answer. The PDTP run reasons from it; it may not
inherit this window's conclusions without testing them.

## The question
After 169 waves, the engines out-price the generic models but not the market, and the only money-like signals sit in deployment and
flow, not prediction. **Where is this bot's edge actually going to come from, and what does the build look like if every wave is aimed
at it?** Bound by doctrine: multi-arm trees (ride / fade / momentum / pot of gold / no bet), "does not beat the market" is a routing
result, $0 spend until multiple cells are green, no real capital before G6, Kelly 0, Kalshi only.

## 1. Prediction: what the engines do and don't do
- **Game families (W167.4, `12_EXPLORATORY/board_anchor/RESULT_W167_4.md`, `board_draws/game_routes.py`):**
  - engine beats the best generic on NFL moneyline, NFL total, NHL moneyline, NHL puck line and NHL team total;
  - none beats the market's mid;
  - NFL spread → market; NFL team total, NHL total and all four NBA families → generic.
- **Props:**
  - engine beats generic on NFL receiving yards and receptions (163.2) and NBA rebounds (165.4, held on 84 games in 166.4);
  - everything else is generic;
  - no prop stat beats the mid (167.5: the NBA mean fix improves points by −0.020 and threes by −0.017 log loss, still behind the mid).
- **NBA level bias (168.4):** the base engine prices yes at 0.359 against 0.417 observed. The playing-probability input helps
  (−0.0072 [−0.0100, −0.0045], 93 games), mostly as a general lift. NBA builds 0 games on the box (GG-2166).
- **Availability (167.3 → 168.4):** equal redistribution made NFL teammate props worse (0.4549 → 0.4602, 27 games). Share-based
  redistribution beats base (−0.0079 [−0.0247, +0.0033], 29 games). Both are behind the mid (0.4171).
- **Operations:** the engines were never scheduled on the box until W168.1 (runner built; install approved 12-21 18:36 PT). Before
  that, every engine price came from a manual run.

## 2. Execution: what history says about taking and resting
- **Backfill net per contract as a taker** (box result `20261222T042642Z_exec_backfill_net_read`, 535 games):

  | Arm | Net | Interval | Fills |
  |---|---|---|---|
  | RIDE | +0.0076 | [−0.0036, +0.0183] | 31,054 |
  | FADE | +0.0068 | [−0.0114, +0.0249] | 12,616 |
  | MOMENTUM | +0.0121 | [−0.0181, +0.0434] | 10,156 |

  Every interval spans 0.
- **The one cell that clears costs:** NHL puck line RIDE as a taker, +0.0575 [+0.0056, +0.1048], 286 fills across 166 games. It is one
  cell of many, not yet BH-corrected (W169.2 audits it).
- **Resting:** every resting decision is "unknown_tape". With no trade prints, no resting fill can be decided. The capture exists but
  was paused; `archive_dense_install` was approved 12-21 21:09 PT, pending 169.5's budget.
- **Demo fills:** 5/308, then 13/370 on the first two nights of demo-book pricing (12-17, 12-18). The earlier stall was named and fixed
  (GG-2073).

## 3. Flow and structure: the money-like signals
- **Parlays (RFQ):**
  - demo answers 92.7% of price requests (229/247, 25 nights, median 4.9 s);
  - the quoted YES sits a median 0.19 above the engine's price for the same combo (box result
    `20261222T043724Z_pot_of_gold_rfq_answers_read`);
  - if the engine is calibrated on combos, retail parlays are rich, and the arm is their other side (W169.1 settles them).
  - Operator 10-16: "beating buddy off his phone placing parlays, that's the first step".
- **Timing (DESK-WHEN, `12_EXPLORATORY/research_desk/rounds/20261222_DESK-WHEN.md`):** 7 of 115 cells survive BH at q = 0.10. They
  are mostly RIDE acted within 2 h of start (MLB run line / team total, NBA team total).
  - DESK-WHAT: 0 of 32.
  - DESK-HOW (placement): 0 of 36; only 339 opportunities had prints.
- **Earned leaf (SW-10):** L|NFL|NFL_SPREAD|T3|4|down, with a closing-line gain of ~0, so the edge came at settlement, not from line
  movement. Its current state wasn't re-read this window.

## 4. Structural facts the answer has to respect
- **Box:** 1 GB, memory NOT green in the evening (12-22: 167 MB at 01Z, 220 MB at 02Z against a 250 MB floor, from live services alone).
  Heavy work runs on terminal machines or outside 16Z-04Z.
- **Frozen tests:** H-POOLED-1 (MODEL_FADE pooled on handicap lines, from 12-14), H-EXEC-4 (demo fills from 11-20), router-v2 /
  LEAF-MAP-FWD (arms from 11-06). Their populations stay sealed.
- **Data:** free sources only. Muse supplies NHL goalies, NFL inactives and practice reports, NBA lineups and refs on a hard-capped
  weekly plan (31 runs for Dec 23-28).
- **The research desk (HYPOTHESIS_DOCTRINE II.10)** exists: paired replay, BH, explore → confirm → deploy. It's the machinery for
  deployment theses.
- **Governance:** the gap log is being cut to what is consequential now (operator 12-21 21:35 PT).

## 5. What this window believes (to be tested, not inherited)
- **The likeliest edges are deployment and flow edges:** retail-priced combos and props, timing, and execution placement. Out-predicting
  the institutional main lines is unlikely. The engines' value is as inputs to trees and as a fair-value reference for retail-priced
  markets.
- **The biggest unknown is execution.** Without resting fills and real fill rates, no arm's net is known, so placement and the trade tape
  matter more than another engine improvement.
- **Weakest evidence:** every positive number above is either exploratory or one cell of many.

## 6. What the PDTP run should hand SW-12
1. A ranked list of edge theses, each with its mechanism, the cheapest decisive test, and what would kill it.
2. The build sequence for the next ten waves aimed at the top theses, with what stops, what continues, and what is parked.
3. The measures that tell, within two weeks, whether the aim is right.
4. Where this pack's belief (section 5) is wrong.

## Addendum: Wave 169 results (12-22, #855)
- **Parlays: not shown rich** (169.1, `12_EXPLORATORY/pot_of_gold/RESULT_W169_1.md`). Demo's RFQ quote is a stub, so the "+0.19 over the
  engine" reading in section 3 does not hold. Public combo prices sit near their hit rates, except a post-hoc 8+ leg cell. H-COMBO-FADE-1
  is parked for R&D.
- **NHL puck line RIDE fails BH:** p 0.023 against 0.0028 needed. No cell of the 12-22 backfill net read passes q = 0.10 (169.2).
- **Timing moves to CONFIRM.** All 7 DESK-WHEN survivors pass gate 1 on paired net (3 still have negative own net). The PREREGs are
  H-DESK-LATE-1 (looks 01-05 / 01-19 / 01-26), H-DESK-MID-1 (01-05 / 01-19) and H-DESK-LATE-MLB-1 (04-27). Forward from 12-23 (169.2).
- **Resting never beats taking,** for any arm, across 51,420 decided resting decisions (55 sure fills, 1,092 maybe). DESK-HOW now has
  51,759 opportunities and no survivors (169.5).
- **Engine split:** the engine-vs-market gap as a challenger split changes 0 routes (169.4).
- **NBA builds on the box:** 3 of 3 games, 220 MB (169.3, GG-2166 resolved). The NBA level correction is fit but not applied. The Muse
  lineup source is down (GG-2070).
- **OPEN gaps: 192 → 87** (169.6, 169.7, under the consequential-now rule).
- **Section 3's three money signals:** parlays and NHL puck line RIDE are gone; timing is in CONFIRM. Section 5's belief is weaker for
  it. The PDTP run should weigh that.
