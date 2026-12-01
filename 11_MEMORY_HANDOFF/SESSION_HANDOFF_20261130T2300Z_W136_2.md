<!-- session-meta
task_id: W136.2
tier: STANDARD
timestamp: 2026-11-30T23:00:00Z
commit: pending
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

**Strategic decisions:** pre-registered H-DEPTH-PAM-8 (DECISION_LOG row 2026-11-30). **surface_delta:** 0.

## Classified (latest record per player)
853 players: 511 F, 270 D, 72 G. Top archetype: F SLOT 93 / VOL 123 / PP 102 / PHYS 101 / DEF 92 (BAL 0); D OFF 79 / SHUT 123 / MIN 68 (BAL 0);
G HD 11 / LOW 12 / CTRL 17 / LEAK 14 / WORK 18 (BAL 0).

## Features (signed, fixed, z-scored on training mu / sd)
Skaters: attempt rate, danger and perimeter share, PP attempt share (proxy), hits, blocks, give / take, PIM, TOI. Goalies: save % by shot danger,
rebound control (same-team shot within 3 s, no stoppage), workload. Fit on 2025-26 snapshots as of each game date; `fit` raises and a test fails
on any date after 2026-06-30.

## Records
`qualitative_data/pam_pit/nhl/records.jsonl`: 1,814 records, 1.96 MB, change-only (per-game emission was 41,088 records / 56 MB). Plus
`fit_params.json`, `name_map.json`. Loads through the W135.2 adapter with no new code (test proves it).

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
