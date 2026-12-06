# Handoff — W149.5 (gap burn)

<!-- session-meta
task_id: W149.5
tier: STANDARD
commit: 6f48e90
timestamp: 2026-12-06T22:00:00Z
one_line_summary: W149.5: OPEN gaps 182 -> 173 (live grep). #737 batch 1 landed (7), GG-256 and GG-2055 closed with evidence; #737 batch 2 (79 gaps archived unfixed) held for Earl.
gg_touched: GG-347, GG-2006, GG-2012, GG-1690, GG-1600, GG-1520, GG-2050, GG-256, GG-2055
adr_touched: none
vision_pillar: PLUMBING
gap_measure: OPEN gaps
gap_delta: 182 -> 173 (grep -cE "^\*\*Status:\*\* OPEN\b" GOVERNANCE_GAP_LOG.md, 2026-12-06)
pattern_sweep: none needed (no code defect fixed this session beyond #737's GG-2050 pattern sweep, already in its handoff)
surface_delta: 0
-->

## Closures by bucket
Bucket 1 (A): GG-256 (claim_session.sh re-check, T-595/GG-322, 3 tests pass), GG-2055 (6c4d3d2, 0 skips). From #737 batch 1: GG-347, 2006, 2012, 1690, 1600, 1520 (A), GG-2050 (C, test). Buckets 2-6: none this session.

## Not landed: #737 batch 2
It moved 79 OPEN gaps to the archive as "grouped, not fixed" (its own handoff). The W149.5 brief needs per-gap evidence and bars closing by rewording, so I cherry-picked batch 1 only. **Earl decides** whether to land the grouping: it would take OPEN to about 94 but fixes nothing. #737 is still an open draft; this PR supersedes its batch 1.

## Re-read at HEAD, still true (stay OPEN)
GG-275, 177, 257, 279, 2008, 2045, 1291, 133, 971, 1231, 885, 299, 529. Class W/O/L per the ledger. GG-2053 needs a workflow change (PR, not a burner fix).

## Not verified
No box reads (GG-2014/2049/670 not checked). Buckets 2-6 were not walked gap by gap; I read titles and about 20 bodies. Wave-149-owned gaps untouched.
