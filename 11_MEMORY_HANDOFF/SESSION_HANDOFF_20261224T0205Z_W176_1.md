# Session Handoff — 2026-12-24T02:05Z

<!-- session-meta
task_id: W176.1
tier: STANDARD
timestamp: 2026-12-24T02:05:00Z
commit: 361a127
one_line_summary: W176.1: Kalshi live reader, NFL source and NBA in-game recorder built OFF; scores match 60/60; feed speed not shown
gg_touched: GG-2037 (updated, open), GG-2171 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B1, R1
gap_delta: none (everything is built OFF)
pattern_sweep: span-only clock test fixed in its one place (kalshi_live.clock_usable); LAR/LA, JAC/JAX code mismatch in the ESPN and API-Sports paths registered as GG-2171, not fixed
surface_delta: +1 registry entry (cron.nba_inplay, paused); 0 running
-->

## RESULT
Full: `12_EXPLORATORY/w176_1_kalshi_live/RESULT_W176_1.md`.
- Period and final scores match: NFL 30/30, NBA 30/30 (`verify.json`). Missing reference events: NFL 19 of 4,469; NBA 0 of 15,657.
- Replay (`replay_summary.json`): NFL 173 of 194 live minutes have rows, the other 21 a counted reason; NBA 130 of 130. 0 silent.
- Delay, live: our sight minus Kalshi's own first stamp, p50 2.8 s NBA, 3.4 s college football (not NFL). Delay from the play: **not
  measured**. NBA price moved a median 16 s before the feed showed the score (10 cases, confounded). **Speed for ADR-0068 is not shown.**
- NBA recorder live: 11 games, 11,835 rows, 45 MB peak (Mac). NFL replay 59 MB (Mac).

## METHODS
M14 one normalised state, unknown shapes fail closed; M12 STALE and BLIND separate, every live minute a row or a reason; M3 delay against the
quote with our fetch time; M9 one batch call, peak memory measured. Failure modes checked: lagging status, old state read as live,
compressed stamps.
LIBRARY: M14 - a venue's finished-game `first_seen` stamps are not event time; test the largest gap, not only span and order.

## TO RUN
NFL, for 12-27: (1) register EXP-NFLINPLAY-004 (operator: pre-registration); (2) apply `nfl_inplay_switch/patches/flip_k_kalshi.patch`
instead of stages 1-3, run the FLIP_RUNBOOK tests, `claude_md_now.py --write`; (3) box memory gate (280 MB); (4) `nfl_inplay_switch_install`,
approved by that name, before 17:00Z; (5) `nfl_inplay_rows_read`: Kalshi rows count under "other".

## OPEN FOR THE WINDOW
- NBA recorder has no installer or box task; someone has to write one before `PM_NBA_INPLAY=1` can be approved.
- `nba_t4_subband_cells.patch` (12 NOT_IMPLEMENTED cells) not applied.

## NOT VERIFIED
No live NFL or NHL payload; nothing on the box; drive term on a live yard line; true feed delay. `verify.py` not rerun after its write-path
edit. PRE-EXISTING on this Mac: test_generate_project_state (served page), test_prepush_selects_data_tests (broken data file). Two test
files skip on this Python (silent_arms_coverage, disk_rate).
