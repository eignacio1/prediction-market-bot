# PREREG, FINAL DRAFT FOR EARL — H-ANCHOR-CMP-1: router(anchored p + the engine-delta split) vs router(serving p), board families included, pooled (W162.4)

**Status: FINAL (operator delegated approval to the window 2026-12-18; DECISION_LOG). NOT YET FROZEN: freezes when section 7 passes. NO FORWARD ROW EXISTS OR WAS READ.** Written 2026-12-18. **Last reviewed:** 2026-12-18. 
It MERGES and SUPERSEDES `PREREG_DRAFT_ANCHORED_COMPARISON_1.md` and `PREREG_DRAFT_BOARD_FAMILIES_1.md` (W161.5) into one test. What changed from them, and why: (1) every bin's arm is now fixed from
rows before the floor (section 3), not "at freeze from the first look"; (2) the sd, the boundary and the decision date are re-derived from the split's own contrast on pre-floor rows (section 5),
and the old sd of 0.391 is replaced by **0.579**, because the contrast is between two routes that take different positions, not two prices of one position; (3) the board families are strata of
the same pooled test, with their no-serving-price comparison stated (section 2). Approve nothing that gap 1 (the one pricer, 161.1 / 161.2) obsoletes.

## 1. Hypothesis (one test; a loss closes only this test: "hypothesis closed (H-ANCHOR-CMP-1, parked for R&D)")
**H-ANCHOR-CMP-1.** Routing every liquid game market and every board-family market with `p_anchored` (the engine's draws reweighted to the quotes at decision time, `board_draws/anchor.py`) AND the
pre-registered engine-delta split earns more **net per contract, after costs, held out, game-clustered** than routing the same market with `p_serving` through the same router, quote and costs
(route B). Where a market has no serving price (the 14 board families of W161.5), route B is NO BET (0): the contrast is route A's net. Only `p` and the split differ.
**The split (one mechanism, B-198).** Key = RAW engine p(YES) minus devigged market p(YES) at decision time, five bins, edges -0.05 / -0.02 / 0.02 / 0.05, a bin is lo < d <= hi (code: `leaf_map.DeltaSplits`,
config `leaf_maps/delta_split_config.json`). Scope of a split = the leaf's `sport|market_type|band`. The anchored p equals the market on a liquid leg, so it carries no signal there; the raw delta is the
signal, the anchored p is the price for what the market does not quote. The split is OFF by default (`Evidence.delta_splits = None`; route() is byte-identical with it off or empty: the golden test).
Key 2 (anchored p minus a retail quote on illiquid legs and parlays) stays COUNTS ONLY: it is the pot-of-gold key and gets its own test once quotes are logged.

## 2. Unit, level, pooling
ONE pooled contrast over every row where the two routes differ in arm or side, pooled across NBA / NFL / NHL; **family is a stratum, never a verdict.** Unit = game. Per game: mean over its rows of
net(route A) - net(route B), rows where both routes agree add 0 and are counted. Statistic: mean over games. Sequential, one look per 100 new games (section 5). **Anchor status** per row
(`ok` / `fallback_raw` / `no_quotes`) is a reported stratum; rows on raw engine p are read separately, never pooled silently. A stratum with fewer than 30 games is reported, not read.
**Where the split applies, and where the contrast is arm-free (the only two cases that enter the pool):**
- *Arms fixed from pre-floor rows:* NBA moneyline, band T3 (`NBA|NBA_MONEYLINE|T3`), section 3.
- *Arm-free:* every other stratum (NBA spread / total / team total / props, NFL, NHL, the board families). The delta split is NOT applied there (no arm was fixed from a pre-floor row); route A is the router on
  `p_anchored` with the leaf map's own arm. The contrast there is the anchored price alone, declared arm-free. **No arm is ever set from a forward look.** A split for another stratum needs a new PREREG
  that names what changed (HYPOTHESIS_DOCTRINE I.7).
Brier / log loss are reported last, never the verdict.

## 3. The split's arms, fixed from rows before the floor (2026-11-06T01:03Z)
Rows: the 397 admissible NBA moneyline games with a real quote at tip - 1 h (2026-02-11 .. 2026-04-12), `ml_rows.json` + `nba_arch_w109/applied_path_out_rows.csv.gz`; script `fix_arms.py`, output `fix_arms_out.json`
(input sha256 a954fdce...). Rule (the leaf map's own, I.6): arm = the best fit-window mean net of {MODEL_FADE on raw engine p, RIDE the favourite at the ask, FADE the other side}, if > 0 and fit games >= 20, else NO BET;
fit = earliest 2/3 of games by date (265), held-out = last 1/3 (132); held-out never chooses, it only gates KEPT (the `FilterSplits` rule): arm != NO_BET, held-out games >= 10, held-out mean net > 0.
| bin | fit games | held-out games | arm on fit | fit net of the arm | held-out net of the arm | KEPT |
|---|---|---|---|---|---|---|
| engine << market (d <= -0.05) | 105 | 59 | RIDE | +0.047 | +0.016 (90% [-0.061, +0.087]) | **yes -> RIDE** |
| engine < market | 13 | 5 | NO BET (thin) | | | no |
| agree (abs d <= 0.02) | 26 | 11 | FADE | +0.024 | **-0.214 (90% [-0.396, -0.015])** | no: logged only |
| engine > market | 10 | 8 | NO BET (thin) | | | no |
| engine >> market (d > 0.05) | 111 | 49 | RIDE | +0.015 | +0.034 (90% [-0.052, +0.116]) | **yes -> RIDE** |
Result in routing words: where the raw engine disagrees with the market by more than 5 points, in either direction, the leaf is routed to RIDE the favourite; where it agrees or the bin is thin, the split gives no arm
and the router's own arm stands. The two kept arms have held-out intervals that include zero (n 59 and 49): they are the pre-registered arms, not an earned edge. The proposed config (not active) is
`PROPOSED_delta_split_config_nba_ml.json`; the window installs it, as the new frozen `delta_split_config.json`, only if Earl approves this document.

## 4. What the pre-floor rows say about the contrast (exploratory; report only; same 397 games)
| quantity | all 397 | held-out last 132 |
|---|---|---|
| route A (split arms; else NO BET: on a liquid leg p_anchored = market, no net edge, ASSUMED) mean net per game | +0.023 | +0.020 |
| route B (serving p, EXP-038 FADE entries) mean net per game | -0.058 | -0.050 |
| contrast A - B, mean per game | +0.081 | +0.070 (se 0.050, z 1.4) |
| **sd of the per-game contrast** | **0.577** | **0.579** |
| games where the routes differ | 335 | 116 |
Read it plainly: the contrast is positive mostly because route B's fade entries lose the fee (-0.058) while riding the favourite loses about nothing, not because route A wins. Route A's own net is ~ +0.02 on arms chosen
on the first 2/3 (in-sample for 2/3 of these rows). Neither the +0.07 nor the sd is the anchored contrast: 161.2's `anchor()` had not landed, so route A here is the stated assumption above; both are replaced
by measured numbers at the freeze commit. The board-family sd per game is NOT measured (no logged row); a single binary contract at a mid price has sd ~0.5.

## 5. Sequential boundary, power, decision date (sd used 0.579, the larger of the two; `power_final.py`, `power_final_out.json`)
Lan-DeMets O'Brien-Fleming (`quant.multiplicity.spend_obrien_fleming`), total one-sided alpha 0.05, one look per 100 new games, information t = n / 830. The cumulative spent alpha is applied at each look (conservative for correlated looks, as H-EXEC-4).
| n games | t | alpha spent | z needed | smallest contrast mean that can be SUPPORTED |
|---|---|---|---|---|
| 100 | 0.12 | 0.00000 | 5.53 | +0.320 |
| 200 | 0.24 | 0.00007 | 3.83 | +0.157 |
| 300 | 0.36 | 0.00111 | 3.06 | +0.102 |
| 400 | 0.48 | 0.00475 | 2.59 | +0.075 |
| 500 | 0.60 | 0.01156 | 2.27 | +0.059 |
| 600 | 0.72 | 0.02115 | 2.03 | +0.048 |
| 700 | 0.84 | 0.03283 | 1.84 | +0.040 |
| 800 | 0.96 | 0.04589 | 1.69 | +0.035 |
| 830 | 1.00 | 0.05000 | 1.645 | +0.033 |
n for 80% power, one-sided 0.05, sd 0.579, effect 0.08 / 0.06 / **0.05** / 0.04 / 0.03: 324 / 576 / **830** / 1,296 / 2,304 games.
**Volume (ASSUMED from league formats, not read from the schedule or the logs; logging start ASSUMED 2027-01-04):** NBA 49 games a week to 2027-04-12 (686 games); NHL ~48 a week to 2027-04-17 (706); NFL 29 games
(week 18 + postseason) to 2027-02-14; NBA + NHL pooled 97 a week. **NBA alone: MDE at season end 0.055, effect 0.05 not judged this season; 0.08 judged 2027-02-19. NHL alone: MDE 0.054; 0.08 on 2027-02-20. NFL: 29 games,
MDE 0.27: "not judged this season", the test runs into 2027-28. Pooled NBA + NHL: n = 830 on 2027-03-04, n = 324 on 2027-01-27.**
**Decision date: the first sequential look at which pooled n >= 830 games (detectable 0.05), no later than the last NBA regular-season game; a smaller true effect is "not judged this season", printed at the
look.** Latest start that still reaches n = 830 pooled by 2027-04-12 is about 2027-02-11; later than that the document says "not judged this season" at freeze. A single bin or stratum is reported, never judged.

## 6. Pre-registered modal outcome (P3, written before any row)
The pooled interval spans zero at every look through n = 830, with a positive point estimate (about +0.02 to +0.06). Reason: both routes sit near the fee line on the one family measured; the pre-floor contrast
(+0.07, se 0.05 on 132 held-out games) is mostly route B's fee loss; the half-width at n = 830 is 0.033, so a true effect under ~0.04 cannot be told from zero. Routing consequence if it holds: the split does not yet
beat the serving price; the two outer bins stay RIDE as a logged leaf split, nothing is closed but this test.

## 7. Preconditions before it can freeze (checked at the freeze commit, each by its own test)
1. 161.2's `anchor()` lands with its acceptance test on held-out quoted alt lines; 161.3's producer logs `p_engine`, `p_anchored`, `p_serving`, quotes, `anchor_status`, `quote_ts`, `inputs_stamp` per row.
2. A candidate runner passes `Situation.engine_delta` and `Evidence.delta_splits` (wiring in `board_draws/challenger.py` is NOT done by this block; owner 162.3 / the next block). Until then route_dual records the bin only when a caller sets `engine_delta`.
3. The sd of the anchored contrast, n and the section 5 table are re-derived on whatever rows exist, and sections 4 and 5 are replaced by those numbers. A first runner exists for each board-family group (none does today; the 42 cells are NOT_IMPLEMENTED).
4. Spread / total delta bins are re-measured on 161.2's quote cache; if their arms are to be fixed, that is a new PREREG, not a forward look.
5. The families' strike rule is `>= N` (GG-2084; `RESULT_W161_5.md`); NHL period-key mismatch and the period / steals / blocks gaps are separate GGs.

## 8. Guardrails
Kelly 0, `orders: false`, demo only, $0, no serving price changed, challenger only. No forward row of LEAF-MAP-FWD, H-POOLED-1, H-EXEC-4 or any COMMON_RULES rule-3 test was read. Frozen EXP-036/037/038/039/047/045 untouched.
Files this rests on (sha256, first 16): `PROPOSED_delta_split_config_nba_ml.json` 6458214d8652b3bf; `fix_arms_out.json` a3a7ce950bd53321; `power_final_out.json` f62ecda33865173d; shipped `delta_split_config.json` (bins only, no arm) 5ada7b058a9cafa0.
