# Handoff W147.3 - PROOF: the earned leaf's archive closing line, and throughput (2026-12-05)

**Purpose / measure:** PROOF. CLV_archive coverage and value for `L|NFL|NFL_SPREAD|T3|4|down`; a THRU row in the distance table. Merged as 564549f (PR #734); box at 7a0db3bb carries it (`deploy_truth_read` 22:08Z).
`vision_pillar: PROOF` · `gap_measure: GG-2058` · `surface_delta: +1 read-only box task (closing_line_read), no new cron/service` · `pattern_sweep:` the ledger-read lint caught one new whole-file read (the PROOF_CALENDAR table); marked bounded.

## Result (box `closing_line_read`, 2026-12-05T22:09:53Z, results/20261205T2209Z_closing_line_read.md, peak RSS 23.1 MB of 60)
- **Coverage:** 111 of 116 leaf rows (95.7%) have an archive mid after the row and before kickoff; 22 archive days read, 0 missing. Close is a median 14.9 min before kickoff (p90 19.9); entry-to-close median 37 min. 5 rows have no later archive mid.
- **CLV_archive (descriptive, 36 games / 111 rows, all baseline games; 0 post-look games yet):**
  - vs the taker price paid (ask): **-0.0053 per contract, 90% game-clustered [-0.0062, -0.0043]**, 9% of rows positive.
  - vs the side's mid at entry: **+0.0001 [-0.0008, +0.0011]**, 13.5% positive.
- **Reading:** between entry and ~15 min before kickoff the price did not move toward the position. The ask-based figure is about the half-spread paid, and the mid-based one is zero. The leaf's +0.075 settlement net does not show up as closing-line movement. Descriptive only: H-MEAS-1 licensed CLV as a P&L stand-in in 1 of 50 cells, so it is never a verdict.
- **The PREREG's modal outcome was wrong** ("CLV expected positive at the ask on the baseline"). Reported as it is.
- The frozen CLV recomputed beside it still reads "not measurable" (116 of 116 rows are their ticker's last shadow row). Kickoff cross-check: `start_time_utc` equals `ts + horizon_hours_to_start` on all 116 rows.

## Throughput (THRU row, `scripts/distance_to_optimum.py`)
Scored looks per week per sport and each open test's next look date, parsed from the generated PROOF_CALENDAR. Window 56 days from the calendar's own box read. On the repo's calendar it prints STALE (box read 2026-11-05, 30 days old); its dates before today are "re-read", not looks taken. Window to do: CLAUDE.md pillar-table entry and DECISION_LOG line for the new row (definition change).

## Needs your decision
> Amend the frozen PREREG CLV (PREREG_DECAY_WATCH_W146_1 s.2) to define the close as the last archive mid before kickoff? My view: yes, as a dated amendment. The shadow-row close can never be measured for this leaf and the archive close covers 95.7% of rows. Not edited here.

## NOT verified
- THRU against a fresh calendar (needs a `proof_calendar_read` box run, then `proof_calendar.py --input`); it was only run on the stale repo copy and on fixtures.
- Post-look games (none have settled since the look): CLV for them is empty.
- Whether the archive's 20-min cadence biases the close (it is the last poll, not kickoff); markets that closed before kickoff would have no later row.
- CI: `test` green. `guard` red on "Gaps-by-arm index is current", identical on main's earlier pushes; not touched here. `test_other_rows_are_unchanged_by_the_prize_row` is clock-flaky (as_of to the second); pre-existing, not fixed (Hard Rule 11).
