# Handoff — W147.5 (gap burn)

<!-- session-meta
task_id: W147.5
tier: STANDARD
timestamp: 2026-12-05T22:15:00Z
commit: c5e34ff
one_line_summary: W147.5: OPEN gaps 177 -> 91 (7 closed with evidence, 79 grouped into 3 tracked backlog groups on operator go-ahead); GG-2050 NHL in-play probe fix.
gg_touched: GG-347, GG-2006, GG-2012, GG-1690, GG-1600, GG-1520, GG-2050 resolved; 79 consolidated
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PLUMBING
gap_measure: OPEN gaps
gap_delta: 177 -> 91 (grep-exact on GOVERNANCE_GAP_LOG.md, 2026-12-05); only 7 are fixed or proven fixed, 79 are grouped, not fixed
pattern_sweep: GG-2050 pattern "idle-written pass_log satisfies a silent-arm probe": silent_arms.py checked, NFL probe already excluded it, NHL fixed, T5 probe reads *_T5 only -> 0 left
surface_delta: 0
-->

## Strategic Decisions This Session
Operator 12-05: "Proceed with executing recommendations on matters that require operator review" -> consolidate unowned gaps into groups (logged in DECISION_LOG).

## What changed
- 7 gaps closed with evidence (A: 347, 2006, 2012, 1690, 1600, 1520; C: 2050 with test).
- 79 gaps moved to G-TOOLING / G-DEPTH / G-DATA; defects unfixed; entries in the archive. Window should promote the groups to tickets (backlog not edited, window-only).
- Not moved: GG-752, 749, 764, 754, 675, 183, 187, 158, 206, 1010, 1232, pre-reg/frozen/G6 and wave-owned gaps.

## Operator lines
- Box memory is NOT green: min 102 MB at 12-05 18:23Z, 36 samples under 250 MB (GG-2014/2030 stay OPEN). GG-2013: nhl_event_store_refresh installed but registry says paused.
- check_register_parity: 6 pre-existing ADR register mismatches (ADR-0072 etc.), not touched.

## Large list / deferred
Large: GG-2014 memory, GG-2013 registry flip check, GG-1951 layer-3 credit, GG-752 deploy rollback. Deferred: ~80 entries read only partly; GG-1232 needs a box row read.

## Pending / resume
Draft PR #737 awaiting merge (not merged by this session). Resume: `git checkout session/20261205T213106Z-w1475-gap-burn`, merge #737 on green CI.
