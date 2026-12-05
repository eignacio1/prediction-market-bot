# Session Handoff — 2026-12-05 (W145.1)

<!-- session-meta
task_id: W145.1
tier: STANDARD
timestamp: 2026-12-05T09:25:00Z
commit: 138ab0c
one_line_summary: W145.1: profit is a banded, regression-backed claim (loose / middle / strict); D6 reports a range; PR #717 built and tested, not merged (GG-2055 CI gate), box read pending.
gg_touched: GG-2055 opened
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF
gap_measure: D6 layer 5 (honest profit): a range, not one count
gap_delta: none yet (Mac evidence copy 0 / 0 / 0; box read pending)
pattern_sweep: d6_layers / d6_summary / layer5_net consumers grepped; additive kwarg, output pinned identical without a doc
surface_delta: 0 (one read-only allowlisted box task; no cron, service or switch)
-->

# Session Handoff — 2026-12-05 (W145.1)

**PR #717 (NOT merged).** PREREG `12_EXPLORATORY/profit_bands/PREREG.md`; `evidence/profit_bands.py`, `scripts/profit_bands_read.py`, D6 hook in `coverage.py`; 17 tests.

**Bands:** loose / middle / strict on constants already registered; arm chosen on the fit window only; the mechanics regression moves no band.

**Mac evidence copy (ends 11-19): 0 / 0 / 0 cells.** 81 of 82 armed leaves are MLB with no held-out game (no power yet). The raw-fit rule predicted +0.019, the held-out window paid -0.013: the interim 14 was winner's curse. PREREG's loose 12-16 expectation was wrong; reported.

## Strategic decisions
| Decision | Where |
|---|---|
| Profit acceptance = three bands; regression informs, never gates; D6 = range, old count beside it | DECISION_LOG W145.1 |

## One thing pending
Box range NOT read. CI: every test passed; only the skip-ceiling step failed (GG-2055, time-of-day skip 09-15Z). After 15:00Z re-run #717, merge, `deploy_truth_read`, push a `profit_bands_read` request, write the range here. Worktree `PM-worktrees/20261205T081049Z-w145-1-profit-bands`.

## Not verified
Fill-mechanics fit (box only; synthetic tests); box memory with the fills pull (Mac shadow part 179 MB, bar 200); corpus has ~11 more late-settling games than the frozen map.
