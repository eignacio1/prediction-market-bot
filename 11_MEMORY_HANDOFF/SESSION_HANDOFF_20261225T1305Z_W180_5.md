# Session Handoff — 2026-12-25T13:05Z

<!-- session-meta
task_id: W180.5
tier: STANDARD
timestamp: 2026-12-25T13:05:00Z
commit: 6166a03
one_line_summary: W180.5 NHL player price: role layer beats old 4/4, distance to Kalshi goals 3.59c->1.70c, points 5.05c->3.37c; OFF
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NHL players)
gap_delta: distance to Kalshi (451 games) goals 3.59c->1.70c, points 5.05c->3.37c (12_EXPLORATORY/nhl_player_180/RESULT_W180_5.md); built OFF, R1 unchanged
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

**Trigger:** clean cutover, block complete.

## 1. RESULT
Source: `12_EXPLORATORY/nhl_player_180/RESULT_W180_5.md`; game sheet `GAME_SHEET.md`; table `YARDSTICK.md`.
- Judge (2025-26 + Oct 2026, 1535 games, simulated output), log loss x1000 vs old layer: goal -8.06, assist -1.48, point -5.98, 2+ -3.60. 4/4, all Holm p < 0.001.
- Kalshi ruler (451 games): points lean -2.21c -> -1.48c. Before 11-01, log loss minus mid x1000: goals 7.20 -> 0.39, points 9.04 -> 3.86 (still behind).
- Linemates added nothing (assist +0.08, point -0.33, p .07; 2026 assists worse). Opponent split did not help. Both out.
- Five biggest misses (points, spread <= 5c; new vs Kalshi): Rinzel .248/.515, Simashev .169/.435, Harley .347/.595, Kapanen .265/.505, McDavid 2+ .372/.600.
- Why points ran low: one league-wide prior for all positions, and PP share assumed as ice time squared. Assists-per-goal was not the cause.

## 2. METHODS
M2 (ice time, rate, shrink to position), M1 (simulated distribution), M6 (linemates, tested, rejected), M10 (shifts of played games only). Seals held: no outcome from 11-01 on was joined to a quote. Intervals clustered by game, Holm across four.
LIBRARY: M2 - shrink player rates to the position mean, not the league mean; that was most of the points lean.

## 3. TO RUN
No box keys, no install. Switch-on needs the operator's approval by name: (1) confirm the box pulls NHL shifts daily; (2) read box memory and run time with `PM_NHL_PLAYER_DRAWS` on; (3) set `PM_NHL_PLAYER_USAGE=1` and read one day of rows.

## 4. OPEN FOR THE WINDOW
- Shipped version is a post-hoc choice over the declared one (with linemates, also 4/4).
- Switch-on approval.
- What Kalshi likely knows that we do not (inference, untested): tonight's lines and units, rookies and new signings, how far stars sit above position average.

## 5. NOT VERIFIED
- No shifts for 74 regular-season games, 2026-10-13..10-22.
- Box shift-store freshness, box memory and run time with the switch on.
- Exploratory scripts were not rerun after the write-fence edit (compile only).
- "Last game's unit" is implemented as a 4-game half-life over recent units.
- 2025-26 had already been seen once by W175.2. No assist quotes exist. Same-game combos stay unpriceable (GG-2155).
- Prepush cut 41 tests of modules that read a changed file.
