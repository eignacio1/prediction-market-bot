# W151.5 — PAM inside the NBA engine: v4 vs v4 + PAM, held out (EXP-NBAPAMENG-001, exploratory, not a forward PREREG)

**Built OFF** (`PM_NBA_V4_PAM`, no caller in `src/`). v4 itself waits on box memory (B-141). Numbers: `result_w151_5.json`; code: `run.py`, `nba_engine/engine_v4_pam.py`.

## Design (what was and was not held out)
- Every parameter (v4's recipe refit, PAM ridge shifts, K = 100 pseudo-games) fitted on games that tipped before **2026-02-11** (n 11,551; PAM shifts on the 508 of them with both rotations classified, Dec-Feb). Scored on the **397 priced KXNBAGAME moneylines** (2026-02-11 .. 04-12), all with PAM factors. No 2026-27 row read.
- The frozen v4 artifact was NOT used: it was fitted through 2026-04-13, i.e. on these games.
- Base = v2 core + v4's seven matchup factors; **v3's availability layer is left out** (its factor parquet is not rebuildable). Both variants share it, so the PAM comparison is clean, but "v4" here is not v4-as-shipped.
- PAM input = `nba_pam_inputs.rotation` (top 10 by mean minutes, last 10 previous games, nothing started < 4 h before tip - 1 h) -> name_map -> PIT record in force that day -> minutes-weighted family shares. `pam_nba_mass_tier` not wired (records stamped after the season: look-ahead).
- Quote = last hourly candle mid <= tip - 1 h (W109.1 rows); fee = exact taker fee.

## (a) Pooled, 397 games: MODEL_FADE entry (model_p beats the quote after fee)
| | v4 | v4 + PAM |
|---|---|---|
| decisions (bets) | 359 | 363 |
| net / game (90% CI) | -0.0617 [-0.096, -0.025] | -0.0655 [-0.102, -0.029] |

PAM **changes 62 decisions**: 38 no bet -> bet, 20 bet -> no bet, 4 side flips. On those 62 games v4's decisions net -0.17 contracts total, PAM's -1.67: **-1.50 contracts, -0.0038 per game over all 397 [-0.023, +0.014]**.
Power: measured sd of the per-game difference 0.189, n 397 -> smallest detectable |net| **0.024** per game (0.037 at the sd 0.30 convention). The observed -0.004 is far below it: this says nothing detectable either way, and the point estimate leans the wrong way.
Placebo (PAM shifts dealt to the wrong games, 200 draws): median 96 changed decisions, mean diff 5-95% [-0.007, +0.032]. The real PAM changed fewer decisions than a random shift of the same size and its diff sits inside the placebo range.

## (b) Per leaf per arm (existing tree: `retro_route`, 70/30 by game: 277 fit / 120 held out)
Leaves (T3, favourite-price bin): bin 2 -> FADE (39 held-out games, -0.067 [-0.195, +0.059]); bin 3 -> RIDE (29 games, +0.086 [-0.035, +0.196]); bin 4 -> RIDE (52 games, +0.016 [-0.044, +0.070]); bins 0, 1 thin. **PAM changes the arm of 0 of 3 routed leaves** (identical arms for v4 and v4 + PAM). MODEL_FADE held out per leaf, v4 vs v4 + PAM (net per contract, games): bin 2 -0.048 vs -0.048 (30); bin 3 -0.142 vs -0.121 (27); bin 4 -0.032 vs -0.036 (52 / 51). Differences are far below what 27-52 games can resolve (detectable |net| ~0.10-0.14 per leaf at sd 0.30).

## (c) Calibration, last
Brier v4 0.1891, v4 + PAM 0.1948, market 0.1529; PAM - v4 **+0.0057 [+0.0027, +0.0088]** (worse); log loss 0.564 -> 0.577. A calibration loss is not money, and neither is a gain.

## Routes
**Changes nothing at this n for the tree: 0 leaves change arm; PAM moves 62 of 397 moneyline decisions (38 into a bet, 20 out, 4 flips) with net -1.50 contracts, interval spanning zero at a detectable >= 0.024 per game.** The engine's PAM shifts (sd 1.36 pts of margin, from 508 training games, wing and creator share dominant) are not supported out of sample; read as "PAM as a v4 input does not help the moneyline; hypothesis closed for this form (EXP-NBAPAMENG-001, parked for R&D)": a refit with the full 2026-27 PIT history, the spread / total families (no 2025-26 quotes exist), or the v3 base would be new tests.
Limits: one family (moneyline), Feb-Apr only, 3 routed leaves, shifts fitted on 508 games, no multiple-comparison correction needed (one primary).
