# Session Handoff — 2026-12-24T01:15Z

<!-- session-meta
task_id: W176.3
tier: STANDARD
timestamp: 2026-12-24T01:15:00Z
commit: f1008a5
one_line_summary: W176.3 floor table built; in-game floor leaf closed (mid move toward the gap 0.00c [-0.37,+0.37]); no bet
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b)
gap_delta: one factor class (NBA floor value) built and tested as an in-game split, scored per leaf; applied to no arm (RESULT_W176_3.md)
pattern_sweep: n/a (no defect on main fixed)
surface_delta: 0
-->

## RESULT
Hypothesis closed (W176.3 T4-LINEUP, parked for R&D); leaf = no bet; no pre-registration draft. Source: `12_EXPLORATORY/nba_floor/RESULT_W176_3.md`, `judge.json`.
- **Leaf:** 0.00c [-0.37, +0.37], 160 games, 877 windows; real minus placebo -0.20c [-0.76, +0.35]; taker -3.60c [-3.97, -3.21]. Detectable effect 0.62c.
- **Unseen possessions 2025-26** (MSE gain over team season average): all 0.00153 [0.00121, 0.00184]; Q4 0.00150 [0.00074, 0.00225]; last 5 within 5 0.00122 [-0.00032, 0.00277]; 6 or fewer season starters 0.00183; 7 or more 0.00059.
- **Operator's question:** 13 attempts, 11 guards, none above 2. It ranks nobody. Stops being thin only at any zone, any five, any opponent (split-half 0.53).
- **Name misses:** 65 of 78,675 slots, 7 players.

## METHODS
M2 (ridge to player and role), M3 (quote a full minute after the change), M4 (one primary, one look), M7. Checked: look-ahead (dated ratings, date guard), score in disguise (matched placebo), stale stamps (60 s wait; pre-quote move +0.01c).
LIBRARY: M3 - size the detectable effect from the fit half's per-game sd before the look (0.6c here, not the 2c guessed from price swings).

## TO RUN
Nothing. No box key, no install.

## OPEN FOR THE WINDOW
- 176.2: substitutions showed no price move; do not expect the floor gap to add to the in-game price on the winner line.
- Kalshi's 2026-27 `rotations` list has no wall clock and no period-start entry: anything live on lineups needs another source for both.

## NOT VERIFIED
Box figures (all run on the Mac); whether a `rotations` entry is the five before or after its clock; 2026-27 name match rate; Kalshi change stamps against broadcast time; why 16 games had no feed. The committed book is as of 2026-07-01 (stale for 2026-27). `example.py` needs depth data from the W171.5 worktree.
