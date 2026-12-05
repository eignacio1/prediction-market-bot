<!-- session-meta
task_id: W144.4
tier: STANDARD
timestamp: 2026-12-04T23:59:00Z
commit: TBD
one_line_summary: W144.4: NBA-only multi-game combos pre-registered (EXP-NBAMULTI-001) and logged to their own ledger / MODEL_ID behind PM_MULTIGAME_COMBO (OFF); multigame_combo T3 NOT flipped because no row exists yet
gg_touched: GG-2036, GG-2049
adr_touched: none
plan_deliverable_moved: yes
vision_pillar: BREADTH
gap_measure: B1 / B4 (pot-of-gold parlay family)
gap_delta: B1 0 now (+1 the turn the first row lands and the cell flips); SHADOW pin unchanged at merge
pattern_sweep: same_game() would IndexError on a KXNBA event ticker without '-'; the new multigame_games() is guarded, same_game left untouched (same-game rows byte-identical). No other writer pages combos.
surface_delta: 0 (the :41 cron is live; no install, no new cron; the new job side is behind a switch that is OFF)
-->

# Handoff W144.4 - NBA-only multi-game combos (pot of gold)

## Strategic decisions
None from the operator. Logged in DECISION_LOG.

## Combos seen (Kalshi public API, 2026-12-04 ~23:4xZ)
>= **29,414** open NBA-only combos on 2+ games in **100,000** combos seen (my fetch hit its 400-page cap, so a floor): `KXMVECROSSCATEGORY-R` 29,310, `-1MISS-R` 104. **None** under the registry's
`KXMVESPORTSMULTIGAMEEXTENDED`. Same-game (the existing ledger): 15,602. Shape and row size in `12_EXPLORATORY/pot_of_gold/MULTIGAME_PREREG.md`: 93% two games, median ~10 legs, 6.3% show an ask, 0 two-sided.

## Rows, MB / day
**Rows written: 0.** The switch is OFF at merge and the NBA box/tips store the draws need lives on the box. Row size measured on 300 real combos: mean 1,693 B, so the **cap of 1,000,000 B/day (250,000 B/run) holds ~590 rows**;
uncapped estimate ~5.4 MB/day, so the cap will bind (quoted first, then hash order; drops are counted as `capped`). MB/day on a real slate: **not measured** (needs the first box run).

## Changed
- `scripts/nba_combo_shadow.py`: `multigame_games` (guarded grammar), `multigame_project` (compact copy while paging), `price_multigame` (product of per-game joints, independence declared), `build_multigame_rows`
  (T3 on the EARLIEST leg, cached draws only, quoted first, byte cap), `day_budget`, `_run_multigame`. `fetch_open_combos` gets a `project=` hook (default None = old behaviour). OFF path calls `fetch_open_combos(keep=same_game)` exactly as before.
  Own ledger `exp_output/COMBO_SHADOW/NBA_MULTIGAME_COMBO.jsonl`, `model_id nba_multigame_combo_w144_4`, state file for the day cap. Reads **only** `PM_MULTIGAME_COMBO` from `deploy/demo_fill.env`
  (loading the whole logging set would have moved the same-game path onto `PM_NBA_BOX_SOURCE`).
- `MULTIGAME_PREREG.md`, a HYPOTHESIS_DOCTRINE row, a DECISION_LOG row, `tests/test_w144_4_multigame_combo.py` (20 tests incl. a golden of the same-game rows captured from the pre-change writer).

## Registry: NOT flipped (deviation from the block, on purpose)
The block says flip `multigame_combo` T3 to SHADOW "when rows exist". None exist, so a SHADOW cell would claim logging that is not happening. A test pins the three cells NOT_IMPLEMENTED until then.
**The flip, for the turn the first row lands** (after `PM_MULTIGAME_COMBO=on` in `deploy/demo_fill.env` and a :41 run): in `market_type_registry.py` add
`promote_cell_status(MarketType.MULTIGAME_COMBO, ExecutionBand.T3_PRE_TIP, CellStatus.SHADOW, superseding_reference="EXP-NBAMULTI-001")`, bump the SHADOW pin in `tests/test_pregame_shadow_framework.py` by +1 (shared; rebase and sum),
and flip `test_registry_multigame_cells_stay_not_implemented_until_a_row_exists` for T3. No seat file exists for sport "multi".

## Switch request (the window's, not the operator's)
Uncomment `PM_MULTIGAME_COMBO=on` in `deploy/demo_fill.env` after the box has this commit. Off = comment it.

## Not verified
- The writer has not run on the box or on a real slate: `engine_p` share, `undrawn` share (games not drawn in this run's same-game pass are skipped, so late-tipping second games drop out), rows/run and MB/day are unmeasured.
- The box has not pulled this commit; `deploy_truth_read` not run (see PR).
- The existing writer pages at most 320 pages (80,000 combos) and the open list is > 100,000, so same-game coverage is itself partial. Not fixed (out of scope, one deliverable); the multi side shares the cap. Worth a GG.
- The registry's `KXMVESPORTSMULTIGAMEEXTENDED` string matches no open combo seen; left unedited.
- Cross-game independence is an assumption, not a measurement.
- Local Python 3.9; full suite result is in the PR.
