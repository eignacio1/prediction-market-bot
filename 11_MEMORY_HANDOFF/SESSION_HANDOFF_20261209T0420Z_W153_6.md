<!-- session-meta
task_id: W153.6
tier: MICRO
timestamp: 2026-12-09T05:10:00Z
commit: 63f811d
one_line_summary: W153.6: Muse shot-zone split on 294 held-out spread/total games made -2.5c [-3.8,-1.2]; does not hold across markets (parked).
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: P2
gap_delta: P2 +1 verdict (H-DEPTH-ARCH-2 closed on this look; RESULT_W153_6.md @ 63f811d)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

# SESSION HANDOFF W153.6 (2026-12-09) PROOF: Muse shot-zone split re-scored on held-out spreads and totals

**One sentence:** the split, unchanged, made -2.5c per contract [-3.8, -1.2] on 294 held-out 2025-26 spread and total games, detectable >= 1.7c, so it does not hold across markets (H-DEPTH-ARCH-2 closed on this look, parked for R&D).

| scope | games | ride | routed | gain | detectable |
|---|---|---|---|---|---|
| moneyline (same games as W151.4) | 196 | +1.6c | +3.9c [-0.4, +8.1] | +2.3c [-0.6, +5.5] | 5.6c |
| spread | 294 | -4.8c | -3.9c [-5.7, -2.0] | +0.9c [-0.2, +1.9] | 2.3c |
| total | 294 | -2.8c | -1.2c [-2.9, +0.6] | +1.6c [+0.7, +2.5] | 2.3c |
| spread + total | 294 | -3.8c | -2.5c [-3.8, -1.2] | +1.25c [+0.5, +2.0] | 1.7c |

**Routing in words:** spreads and totals: no bet in every leaf (ride loses in all three, complement fade flat). Moneyline unchanged and unresolved. The gain is loss avoided in the neutral leaf, not profit. B-198: no forward-test proposal (it was conditional on holding); the moneyline-only sample-size number is in RESULT_W153_6.md.

- Files: `12_EXPLORATORY/archive_nba_split/` SPEC_W153_6.md (committed before any price), RESULT_W153_6.md, RESULT_TABLE_W153_6.md, result_w153_6.json, w153_6_{fetch,profile,score}.py; `tests/test_w153_6_split_rescore.py`; HYPOTHESIS_DOCTRINE row H-DEPTH-ARCH-2 updated.
- vision_pillar: PROOF (P2: one verdict issued). gap_measure: none. gap_delta: 0. surface_delta: 0 (no box, cron, switch; fetch is local, public, $0). pattern_sweep: no defect fixed.
- Deviations to know: FADE on spreads/totals is "complement of ride", not W151.4's tree FADE (no model probability exists); rows limited to mid 0.25-0.75 (declared before data); moneyline excludes the 3 games on 03-17; game start times copied from W152.2's H-EDGE-5 milestone cache (gitignored, not re-fetched).
- TO RUN: none.
- Not verified: the split's directional hit rate (this look scores arms after costs only); CI on main at time of writing; the 3 moneyline games with p_t3 on 03-17 were excluded, so moneyline is 196 not 199.

**Strategic decisions this session:** one result row in DECISION_LOG: H-DEPTH-ARCH-2 closed on this look, parked for R&D.
**One thing pending:** merge PR #768 after CI; Earl's call only if he wants a moneyline-only forward test (~360 games at the point estimate).
**Resume:** `gh pr checks 768` from the W153.6 worktree.
