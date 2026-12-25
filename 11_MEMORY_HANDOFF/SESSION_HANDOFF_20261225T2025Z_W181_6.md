# Session Handoff — 2026-12-25T20:25Z

<!-- session-meta
task_id: W181.6
tier: STANDARD
timestamp: 2026-12-25T20:25:00Z
commit: 1805f5c
one_line_summary: W181.6: two-leg parlay price, 12 of 20 pairs beat multiplying held out, 8 refused; 3-4 legs unproven; OFF
gg_touched: GG-2188
adr_touched: none
plan_deliverable_moved: no
vision_pillar: BREADTH
gap_measure: B4
gap_delta: none in B4 (no new row logs); pairs with a held-out link in a pricer 0 -> 12 (12_EXPLORATORY/parlay_181/judge.json)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0 (one new switch, PM_POG_PAIR_PRICE, default OFF)
-->

## RESULT
- 12 of the 20 most bought pairs accepted, 8 refused. Held-out two-leg log loss, ours minus product: -0.00090 [-0.00095, -0.00084], 5,049 games (`judge.json`).
- 3 legs -0.00003, 4 legs +0.00003, intervals span 0: returned `unproven`.
- Refused includes the most bought pair, touchdown x touchdown across teams.
- Same-game coverage: 123 of 1,606 priced, 34 unproven.
- Buyers paid +1.36c [1.16, 1.57] over the product plus 0.97c fee; on the 108 we price, -0.14c against ours before fee (`overpay.json`).
- 0 of 11 unbuilt parlay cells ready.

All in `12_EXPLORATORY/parlay_181/RESULT_W181_6.md`.

## METHODS
M6: tetrachoric link per pair with each leg's realised frequency, shrunk within family. M1: leave one season out, log loss, 90% by game. M7: the pairs are the ones bought. Checked: wrong single legs hiding in the link; correction judged on its fit season (2025 shown apart). Sandwich error used where the SPEC said game bootstrap.
LIBRARY: M6 - check simulated pair links against history pair by pair; one shared team factor can create links that are not there.

## TO RUN
None now. The runner is paused and needs a draws store before `PM_POG_PAIR_PRICE=on` writes anything.

## OPEN FOR THE WINDOW
- GG-2188: `w166_2_nfl_a` puts teammate receivers +6.1c over multiplying; history -0.5c. No pricer reads it.
- 181.5 owns the row fields: the price sits inside `rule.pair_price`.

`RUNNING_INVENTORY.json` is not regenerated (shared generated file): run `scripts/running_inventory.py --write` at wave close to list PM_POG_PAIR_PRICE.

## NOT VERIFIED
Runner never run live or on the box. PROT prices approximate and unreachable in the runner. Leg prices are mids, not fillable asks. Draws are on a proxy board. The accepted-pairs pooled figure is optimistic (selected on it). `test_project_served_with_back_link_and_cached` also fails on origin/main (10 s web timeout, loaded machine). Prepush's time limits were raised (load above 50); checks unchanged.
