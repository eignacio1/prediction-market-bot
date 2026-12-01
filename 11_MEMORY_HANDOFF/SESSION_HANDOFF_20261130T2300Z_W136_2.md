<!-- session-meta
task_id: W136.2
tier: STANDARD
timestamp: 2026-11-30T23:00:00Z
commit: ed938be
one_line_summary: W136.2: point-in-time NHL skater and goalie archetypes (853 players, 1,814 records), H-DEPTH-PAM-8 pre-registered (1,073 games per leaf at 3c), router not wired
gg_touched: GG-2026 (new, OPEN LOW)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH D5(b) NHL, D3 (+1 pre-registered challenger); neither is applied until judged
gap_measure: D5(b), D3
gap_delta: none measured (distance_to_optimum.py not run)
pattern_sweep: *.jsonl gitignore vs shipped PAM records (exception added for nhl, as for nba and nfl); GG id check clean
surface_delta: 0
-->
# Handoff W136.2 — NHL PIT PAM archetypes + one pre-registered split (2026-11-30)

**Merged:** PR #655 squash `ed938be`; CI test 8m54s green after one fence fix (`danger_cuts.py` -> `safe_out`) and one gap-index regen. No SESSION_CLAIMS row was found for this session at close (claim not run in the pre-compaction part).
**Strategic decisions:** pre-registered H-DEPTH-PAM-8 (DECISION_LOG row 2026-11-30). **surface_delta:** 0.

## Classified
853 players (511 F, 270 D, 72 G); top archetype counts in `fit_params.json`-era records; BAL never top.

## Features and records
Signed fixed features (skater shot volume / danger / perimeter / PP-share proxy / physical; goalie save % by danger, rebound control, workload); fit 2025-26 only, guard 2026-06-30 test-enforced. 1,814 change-only records, 1.96 MB, `qualitative_data/pam_pit/nhl/`; loads via `load_pit('nhl')`.

## PREREG
`12_EXPLORATORY/pam_nhl/PREREG.md` H-DEPTH-PAM-8: goalie-pair class x game shot-danger tercile, 9 leaves, KXNHLTOTAL, arms RIDE / FADE / NO BET,
forward 2026-27 rows only, BH q 0.10 over 18 tests. Judged n 1,073 games per leaf at 3c (9,660 games, ~7.4 seasons); no first look in 2026-27.
HYPOTHESIS_DOCTRINE row added. Modal outcome: not yet judged.

## D5(b) NHL
Before: no NHL PAM or archetypes. After: archetypes built and logged, one split pre-registered, none applied. Asset entry: GRANULARITY_INDEX
"NHL PAM point-in-time archetypes". Gaps: GG-2026.

## Not verified
Archetype quality vs outcomes (none read, by design); goalie name -> NHL id match at scale; that the box ships `records.jsonl`; rush / cycle,
zone starts, PP / PK time and xG (not in the store); `distance_to_optimum.py` not run; router and adapter have no NHL family map yet.
Not a money claim, not "PAM built".

## Pending / resume
One thing pending: wire NHL family map in the W135.2 adapter (`PAM_CELLS` / `FAMILIES_BY_SPORT` are NBA-only) before any router use; first judged look not before the 2027-28 season at 3c. Resume: read this file, then `12_EXPLORATORY/pam_nhl/PREREG.md`. Paper bet count vs G6: not re-checked this close-out (see live governance scan).
