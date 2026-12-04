# Session Handoff — 2026-12-04T17:15Z (W142.5)

<!-- session-meta
task_id: W142.5
tier: STANDARD
timestamp: 2026-12-04T17:15:00Z
commit: 7f98144
one_line_summary: W142.5: D6 layer 5 now counts held-out net per arm after costs (theoretical), never games logged; 23 -> 17 cells on frozen map.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: D6 (honest layer-5 count)
gap_delta: layer-5 cells 23 (games) -> 17 (profitable point estimate), scored 23 (coverage.d6_summary on leaf_map.json @ 7f98144); box wired count not read
pattern_sweep: grep d6_layers/d6_summary in src scripts tests -> d6_trace_read.py, web_dashboard.py consume cells unchanged (tests pass); n/a defect
surface_delta: 0
-->

**Trigger:** operator-initiated /session-end. **Last commit:** `7f98144` on `w120-2-candidate-arms` (not merged).

## Strategic Decisions This Session
| Decision | Note |
|---|---|
| Layer 5 = non-NO_BET leaf, held-out net after fees > 0 (point estimate), lower bound shown; basis THEORETICAL | per operator 12-04 08:39 PT (already in SW-10 D6); point-estimate vs lower-bound bar is OPEN |

## What changed
- `coverage.layer5_net`, `d6_layers`/`d6_summary` (l5 games/scored/profitable), `d6_read.py` output fields, distance-table D6 row, tests.
- Frozen map: games 23, scored 23, profitable 17 (NBA 5, NFL 5, NHL 7). Brief said "23 -> 0 by net"; that is the lower-bound reading.
- CLAUDE.md pillar-table note text is for the window (see commit message / D6 row wording: "layer 5 = measured held-out net, THEORETICAL until fills, games never pass, 2026-12-04").

## Not verified
Box count (`d6_read.py` on box), W140.3/W141.2 handoffs and DOCTRINE §7 line absent here, `parse_box_d6` not in repo, `test_mean` cost completeness.

**One thing pending:** operator/window: point estimate or lower bound > 0 for layer 5? Then merge `7f98144` (branch also carries W137.2/W139.2 work) and read d6 on the box.
**Resume:** `git show 7f98144 --stat && cat 11_MEMORY_HANDOFF/SESSION_HANDOFF_20261204_W142_5.md`
