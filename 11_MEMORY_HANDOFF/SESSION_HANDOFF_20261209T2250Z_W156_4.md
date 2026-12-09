# Session handoff — W156.4 (pot of gold: NFL / NHL multigame combos), 2026-12-09

**State:** NFL multigame shadow writer built and tested, flag OFF, registry entry paused (not installed). Pooled PREREG is a DRAFT for Earl, not frozen. NHL not built. Nothing switched on. PR #786.
<!-- session-meta
task_id: W156.4
tier: STANDARD
timestamp: 2026-12-09T22:50:00Z
commit: c351b14
one_line_summary: W156.4: NFL multigame combo shadow built OFF, pooled PREREG drafted (not frozen), NHL not built (GG-2078); PR 786 unmerged, CI red from main
gg_touched: GG-2078
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B4
gap_delta: B4 NFL multigame writer built, 0 rows logging (count_20261209.json); none measured as logging
pattern_sweep: n/a (no defect fixed); CI fixes were to my own new files
surface_delta: +1 paused registry entry (not installed), 0 live
-->


**State:** NFL multigame shadow writer built and tested, flag OFF, registry entry paused (not installed). Pooled PREREG is a DRAFT for Earl, not frozen. NHL not built. Nothing switched on. PR #786 (UNMERGED: its CI `test` job fails only on `scripts/wave_preflight_check.py::main::read_text`, from main's commit f8727b9, not this PR; common rule 11 forbids merging red). Window: fix or baseline that read, re-run CI, merge #786.
vision_pillar: BREADTH (B4) · gap_measure: B4 parlay families with a logging writer (NFL multigame: built, 0 rows) · gap_delta: +1 writer built (0 logging), GG-2078 opened · surface_delta: +1 paused registry entry, 0 installed, 0 live

## Counts (Kalshi public API, 2026-12-09 22:23Z; floor: 400-page cap, 100,000 combos seen)
| | NFL-only multigame | NHL-only multigame |
|---|---|---|
| open combos | 4,397 (same-game: 3,966) | 3,950 (same-game: 687) |
| first-game date | 12-10: 2,760 · 12-13: 1,606 · rest 31 | 12-09: 3,885 · 12-10: 64 · 12-12: 1 |
| games / legs (median) | 2-28 games; 9 legs | 2-22 games; 6 legs |
| showing ask / bid | 10 / 1 | 37 / 38 |
| priced by the engine | all-game-market legs 15.4% of combos; with player layer 47.4%; 65.1% of legs | no pricer; team-level legs <= 32% of legs; combos with every leg team-level: unmeasured |
Source: `12_EXPLORATORY/pot_of_gold/multigame_nfl_nhl/count_20261209.json`.

## PREREG draft (`12_EXPLORATORY/pot_of_gold/PREREG_DRAFT_MULTIGAME_POOLED.md`)
Pooled, unit = slate-day per sport, e-process (e >= 20), looks the first Tuesday 10:00Z on/after 20 / 40 / 60 / 80 scored slate-days. Slate-day sd **unmeasured**; committed per-contract sds 0.26 (measured) and 0.40 (derived).
Power at 80%: n=20: 14.5c-22.4c; n=80: 7.3c-11.2c (sd 0.26-0.40). Decision date 2027-04-13; NFL coverage read 2027-02-16. Modal outcome coverage only (P ~0.85); the 0.2% NFL quote share is the limit, not the price model.
Pools NBA + NFL (same rule: product over games, independence declared, T3 earliest game); NHL a declared inactive stratum. Replaces EXP-NBAMULTI-001's leaf-level judged n for scoring only once approved by name; that file is not edited.

## Memory (fixture, production caps)
200,000 streamed combos, 21,910 in window: Python peak 75.5 MB, RSS 238 MB (numpy/pandas, no schedule/player layer). Expect the same-game writer's ~363 MB with them: **above the box's 252 MB low, so it stays off** until a green evening.

## For the window
- Approve the PREREG draft by name (or not). Then install `deploy/cron.nfl_multigame_combo_shadow` (no install task exists: file one) in the switch-on order, one readback, and record T0 in DECISION_LOG.
- `PM_MULTIGAME_COMBO` (NBA) stays OFF until the same approval; its leaf-level judged n is superseded for scoring by this draft.
- Judgment call to check: I cut NHL on build size (no leg parser or draws exposed; 68% of legs are player props), not on rule 4 (NFL's draws ARE exposed). GG-2078.
- Rule-4 conflict I resolved: the block said "frozen in words"; common rule 4 and the follow-up said DRAFT. I followed the draft rule.

pattern_sweep: swept `src/ scripts/ tests/ deploy/` for another multigame writer or `mve_selected_legs` pager: `nba_combo_shadow.py` (read-only, not mine) and `nfl_combo_shadow.py` (reused, not edited); no defect found there.
TO RUN: (1) after install, `nfl_multigame_combo_shadow` run line readback (kept, priced, capped, truncated, rss_peak_mb) - why: the only real-slate memory and rows-per-run number. (2) a fresh count with an NHL all-team-legs share (public API, local, ~8 min) - why: GG-2078 sizing.

## Not verified
- A run against the box's real schedule / player cache (fixtures only); the cron's kickoff-slot timing (00Z/17Z/20Z) against the real NFL schedule; the slate-day sd (unmeasured); whether `-1MISS-R` combos should pool; the e-process's required-n factor over the 2.5 x sd / sqrt(n) floor; the counts are floors (list longer than 100,000); NFL slate-day totals (~23) are derived, not computed from the schedule.
