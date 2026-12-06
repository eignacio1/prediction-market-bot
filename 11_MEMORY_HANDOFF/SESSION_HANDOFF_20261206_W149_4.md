<!-- session-meta
task_id: W149.4
tier: STANDARD
timestamp: 2026-12-06T22:05:00Z
commit: see PR #744
one_line_summary: W149.4: ARITH on API-Sports built behind PM_NFL_INPLAY_ARITH_SOURCE (OFF, byte-identical proof); dry run 116 calls / 22-24k ARITH rows / 62 MB (Mac); flip is install-class
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B1H
gap_delta: none today (switch OFF); +4 NFL ARITH cells when the window flips and rows are fresh (first rows 12-08 to 12-13)
pattern_sweep: signature change (poll_due, ScoreState.period) swept src/ scripts/ tests/ deploy/ .claude/: consumers are run_nfl_inplay_shadow, nfl_t5_dryrun, tests only; the 11 H-EXEC-4 Look 2 modules import clean and reference none of them
surface_delta: +0 running components (code behind an OFF switch; no cron, env or registry command change)
-->

# Session handoff — W149.4 (ARITH on API-Sports, switch OFF)

**Strategic Decisions This Session:** none made. Four items for the window, below.

- Built to EXP-NFLINPLAY-003 (sha `91bb8293…` verified): `PM_NFL_INPLAY_ARITH_SOURCE=apisports` makes the existing runner also write the four `T4NFL-ARITH` files Q1-Q4 (Q4 tagged, drive term off, `source=apisports`, `mode=arith_no_drive`), HT/OT counted not priced, no price while `PM_NFL_INPLAY_TIMER` is undeclared, 6-minute polls across [kickoff, +4.25 h] under the switch only.
- **OFF proof:** golden written by the base runner (bd5e52a); current code with the switch unset/empty/espn/0/on is identical row for row (byte-identical on the Mac; in CI floats are compared to 1e-9 because libm differs in the last digit of a price) (`tests/test_w149_4_nfl_arith_apisports.py`).
- Found and fixed while testing: `ScoreState.period` was hard-coded 4; Q1-Q3 rows would have said period 4. T5 (Q4 only) unchanged.
- **Numbers (Mac, synthetic 11-29, 10 games):** calls 116 = 60 + 56 (matches -003), ARITH rows 21,980-24,080 (upper bound), T5 4,690-5,460, peak RSS 61.7-62.6 MB (OFF control 58.3 MB, 56 calls, 5,040 rows = W148.5's). 13-game Sunday with both on: 60 / 56 calls per UTC day vs soft 80 / hard 90 / 100.
- **Flip lines and the install-class answer:** `04_EXECUTION/W149_4_NFL_ARITH_APISPORTS_FLIP.md`. **Install-class:** env lives in the crontab command; the existing `nfl_inplay_install` no-ops on an installed block, so the window needs a block-rewriting task and Earl's yes by name. No promote line (ARITH cells already SHADOW under 001).

**For the window (flagged, not decided):**
1. -003 says Q1-Q4 (What is tested) and Q1-Q3 (Build). Built Q1-Q4 with Q4 tagged.
2. Team total keeps `team_total_ext_unvalidated_no_drive`, not `arith_no_drive`.
3. ARITH ledger files are shared with 001's ESPN-era rows: any scorer must filter `source == "apisports"`.
4. A slate with an early game (9:30 ET) simulates to 95 calls on one UTC day > soft 80; budget refusals would hit T5's late Q4 polls. None scheduled in December.

**NOT verified:** no live capture (timer unit, API-Sports lag, real Q1-Q3 books); RSS is the Mac's, and ARITH polls run through the box's 17-21Z low-memory window from kickoff; the timer unit (cron/systemd) untouched; `test_runtime_registry` / `test_data_sources` need Python 3.11 `tomllib`, not available on this Mac (TOML parsed with `tomli`; CI runs them).
**Look 2 import check:** the 11 modules named in the wave rules import clean; none reference the changed files.
