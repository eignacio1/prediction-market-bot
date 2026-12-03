# SESSION HANDOFF — W137.6 (prize per arm x sport from real demo fills, net of fees)

**Written:** 2026-12-03. **Merged:** #659 (capacity_read fills section), #663 (PRIZE parser fix), plus the earlier ceiling and distance_to_optimum PRs.

vision_pillar: EXECUTION E2 (by arm x sport), PROOF P1
gap_measure: PRIZE row in `scripts/distance_to_optimum.py`
gap_delta: 11-20 table (~$1,300/day at $10k, crossing estimate, fill rate 1) -> **$163/day [-$213, +$539] at $10k, spans 0**; cells judged **0 / 54** with fills.
surface_delta: a read-only box output grew (capacity_read `fills`, 52.7 KB under the 60 KB cap); no new live component.

## PRIZE row
`PRIZE $163/day [-213, 539] (spans 0) at $10,000 (scenario knobs: 1% stake, $25 event cap) · cells judged 0/54 with fills · 41 cells priced, 13 without a net · ceiling, not a sizing rule; Kelly 0`
Source `04_EXECUTION/BOX_TASKS/results/20261203T012825Z_capacity_read.md` (box run 2026-12-03T01:45Z); the 011530Z run gives the same number. Kelly stays 0.

## Top 5 by capacity (contracts/day at $10k)
1. NBA spread T3 FADE 1,130 · 2. NBA spread T2 MOMENTUM 580 · 3. NBA team-total T3 MOMENTUM 221 (no cell fills; borrows the arm x sport net) · 4. NBA spread T2 FADE 187 · 5. NBA game-total T2 MOMENTUM 179. None judged, all span 0.
Full tables, the 11-20 comparison and the reason it moved: `12_EXPLORATORY/capacity/RESULT_FILLS_W137.md`.

## What changed in code
- `capacity_read.py` now runs `fill_join.run` itself (no records cache exists; the fill join prints only the top 10 of 51 books) and adds `fills`: net per filled contract after fee, contract-weighted, game-clustered 90% interval, n fills, n games, judged n from PREREG.
- `capacity_ceiling.py`: ceiling = opportunities/day x measured fill rate x contracts x filled net. Falls back to the 11-20 method only when `fills` is absent.
- `distance_to_optimum.py`: PRIZE row; fixed-fixture test that the other rows are unchanged. The first real box file did not parse (blank line before the closing fence); fixed in #663.

## What I did NOT verify
- The `fill_join_read` box request (filed, one per push) had not returned when this was written. The per-book E1/E2 cross-check against #608 (258/3,715 filled) is therefore NOT done. Read `results/*_fill_join_read.md` before citing book-level fills.
- Net is pooled per arm x sport, not per cell. NHL and NFL rows rest on 2-13 fills / 2-4 games and mean nothing yet.
- The 54-cell count and per-cell judged n come from PREREG `looks[0]`; I did not re-derive them.
- Dashboards: I did not refresh `capacity_table.json` / `ceiling.json` in `12_EXPLORATORY/capacity/`, so any dashboard that reads them still shows the 11-20 numbers.
- Depth ticks 1/2/3 are still not measured (no NBA/NHL ladder capture).

## Notes for others
- W137.5 could make `fill_join_read` write a records cache; `capacity_read` would then stop re-running the join.
- `tests/test_w130_2_props_arm_orders.py::test_join_fill_partial_and_void_known_answer` was clock-dependent and failed on main until GG-2028 (#661).
