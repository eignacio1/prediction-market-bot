# Session Handoff — 2026-12-05T17:40Z (W146.1)

<!-- session-meta
task_id: W146.1
tier: STANDARD
timestamp: 2026-12-05T17:40:00Z
commit: 6d74d8d
one_line_summary: W146.1: first earned leaf gets a decay watch, capacity band, strict-band fix and a qualification DRAFT; first box read ran (0 post-look games yet).
gg_touched: GG-2058 (opened)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: PROOF / EXECUTION
gap_measure: P1/P3, D6 strict range, E capacity
gap_delta: D6 strict end now counts the earned leaf once profit_bands_read runs again (not yet run); P3 next look = first post-look NFL slate 12-10
pattern_sweep: stale "65-80c" label swept (HYPOTHESIS_DOCTRINE fixed; decision log and old handoff are records, left)
surface_delta: +1 read-only box task (earned_leaf_read), no cron or service
-->

## Status
Merged (#722, 6d74d8d), on the box (86d1dc0b), first read run. Files: `quant/earned_leaf.py`, `scripts/earned_leaf_read.py`, `12_EXPLORATORY/earned_leaf/` (decay-watch PREREG, qualification DRAFT, FIRST_READ_2026-12-05.md), profit_bands fix.

## Watch state
Baseline reconciles exactly (39 games, 116 rows, +0.0750). 0 post-look games: both watches E = 1.0, no alarm, no evidence. First data after the Thu 12-10 slate. Power (pre-registered): ZERO sees only a full reversal; LOWER_BOUND sees a fall to 0 in about 5 weeks.

## CLV, capacity
CLV: not measurable, all 116 leaf rows are their ticker's last row (GG-2058). Capacity at the far touch: median size $22.2k-$37.2k a week, careful (p25) $4.0k-$6.8k; market ceiling only (risk.py caps an event at $500, demo stake is flat).

## Needs Earl
Queue line "DRAFT 12-05 (W146.1)": taker variant for this leaf (recommended) or rest; lift NFL withholding for this leaf only (recommended) or all NFL per-leaf leaves (D3 as written). Draft: `12_EXPLORATORY/earned_leaf/PREREG_QUALIFICATION_DRAFT_W146_1.md`.

## Not verified
Unit of `book_yes_*_size` (contracts vs dollars); real fill behaviour (no NFL leaf order ever placed); the router's live path for this leaf; same-game correlation; that `profit_bands_read` now prints a strict cell on the box (tested on synthetic data only, not re-run); 2 of 116 rows are YES-favoured (different fill path).

## Resume
Next: after 12-10 slate rerun `earned_leaf_read`; rerun `profit_bands_read` to confirm D6 strict; build only if Earl accepts the draft.
