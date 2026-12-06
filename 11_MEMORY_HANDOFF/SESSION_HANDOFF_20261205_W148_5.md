<!-- session-meta
task_id: W148.5
tier: STANDARD
timestamp: 2026-12-06T20:01:00Z
commit: c18c8e1
one_line_summary: W148.5: B1H map fixed (NFL in-play case bug, combo, pass-yds), offline T5 dry run, flip lines + ARITH decision; PR #741 draft, CI pending
gg_touched: GG-2059
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B1H
gap_delta: none today (63/129 box 12-05T17:13Z); +4 when T5 writes, +4 more if ARITH decision is yes
pattern_sweep: lower-case ledger names vs enum-name lookups searched in src/ scripts/ tests/: only distance_to_optimum.cell_ledger was case-exact; fixed; silent_arms globs *.jsonl so unaffected
surface_delta: +0 running components (one read-only box task, one offline script)
-->

# Session handoff — W148.5 (B1H + NFL T5 flip readiness)

**Strategic Decisions This Session:** none made; one queued for Earl (ARITH on API-Sports, 6-min cadence, new addendum; window recommends yes).

- B1H map bug: NFL in-play files are lower case, the map looked up upper case, so ARITH "no rows" is unverified. Fixed; combo (band filter), pass-yds (pre24h slot), MLB hits (out of season) mapped from writer code, NOT the box.
- Offline T5 dry run (`scripts/nfl_t5_dryrun.py`): 11-29 Sunday (10 games) 56-59 calls, max 30/UTC day, 5,040-5,460 rows (upper bound), 58 MB RSS on the Mac (not the box). Unit of the timer unverified (circular).
- Flip lines, call-budget table, ARITH decision: `04_EXECUTION/W148_5_NFL_T5_FLIP_AND_ARITH_DECISION.md`. GG-2059 opened (silent-arm probe would stay green on `apisports_capture.jsonl`).
- B1H: 63/129 unchanged (box 12-05T17:13Z); +4 when T5 writes. Not re-read on the box.

**One thing pending:** after 04Z, file `b1h_ledger_listing_read` and correct the map; stage 1 flip (`PM_NFL_INPLAY_SOURCE=apisports`) is the window's call. PR #741 is draft, CI `test` was pending.
**Resume:** read the decision doc above, then `gh pr view 741`.

**Update 2026-12-06 (operator "proceed with the recommendation"):** ARITH on API-Sports decided YES as `EXP-NFLINPLAY-003` (pre-registration + sha256 committed, DECISION_LOG row, queue marked decided). No code/env/cron. Next block: runner change behind a default-OFF flag, then window switch-on with the T5 flip. Earliest rows ~12-08 (if stage 1 goes in 12-06) or the 12-13 Sunday; first scored look not before late December (>= 40 games per cell).
