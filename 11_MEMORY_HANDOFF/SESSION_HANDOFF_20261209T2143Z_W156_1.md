<!-- session-meta
task_id: W156.1
tier: STANDARD
timestamp: 2026-12-09T21:43:00Z
commit: see PR
one_line_summary: W156.1: placement variants (cross / rest 20-60-300 s / 1 tick inside) on the production counterfactual read, built not run; 156.1-A answers the taker-fill mechanism from code + 154.1, withdrawal-vs-consumption left open
gg_touched: GG-2073 (pointer, stays OPEN), GG-527 (label rule)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION (counterfactual beside E1-E3; enters no E1-E3 / H-EXEC-4 number)
gap_measure: open GG count unchanged; no E1-E3 number computed
gap_delta: 0 GG opened, 0 closed
pattern_sweep: grep scripts/ src/ tests/ for the unauthenticated-_get-routes-to-production pattern was 155.1's; here: the variants path uses only ProductionPublic (public board_survey_sports_store.Client); a test pins that no URL is demo or /portfolio and the existing source-token test (no fill/settlement/outcome tokens) covers the new code, same file
surface_delta: 0 live components (two allowlisted read-only box tasks, prod_counterfactual_placement_variants and demo_liquidity_read_tape_1208; no cron, service or switch; built, not run)
-->
# Handoff W156.1 (EXECUTION), 2026-12-09

**COUNTERFACTUAL - production prints, NOT execution evidence (GG-527). In no E1-E3 row and no H-EXEC-4 row.**

## Built (fixture-tested: 31 new tests + 19 of 155.2, all green locally; no network)
- `scripts/prod_counterfactual_fill_read.py --variants`: per sampled order, five variants priced off the production touch at submit (last quoted 1-min candle ending at or before submit, <= 120 s old): **X0** cross; **R20/R60/R300** rest at the touch (fill = strictly-through prints; at-price prints beside); **I60** one tick inside (fill = at-or-through; at-price is its main number; one-tick spread = `no_room`, counted). Per family x arm x variant: n, games, fill rate, cost vs mid, markouts at +1 / +5 min from fill time (X0 from submit), `ev5` (mean mk5 per quoted order, unfilled = 0), game-clustered 95% bootstrap (fixed seed; no interval under 8 games). No quote / no candle / failed read: counted, never filled in.
- **155.2's output is byte-identical**: golden captured from `e5bc7ec` before any edit (`tests/fixtures/w156_1_w155_2_render_golden.txt`), test compares. Default `fetch_candles` and `stratified_sample` behaviour unchanged (tested); the variants path opts in to a historical-tier retry on an empty live answer and to weekly strata.
- **Sample design:** 155.2's stratified sampler, strata ISO week x family x arm, cap = the largest per-stratum k touching <= 600 tickers (~4 calls x 0.3 s ~ the 700 s budget); a wall-clock cut drops tickers in a fixed hash order, counted. The SAMPLE table prints n per family x arm (sampled, quoted, games). **Realised n is unknown until it runs.**
- `12_EXPLORATORY/placement_counterfactual/INPUTS_POST_LOOK3.md`: the table layout and what each number would tell the review; cites the 12-09 rulings; no new option set.
- **156.1-A** `12_EXPLORATORY/demo_liquidity_why/ANSWER.md`: (1) mechanism answered from code + 154.1; (2) withdrawal vs consumption NOT answered; (3) no PREREG draft (Earl's condition not established). **Worked from 154.1's `demo_fill_counterparty_read` result; `demo_liquidity_read` has no result on main.**
- Rows added: GG-2073 pointer, DECISION_LOG, H-EXEC-5 note.

## Finding for the window
The box task `demo_liquidity_read` runs TAPE only 11-25..12-02 (script default) while fills fell off 12-02..12-03. I added `demo_liquidity_read_tape_1208` (`--tape-to 2026-12-08`); file that one instead of the plain task.

## TO RUN
- `TO RUN: demo_liquidity_read_tape_1208` - CROSSING + SNAPSHOT + TAPE to 12-08: separates "venue withdrew" from "we used it up" (ANSWER.md s2 table). Outside 16Z-04Z, one job alone. Sooner than Look 3: it decides whether a demo-priced-arm PREREG draft is written.
- `TO RUN: prod_counterfactual_placement_variants` - after the 2026-12-15 Look 3 is published. ~700 s, <= 60 MB, outside 16Z-04Z. **Window to confirm the rule-3 reading** (INPUTS_POST_LOOK3.md, last bullet): order log fields only, production tape only, no demo fill / outcome, includes NBA/NHL 2026-27 arm orders.

## Not verified
- Nothing ran against Kalshi: candle shape (`yes_bid`/`yes_ask` close, dollars or cents), trades `taker_side`, the historical candle tier for older markets are taken from 155.2's fixtures.
- Whether the bootstrap fits the box budget: 300 intervals took well under the test bound locally on synthetic data; the full table on the box is untimed.
- The realised sample: cells with under 8 games print no interval; some family x arm cells may be empty.
- Tick = 1 cent; X0 size is assumed (candles carry no depth); fees are not in cost or markouts; queue position beyond "strictly through".
- The demo book at submit for any order (never logged); everything about tickers we never traded; the counterparty.
- Tests: `tomllib` is missing on the local Python 3.9, so `test_silent_arms_coverage.py` and `test_w143_5_disk_rate.py` do not collect locally (unrelated; CI is the check). Not run: the full suite.
