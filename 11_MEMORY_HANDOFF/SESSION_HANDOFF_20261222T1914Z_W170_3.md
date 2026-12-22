# Session Handoff — 2026-12-22T19:14Z

<!-- session-meta
task_id: W170.3
tier: MICRO
timestamp: 2026-12-22T19:14:39Z
commit: f8fd3ad
one_line_summary: W170.3: availability at Muse's timing is a pre-game prior, not a timing edge; 10/10 net tests below zero
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2
gap_delta: one EXPLORATORY answer, no frozen verdict (RESULT_W170_3.md); no measure moved
pattern_sweep: n/a (only defect was a team-name spelling in the new script, fixed there)
surface_delta: 0
-->

## RESULT
The price has already moved by the time Muse's snapshot holds the news. Taking it at snapshot+2 min loses about 2–3¢ a contract after
the fee in all 10 news × market cells (BH, all below zero). Share of the move done before the snapshot: NBA 1.21 moneyline / 1.22 spread /
1.70 total; NHL 0.69 total, 1.53 spread; NFL game lines barely move at all. Hypothesis closed (EXP-W170-3, parked for R&D).
Latency: NBA half-move done 1.5–3.5 h before our snapshot; NHL 1–1.7 h, but only about 0.4¢ is left after the source publishes, so a
faster Muse slot alone does not pay; NFL nothing to catch. Full: `12_EXPLORATORY/info_arrival/RESULT_W170_3.md`.

## METHODS
M7 event study on Kalshi 1-minute candles; M2 starter filters from earlier games only; M4 game bootstrap and BH over 10 tests. Failure
modes checked: look-ahead, both-teams-news games, survivor cells, a mapping bug that dropped 52 snapshot rows (fixed). Web search ≤10 min.

**Add-on (Muse schedule):** `12_EXPLORATORY/info_arrival/MUSE_SCHEDULE_RECOMMENDATION.md`. Keep current run counts; availability feeds priors. NBA game-line move is mostly done by 6 h before tip (77% still ahead at 8 h). Optional 2-week 8 AM PT NBA injury-report test (untested, not a trade).

## TO RUN
Nothing.

## OPEN FOR THE WINDOW
- Muse slot timing: do not move it for trading on the strength of this. Availability stays an engine input.
- NBA lineup feed has no source publish time and has been down since 12-08 (GG-2070).
- The session scan shows CLAUDE.md RIGHT NOW and all 13 doctrine files RED stale. Outside this block, not touched.

## NOT VERIFIED
NFL player props (none measurable); Kalshi settlement for a player who does not play; fill depth; trade prints (end 11-08, unused);
"not the season starter" is not the market's expectation. Spread paths include games from 12-14; no H-POOLED-1 arm P&L computed.

## CLOSE-OUT NOTE
- Strategic decisions: none. Claimed STANDARD, closed MICRO (no src/, no decision, no GG/ADR).
- The 19:37Z W170.3 "CLOSED" claim row on main is wrong: PR #858 was still open. It came from running close_session_claim.sh in a clean main worktree, where HEAD is trivially on main. The later "MERGED: NO" row is the true state.
- Resume: `gh pr view 858`
