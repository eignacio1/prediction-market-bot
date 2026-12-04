# Session Handoff — 2026-12-04T07:30Z

<!-- session-meta
task_id: W141.3
tier: STANDARD
timestamp: 2026-12-04T07:30:00Z
commit: 1719c5c
one_line_summary: W141.3: NBA rest / 3-in-4 density pre-registered as logged split S6 (EXP-NBADEPTH-002); orders unchanged; D5(b) seat count unchanged.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b) NBA
gap_delta: none — D5b NBA 2 aggregated/3 interpreted/11 applied of 17 before and after (scripts/distance_to_optimum.py d5, SEATS/nba.toml)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

**Trigger:** block W141.3 complete. **PR:** #682 (guard pass; test pending at write time).

## Strategic Decisions This Session
| Decision | Why |
|---|---|
| Did not downgrade seat B2 / B12 "applied" | Headline-measure change; operator's call. Seat "applied" = engine feature, DOCTRINE "applied" = tested split. |
| S6 forward-only, no 2025-26 look-back | Vendored schedule is 2026-27 only; avoids a second source. |

## What changed
- `nba_depth.py` S6: `rest@side`, `density@total`; logged in `depth_leaves`, in no v2 entry, cannot move an arm (tested).
- PREREG, leaf shares, calendar, registry row in `12_EXPLORATORY/nba_rest_density/`. Before/after table and not-verified list: `D5B_TABLE.md` there.
- Tests: 757 passed, 1 pre-existing tomllib collection error (python 3.9).

## One thing pending
After merge, confirm live NBA rows carry the S6 leaves in `depth_leaves` on the box. Operator: decide whether B2/B12/B13 drop to "interpreted".

## Resume
`gh pr checks 682`; then `scripts/close_session_claim.sh W141.3 "<summary>"`.
