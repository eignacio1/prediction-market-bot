# Session Handoff — 2026-12-22T23:12:15Z (W171.1, condensed: over close-out budget and operator leaving)

<!-- session-meta
task_id: W171.1
tier: STANDARD
timestamp: 2026-12-22T23:12:15Z
commit: 5bf0994
one_line_summary: W171.1 forward-look ledger, counter sport fixes, Inputs preflight check, 19 closed hypotheses; box run TO RUN
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P3, P1
gap_delta: none scored; proof_scoreboard live rows 71 -> 64 after merging double listings (scripts/proof_scoreboard.py)
pattern_sweep: checked every COUNTERS row against its hypothesis row (3 wrong sport: PAM-7, ARCH-1 -> NBA; PAM-8 -> NHL), test added
surface_delta: 0 running components; +1 read-only box key forward_look_ledger_read (not installed, not scheduled)
-->

## RESULT
Repo-side, `forward_look_ledger.py --today 2026-12-22`: RED-UNREAD 0, RED-SILENT 0, RED-PAST 1 (H-INPLAY-NFL-1, look 12-15, n=0 of 40),
NO-RECORDER 13, UNREACHABLE 8, PER-LEAF 1, OK 41, total 64. Silence is unchecked for 41 rows because the schedule is unreadable off the box. Every state
is covered by fixtures in tests/test_w171_1_forward_look_ledger.py. Peak RSS 73.7 MB locally.

NO-RECORDER: EXP-MLBSIM-001, EXP-NBAMATCHUP-001, EXP-NBAMULTI-001, EXP-NFLCOMBO-001/-002/-003, EXP-NFLD1-001, EXP-NHLINPLAY-003,
EXP-POTEVID-001, H-DEPTH-NBA-S7, H-EXEC-5, H-INPLAY-NFL-2, H-PROPS-SHAPE-1.

UNREACHABLE (projected/needed): E12 1417/2500, EXP-041 193/500 (needs two seasons), H-DEPTH-ARCH-1 1039/1073, H-DEPTH-NFL-COV-1 98/1073,
H-DEPTH-PAM-5 1060/1100, H-DEPTH-PAM-7 1039/1073, H-DEPTH-PAM-8 1046/1073, H-DEPTH-PAM-WR-1 95/1073. The 1073 figures are per leaf.

Also: scoreboard merged EXP-036/037/038, 039/040, 042/043, 044/044b/044c, E05, E07, E08. Registry: 19 cells got a ClosedHypothesis
(NFL_SPREAD T1-T3, NFL_TEAM_TOTAL T1-T3, NFL_GAME_TOTAL T3; NBA moneyline, spread, game total, team total T1-T3). SHADOW, no closed arms;
their citing_decision is now the W112.2 string. NFL_GAME_TOTAL T1/T2 keep their n=60 record. preflight: every block needs Inputs:.

PER-LEAF (need is per leaf, ledger counts all games) and daily ride-board files came from window commit a256620 on this branch.

## METHODS
M4, M9 (streaming ledger reads, capped box key). Checked: no outcome read (test), games not rows as n, peak memory measured locally only.
Web search: blinded monitoring reports pooled enrolment only; nothing specific found on projecting accrual.

## TO RUN
1. forward_look_ledger_read (MemoryMax 200M, outside 16Z-04Z): box states. Expect H-INPLAY-NFL-1 to show RED-SILENT (recorder blind since 12-04).

## OPEN FOR THE WINDOW
- What to do with the 8 UNREACHABLE (nothing parked).
- E07 / E08 row text (400 per cell / 100) disagrees with the EXP-044b/c rows (1,200); ledger uses 1,200.
- LOOK_DAY.md addenda say RULED_OUT closes the FADE arm; DOCTRINE says no arm closes. Not edited.
- Scan shows 13 doctrine files and CLAUDE.md Right-now RED from the primary tree (old branch); not this block's files.

## NOT VERIFIED
The box run; peak memory on the box; CI on the final head (not waited on). CI's first run on PR #864 failed 1 of 9167 tests
(EXP-047 reader audit: the new script was not listed); fixed by adding it to tests/test_w144_5_ledger_rotation.py AUDITED. prepush_check
does not select that test for these files, so CLEAN did not predict it. prepush_check CLEAN (1230 passed) at 2d72dee, before this docs-only edit.
After merging the window's commits: CLEAN (1247 passed) at 67c31e5.
