# PREREG DRAFT — H-BOARD-FAM-1: anchored draws as the first price of the 14 board families with no serving price, pooled (W161.5)

> **SUPERSEDED 2026-12-18 (W162.4) by `PREREG_FINAL_H-ANCHOR-CMP-1.md`** (one merged test; arms fixed from pre-floor rows; sd, boundary and date re-derived). Kept as written for the record.

**DRAFT FOR THE WINDOW / EARL. NOT FROZEN. NO FORWARD ROW EXISTS OR WAS READ.** Written 2026-12-17. **Last reviewed:** 2026-12-17. The window commits it before any first row (B-198).
Fast lane (COMMON_RULES_W160 rule 4, as `PREREG_DRAFT_NFL_PROPS_FASTLANE_1.md`): a family with NO serving price takes the engine as its first price, shadow, Kelly 0. This draft pools the groups below into ONE test; it does not replace the NFL props fast-lane draft where they overlap (the window merges the two; the NFL rows below are the same ten series).

## 1. Families (the cells registered by W161.5, `legs.PRICEABLE_NOW`; price source "anchored draws (raw-engine fallback flagged)")
| Group | Series | Draw source today |
|---|---|---|
| NBA | KXNBAWINMARGIN, KXNBAPRA | board_draws_nba (team draws; points + rebounds + assists on one index) |
| NFL | KXNFLWINMARGIN; PASSTDS, PASSATT, PASSCOMP, PASSINT, RECYDS, REC, RSHYDS, RSHATT, RRYDS, TD | nfl_engine.draws_adapter (board_v3 + v3 player layer) |
| NHL | KXNHLTEAMTOTAL | nhl_engine.board_draws_v1 (team goals) |
Not here (missing piece named per series by `legs.missing_piece`): every period family, NBA steals / blocks / stocks / double / triple double, NHL players, first scorers, PROT, PRECISE.
Strike rule: YES iff value >= N, settled from settled markets (`strike_rule_evidence.json`); PASSYDS-like series with wide strike steps are undecided by data and read from titles.

## 2. Hypothesis (one test; a loss closes only this test: "hypothesis closed (EXP-id, parked for R&D)")
**H-BOARD-FAM-1.** Pooled across the families and games above, the MODEL_FADE arm (buy the side whose anchored `p` beats the taker price plus exact fee, entry by `quant.money.net_edge`) has mean net per contract above zero after costs, held to settlement. Unit = game (cluster); family is a stratum in the report, never a verdict. One-sided alpha 0.05, sequential, one look per 100 new games after the first. Anchor status per row (`ok` / `fallback_raw` / `no_quotes`) is a reported stratum: rows on raw engine p are flagged and read separately in the report, never pooled silently.

## 3. Power, with the number each rests on
- Measured sd of one FADE entry's net, NBA moneyline, 397 admissible games, raw engine p vs real quote: **0.365** (`delta_split_nba_ml.json`, `pooled_far_split`); binary prop contracts at mid prices run ~0.45-0.50 per contract (a coin's). A game's mean over k correlated entries is lower; **per-game-mean sd for props is NOT measured** (no logged prop row exists).
- MDE (80% power, one-sided 0.05) = 2.487 x sd / sqrt(G): at sd_game 0.25 / 0.39: G=150: 0.051 / 0.079; G=350: 0.033 / 0.052; G=700: 0.024 / 0.037 (arithmetic, not a measured effect).
- **Volume:** pre-floor settled markets that traded, per family, are counted in `quote_counts.json` (NBA PRA 2,169 of 2,250; NBA win margin 777 of 856; NFL TD 2,871 of 2,884; NHL team total 1,599 of 1,810, 3 pages cap where marked). Liquidity is not the limit; games are: NFL has ~44 regular-season games left plus the postseason (ASSUMED from the 12-15 NFL draft, not re-verified), so NFL reaches G ~ 60 this season: MDE 0.19 at sd_game 0.39 (0.12 at 0.25). **NFL is not judged this season; the document prints "not judged this season" with n and MDE at the first look and the test runs into 2027-28.** NBA at 49 games a week from 2027-01-04 reaches ~686 games by 2027-04-12 (season end ASSUMED, not verified): MDE 0.037 at sd 0.39. NHL volume not measured here.
- **Decision date:** the first sequential look with the pooled G >= 350 games across sports at sd_game <= 0.30 (MDE 0.040), no later than the last regular-season game of 2026-27; if that is not reachable the draft says "not judged this season" at freeze.

## 4. Pre-registered modal outcome (P3, written before any row)
The pooled interval spans zero or sits below it. Reason: on the one family with a real quote and a measured route (NBA moneyline, FADE on raw engine p, 397 games), net per game is **-0.054** and the split bins away from the market are negative (`delta_split_nba_ml.json`); anchoring removes most of that disagreement by construction, leaving structure (same-player, parlay) as the only source of difference. The expected routing result is "routed to ride / no bet in these leaves", which is a result.

## 5. Guardrails and preconditions
Kelly 0, `orders: false`, demo only, $0, no serving price changed. No forward row of LEAF-MAP-FWD, H-POOLED-1, H-EXEC-4 or any COMMON_RULES rule-3 test was read.
Before freeze: (1) 161.3's producer logs `anchored_p`, `anchor_status`, `quote_ts`, `inputs_stamp` per row; (2) 161.2's anchor() acceptance test passes on held-out quoted alt lines; (3) a first runner exists for each group (none does today: the cells are NOT_IMPLEMENTED); (4) NHL period-key mismatch and the period / steals / blocks gaps are separate GGs, not preconditions here; (5) sd and n are re-derived at the freeze commit from whatever rows exist, and section 3 is replaced by those numbers.
