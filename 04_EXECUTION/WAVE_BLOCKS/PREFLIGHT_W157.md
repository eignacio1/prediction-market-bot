# Pre-flight, Wave 157 (SW-11, 2026-12-09 ~23:40Z) - filled before the first block; every row a fresh read at origin/main 88064e1 unless named

| Item the wave touches | State now | Source | Read by |
|---|---|---|---|
| LEAF-MAP-FWD recorded looks | 83 entries in `looks`; none of the 12-05 09:52Z run's 29 first looks (e.g. L\|NHL\|NHL_GAME_TOTAL\|T2\|2\|up, POOLED\|NHL absent) | 12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_LOOKS.json (json load); results/20261205T095219Z_leaf_map_forward_read.md (29 look lines with BH) | window |
| How a look gets recorded | the window copies a run's `new_looks` into the looks file the same session (scorer docstring l.5-7); a recorded test is never re-scored | scripts/leaf_map_forward_read.py l.5-7, l.77, l.94 | window |
| Engine-cell second looks | NFL cells n=150 projected 12-15 .. 12-20 (ML T1/T2 12-15, ML T3 12-16, SPREAD T1/T2 12-15, TOTAL T3 12-20); verdict column "KEEP ACCRUING" | 04_EXECUTION/PROOF_CALENDAR.md l.13-18 (box read 12-05) | window |
| NBA T1/TT1 second look | 12-16 .. 12-17 | refreshed POWER_LEDGER.md on PR #785 branch | window |
| Evening memory consumers | silent_arms (prediction_market_bot.pregame_shadow.silent_arms) 138-160 MB at the evening lows; run_nhl_shadow_staked.py 165 MB after #760 (14:03Z); demo_fill_forward_report.py 349 MB at 11:30Z; calibration_engine.py 137 MB at 13:53Z | results/20261209T1609Z_mem_sample_read.md (12-09 rows) | window |
| silent_arms is a monitor, not a runner | module src/prediction_market_bot/pregame_shadow/silent_arms.py (main at ~l.850) | file read | window |
| Earned leaf | flipped live 12-08 (taker, Kelly 0); did NOT replicate (H-LEAF-REPL-1); qualification is a DRAFT for Earl | PREREG_QUALIFICATION_DRAFT_W146_1.md l.1; CLAUDE.md window lines; DECISION_LOG 12-08 | window |
| Demo fills | ~0 a day since 12-02; fills were production-priced crossing (155.1); demo_liquidity_read_tape_1208 is TO RUN | SESSION_HANDOFF_20261209T2143Z_W156_1.md | window |
| NFL multigame | built OFF, pooled PREREG DRAFT (not frozen); NHL not built (GG-2078, on PR #786) | SESSION_HANDOFF_20261209T2250Z_W156_4.md one_line_summary + TO RUN | window |
| Open PRs | #783 #784 #785 #786: CI re-running after the window merged main in (88064e1 fixed the guard the window broke) | GitHub REST 23:35Z | window |
| H-POOLED-2 | 156.2 stopped: no candidate, no draft | PR #781 title + SESSION_HANDOFF_20261209T2100Z_W156_2.md | window |
| GG-2076 sd read | built, fixtures only; TO RUN by the window by 12-12 | same handoff, TO RUN line | window |

Mechanical gate: `python3 scripts/wave_preflight_check.py --text /home/claude/w157_now.md` (result recorded under the wave's Audited line).
