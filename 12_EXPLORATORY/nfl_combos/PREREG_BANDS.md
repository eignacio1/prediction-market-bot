# COMBO arm pre-registration EXTENSION - per-band cells (W142.1, EXP-NFLCOMBO-003)

**Last reviewed:** 2026-12-04. Committed **before any NFL combo row exists** (the writer is still NOT installed; `nfl_combo_shadow_install` awaits the operator's
approval by name). `PREREG.md` (EXP-NFLCOMBO-001) and `PREREG_EXT_PLAYER_LEGS.md` (EXP-NFLCOMBO-002) are **not edited**. Measures: BREADTH **B1** (3 registered cells
`nfl_same_game_combo` T1 / T2 / T3 become loggable) and **B4** (parlay family, NFL). Arm: pot of gold, first retail-flow class ("beating buddy off his phone placing
parlays, that's the first step", operator 10-16). 0 surface added by this commit (the cron is already registered, paused).

## What is added
1. **Band tag.** Every row carries `band` from `pregame_shadow/bands.py` (T1 12-48 h, T2 4-8 h, T3 15-60 min before kickoff; None between windows) and `line_source`
   ("schedule" or "kalshi_ladder"). The three cells are `(nfl_same_game_combo, T1 | T2 | T3)`; a row belongs to the cell of its band. None-band rows are logged and
   belong to no cell.
2. **Window 0-24 h -> 0-48 h** so T1 rows exist. EXP-NFLCOMBO-001's scored rows (nearest T-120 min and T-30 min) lie inside 0-24 h and are **unchanged**; rows beyond
   24 h are outside its frozen population.
3. **GG-2045 input fix.** The box schedule (`schedule_extended.parquet`) has no closing lines. Main lines are then the Kalshi KXNFLSPREAD / KXNFLTOTAL ladders
   (mid-price, linear 0.5 crossing, never extrapolated: the W141.4 reading) and the board library is the frozen committed `nfl_board_library.csv`. A game with no
   straddling ladder gets no board and its combos are unpriced. This is a different anchor than EXP-NFLCOMBO-001's nflverse closing line: **ladder-anchored rows are
   a separate stratum (`line_source`), not pooled with schedule-anchored rows in any look.**

## Per cell (T1, T2, T3 identical except the window)
- **Population:** NFL same-game Kalshi combos, game kicking off inside the band's window, quoted (bid or ask with size) or in the 5% hash sample of unquoted; one row per combo per run.
- **Test:** EXP-NFLCOMBO-001's: arm net after costs per leaf (pot_of_gold / fade_yes / fade_no / ride / no_bet), scored rows only (`engine_p` not null, no flags, a quote showing, settled), cluster-robust by game.
- **Judged n:** 250 scored rows per leaf from >= 40 distinct games (variance-derived in PREREG.md). No score is read below it.
- **Modal outcome (stated before looking): coverage only, no verdict, P ~ 0.95.** Reason: 11-29 measurement, 62 of 4,024 in-schedule combos fully priced (1.5%) and 5 quoted; ~6 weeks of season left. Expected 2026 output: counts of combos seen, priced, quoted per band and the T3 hit rate of a 2-hour cron. First look with a chance of judged n: after Week 10 of 2027 (2027-11-16), and only if the quoted-and-priced share rises.
- **Not claimed:** no fills (shadow only), no edge, no verdict. Fee multiplier for combos remains unverified; ML-leg rows keep `ml_tie_rule_unverified`.

## Cadence caveat (measured, not fixed here)
The registered cron is every 2 h at :23 on Sun / Mon / Thu / Sat. A 45-minute T3 window is hit by one run only when a run lands 15-60 min before kickoff; 18:00Z and
21:05Z kickoffs are hit, 21:25Z (and similar) can be missed. The run line reports `bands` counts so the T3 shortfall is a number. A denser T3 schedule is a separate
cron change for the operator; it is not made here.

## Hypothesis closed / not closed
None closed. Nothing here closes a cell, market or arm.
