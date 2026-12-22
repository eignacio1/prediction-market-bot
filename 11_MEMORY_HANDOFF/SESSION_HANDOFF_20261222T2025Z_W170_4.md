# Session Handoff — 2026-12-22T20:25Z (W170.4 DESK-MOVE)

<!-- session-meta
task_id: W170.4
tier: MICRO
timestamp: 2026-12-22T20:25:00Z
commit: 721f9e7
one_line_summary: W170.4: no follow-the-move rule survived; one fade cell beats ride but loses 5.6c after costs (EXPLORATORY).
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E2 (P&L per filled bet)
gap_delta: none (theoretical replay; no fills)
pattern_sweep: own new scripts only: unfenced writes (3 files) and a plain archive glob (1), fixed; guard tests cover src/scripts/12_EXPLORATORY
surface_delta: 0
-->

## Strategic Decisions
None.

## Result (EXPLORATORY, not execution evidence)
- BH q=0.10, 1116 tested: 142 survivors = 141 no_bet (entry cost, 135 at 6h+), 1 fade, 0 follow.
- Fade: KXMLBF3 k4 1h 6-24h, +3.0c vs ride [0.5,5.4], 551 games; own net -5.6c; gone at spread <=4c.
- Mechanism label: news NOT checked (no event list before the seal), so neither information nor overreaction.
- Add-on: NBA team total overlaps LATE-1 (same effect); NFL game total is MID-1's entry cost. Drafts H-MOVE-WAIT-1 / H-MOVE-FADE-1, not frozen, key `desk_move_read` not wired.
- Methods: M7, M5 paired replay, M4 BH. Detail: `12_EXPLORATORY/line_moves/RESULT_W170_4.md`.

## Not verified
169.5 prints / resting fills; depth; ~20-min snapshot cadence; games without a logged start excluded; one season, mostly MLB; d gap untested.

Hook scan RED on CLAUDE.md Right-now and doctrine freshness: outside this block.

## One thing pending
Merge the PR.

## Resume
`gh pr list --head session/20261222T184903Z-w170-4-desk-move`
