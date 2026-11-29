<!-- session-meta
task_id: W133.3
tier: STANDARD
timestamp: 2026-11-29T02:07:00Z
commit: bec98db
one_line_summary: W133.3: point-in-time NFL QB/RB/WR/TE archetypes (3,058 records), H-DEPTH-PAM-6 pre-registered (219 QB-games per leaf, first look end of 2027 season), pam_nfl logged field behind PM_PAM_NFL_LOG default OFF; PR #622 merged
gg_touched: GG-2019 (new, OPEN LOW)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH D5(b) NFL, D3 (+1 pre-registered challenger); neither is applied until judged
gap_measure: D5(b), D3
gap_delta: none measured (distance_to_optimum.py not run)
pattern_sweep: GG id collisions (two sessions took GG-2017, then GG-2018, on main while PR open); renumbered mine to GG-2019, uniqueness check clean; also *.jsonl gitignore vs shipped PAM records (NBA had exception, NFL now too)
surface_delta: 0
-->
# Handoff W133.3 — NFL PIT PAM archetypes + one pre-registered split (2026-11-29)

**Strategic decisions:** pre-registered H-DEPTH-PAM-6 (DECISION_LOG row 2026-11-29). **surface_delta:** 0.

## What shipped (PR #622 merged, CI green)
- PIT archetypes QB 5 / RB 4 / WR 4 / TE 4, fit 2020-2025, guard + test on cutoff 2026-06-30; 3,058 records in `qualitative_data/pam_pit/nfl/` (gitignore exception added). Balanced QB class is dead (never top weight).
- `12_EXPLORATORY/pam_nfl/PREREG.md`: QB archetype x opp pass-defense tercile, 12 leaves. Judged n 219 QB-games per leaf at 3c (2,626 total): not reachable in 2026; first look end of 2027 regular season. n not shrunk.
- `pam_nfl` logged field behind `PM_PAM_NFL_LOG` (default OFF, no probability change). GG-2019 opened (pressure proxy is hit-or-sack).

## Not verified
Archetype quality vs outcomes (none read, by design); gsis-id match for every forward QB; roster-position leakage; that the box ships `records.jsonl`; `distance_to_optimum.py` not run. Not a money claim, not "PAM built".

## Next / resume
Turn the flag on after the next box deploy; check classified vs unclassified QB counts. Stray-branch sweep: `scripts/sweep_stray_branches.sh 14`.
