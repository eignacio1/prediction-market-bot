# COMBO arm pre-registration EXTENSION - NBA per-band cells (W143.2, EXP-NBACOMBO-002)

**Last reviewed:** 2026-12-04. Population is **forward from this commit**: rows written after the box pulls it carry `band`. `COMBO_PREREG.md` (EXP-COMBO-001) is **not edited**;
its frozen T-120 (105-135 min) and T-30 (20-40 min) rows, the 12 leaves, the scored-row filter and judged n are unchanged, and no existing ledger row is rewritten.
Measures: BREADTH **B1** (+1: `nba_same_game_combo` T3 loggable) and **B4** (the NBA parlay family is counted in the registry where it already logs). Arm: pot of gold, first
retail-flow class (operator 10-16, "beating buddy off his phone placing parlays, that's the first step"; DOCTRINE section 6). Surface: 0 (the :41 hourly cron is live; no install).

## What is added
1. **Band tag.** Each new row carries `band` (`pregame_shadow/bands.py`: T1 12-48 h, T2 4-8 h, T3 15-60 min before tip, else None) and `band_model_id = nba_combo_shadow_w143_2`.
   `model_id` stays `nba_combo_shadow_w128_2`. History is banded **on read** by `bands.row_band(row)` from `minutes_to_tip` (same windows); the ledger is append-only.
2. **Cell `(nba_same_game_combo, T3)` -> SHADOW.** A row belongs to the cell of its band. Rows of 0-15 min and 60-180 min are logged and belong to no cell.
3. **Window unchanged: 0-180 min.** So only T3 is reachable. T1 and T2 are *not built* (below).

## T3 cell
- **Population:** NBA same-game Kalshi combos, game tipping 15-60 min out, quoted (bid or ask with size) or in the 5% hash sample of unquoted; one row per combo per hourly run (so a combo
  can appear once, sometimes twice, in a 45-minute window).
- **Test:** EXP-COMBO-001's per-leaf net after costs (pot_of_gold / fade_yes / fade_no / ride / no_bet), scored rows only, cluster-robust by game. Leaves: legs {2-3, 4-6, 7+} x team leg {yes, no};
  the window axis collapses to the band. EXP-COMBO-001's T-30 row nearest 30 min is inside T3 and is the same row; its T-120 row is in no band.
- **Judged n:** 250 scored rows per leaf from >= 40 distinct games (variance-derived in COMBO_PREREG.md). No score is read below it.
- **Modal outcome (stated before looking): coverage only, no verdict, P ~ 0.9.** Box read 2026-12-04 (12,224 rows, 42 games, 2026-11-27 to 12-04): 7,808 rows derive to T3, 1,836 of them with a
  quote showing; but scored rows also need `engine_p` (every leg priced), no flags and `mc_se <= 0.01`, and that share is the unmeasured part. The first look is the quote-and-price availability one.
- **Not claimed:** no fills, no edge, no verdict. Combo fee multiplier remains unverified.

## T1 (12-48 h) and T2 (4-8 h): measured, not built
Method: the box ledger (a real NBA slate stream, 7 days), not a local replay. 12,224 rows x 1,691 B = 20.67 MB over ~6.2 days = **3.3 MB/day today** (0.013 %/day of the 24.9 GB disk).
A run-game (one hourly run, one game) writes a mean of 103.6 rows = 175 KB; 42 games / 6.2 days = 6.8 games/day.

| Window | Extra hourly runs per game | Extra MB/day | Extra %/day | Gate: 74 + 30 x (0.50 + 0.013 + extra) |
|---|---|---|---|---|
| none (today) | 0 | 0 | 0 | 89.4 (and 89.0 without the 3.3 MB) |
| T2 4-8 h | 4 | +4.8 | +0.019 | 89.6 |
| T1 12-48 h | 36 | +42.8 | +0.172 | 94.2 |
| both | 40 | +47.6 | +0.191 | 94.8 |

The gate (`data_offload_install.py`, GG-2049) refuses when the projected 30-day disk is >= 80 %. **Existing growth alone (+0.50 %/day) projects 89 %, so no addition passes, T2's 4.8 MB included.**
T1 and T2 therefore stay NOT_IMPLEMENTED; nothing is built behind a flag. Revisit when GG-2049 cuts the existing growth below ~0.20 %/day.
Assumption not measured: rows per run-game at 4-48 h equal the 0-180 min mean (quotes could be thinner far out; the open-combo list is fetched in full either way, so request cost is unchanged).

## Hypothesis closed / not closed
None closed. Nothing here closes a cell, market or arm.
