# PREREG DRAFT: H-NFL-PROPS-FAST-1, board_v3 player layer as the first and only price of NFL prop families without a serving price (W160.5, fast lane)

**DRAFT FOR EARL. NOT FROZEN. NO FORWARD ROW IS LOGGED OR READ AGAINST IT.** Drafted 2026-12-15. **Last reviewed:** 2026-12-15.
Fast lane (COMMON_RULES_W160): a family with NO serving price takes the engine as its first price under a new shadow PREREG at Kelly 0. Nothing to challenge; this is how B4 grows.
Reads no forward row of any rule-3 test. 160.1's Kalshi series survey is NOT on main yet; the family list below is from `combo_price.UNPRICED_REASONS` (W133.4, live-checked 2026-11-29), to be replaced by the survey's list when it lands.

## 1. Families, and which are in the fast lane
| Kalshi series | stat | serving price today | lane | v1 layer 2025 gate (board_v2) | v3 layer gate |
|---|---|---|---|---|---|
| KXNFLPASSYDS | PASSYDS | **yes** (EXP-037 pass-yards model, frozen, read-only) | **challenge, not fast** (a 160.5 follow-up under H-NFL-BOARD-1's design) | failed | none |
| KXNFLPASSTDS | PASSTDS | no | fast | failed | none |
| KXNFLPASSATT / PASSCOMP / PASSINT | PASSATT / PASSCOMP / PASSINT | no | fast | pass | none |
| KXNFLRECYDS | RECYDS | no | fast | failed | none |
| KXNFLREC | REC | no | fast | pass | none |
| KXNFLRSHYDS / RSHATT | RSHYDS / RSHATT | no | fast | RSHYDS failed, RSHATT pass | none |
| KXNFLRRYDS | RRYDS | no | fast | pass | none |
| KXNFLTD (anytime) | TD | no | fast | pass | none |
| KXNFLFIRSTTD / TEAMFIRSTTD, `...PROT` variants, `...PRECISE` | | no | **out**: first-TD is not drawn by v3; PROT semantics unidentified; precise ladders not drawn | n/a | n/a |
**v3's layer has no frozen gate against actuals** (`v3_players.py` docstring). Fast lane means logging at Kelly 0, never "validated"; stats whose v1 gate failed are logged and flagged.

## 2. Mechanism (one pooled test, B-198)
**H-NFL-PROPS-FAST-1.** Pooled across all fast-lane prop families and games, the MODEL_FADE arm (buy the side whose v3 `p` beats the taker price plus exact fee) has pooled net per contract above zero after costs, held to settlement. One test, one-sided alpha 0.05, sequential, 5 looks. Per-family and per-leaf nets are reported, never judged.

## 3. Power: cannot be stated yet (W32: count priced games before building the test)
- **n of priced prop markets per game, and the per-game sd of prop net, are NOT measured.** No prop-market price archive count exists on main; 160.1's survey would give it. A power table here would be invented, so none is given.
- Formula to fill when counted: smallest detectable |net| = 2.5 * sd / sqrt(G) per game-clustered mean, G = games; sd of one binary prop contract's net is ~0.45-0.5 at mid-priced strikes (a coin's), so a game-mean of k props has sd ~ 0.48 / sqrt(k_eff), k_eff < k because props of one game share the draw (the whole point of this layer).
- **Games left this season: ~45 regular + 13 postseason.** At sd_game = 0.25 that is 0.093 at 45 and 0.082 at 58 games. A +0.03 test needs ~ 280 games, i.e. **next season** (the block's own note: forward value is next season).
- **Decision date: 2027-02-16 (after the Super Bowl 02-14) as a first read, UNDECIDED printed with n, sd and smallest detectable net; the test continues unchanged into 2027-28 (decision at n_max).**

## 4. Rows and rule
Shadow rows only: each logged prop market with a v3 `p` (160.1's challenger ledger, `sport=nfl`, `model_id=nfl_board_v3_players_v1`), start >= F, settled, one row per ticker at first sighting (no repeat sightings), paper rows at the touch (GG-527). Kelly 0, demo only, no order. Every row carries `inputs_stamp` and the PLAYER_FLAGS; a player not in the roster, cold start or inactive is "unpriced: reason" and counted, never imputed.

## 5. Modal outcome
UNDECIDED at the first read (about 9 in 10). If a boundary is crossed this season it will be driven by anytime-TD and REC (the gated v1 stats), and would be reported with that caveat.

## 6. Reading
Crossed: fast-lane families are a routing candidate; stake needs Earl and ADR-0076. Not crossed: "MODEL_FADE on NFL props routed to ride / no bet in these leaves; hypothesis closed (H-NFL-PROPS-FAST-1, parked for R&D)". No family closes. Never "no edge".

## 7. Open for Earl
(a) approval by name and F; (b) whether the families whose v1 gate failed (PASSTDS, RECYDS, RSHYDS) log from day one or wait for a scored holdout (the 2025 holdout comparison in `COMPARE_V2.md` is model-against-model only); (c) the QB availability slice (160.5-A) should land before F or the flag `availability_unchecked` stays on every row.
Not built: the logger (160.1's runner, default OFF; memory per slate below). Not verified: the family list against the survey; n of priced markets; sd.
