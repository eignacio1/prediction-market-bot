<!-- session-meta
task_id: W155.2
tier: STANDARD
timestamp: 2026-12-09T18:00:00Z
commit: see PR
one_line_summary: W155.2: built the labelled production counterfactual fill read (would production prints at or through our limit have filled the demo arm orders during their rest); built, NOT run
gg_touched: GG-2073 (pointer added; stays OPEN), GG-527 (label rule)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION (counterfactual beside E1; enters no E1-E3 / H-EXEC-4 number)
gap_measure: open GG count unchanged; no E1-E3 number computed
gap_delta: 0 GG opened, 0 closed
pattern_sweep: grep scripts/ src/ for /markets/trades: this reader uses only board_survey_sports_store.Client (public production API). fill_cause.py is NOT edited (155.1 owns it).
surface_delta: 0 live components (one allowlisted read-only box task, prod_counterfactual_fill_read; no cron, service or switch; built, not run)
-->
# Handoff W155.2 (EXECUTION), 2026-12-09

**COUNTERFACTUAL - production prints, NOT execution evidence (GG-527). In no E1-E3 row and no H-EXEC-4 row.**

## Built (fixture-tested, 19 tests, no network)
- `scripts/prod_counterfactual_fill_read.py`: first line and last line of every output are the label. Stratified sample (day x family x arm, <= 6 each, deterministic). Per order, over its logged rest (submit -> cancel_ok; no cancel logged = its own lifetime, 60 s, counted as `nominal`):
  - **MATCH** per family: ticker on production AND book evidence (a recorded thin-capture book within +-30 min, or a quoted 1-min candle in the rest). Under 50% the family reads "no counterfactual" and gets no fill or markout row.
  - **FILL** per family x arm and per day, n and Wilson 95%: `a_thr` strictly through; `a` at or through on the hitting side (rule a); `b` one print at or through with size >= our contracts (rule b); `a_any` ignoring taker side (fill_cause's convention, comparison only).
  - **TOUCH** production own-side touch vs our limit at the last quoted candle of the rest: behind / at / inside / crosses.
  - **MARKOUT** own-side mid of the production 1-min candle at +60 s (first candle ending >= +60 s and within 180 s) minus our limit; none = counted, not filled in; split by the rule-(a) flag.
- The ONE production getter is `ProductionPublic` (public `board_survey_sports_store.Client`, no key, no demo path). A test pins that no URL it calls is demo or `/portfolio`, and that the source holds no fill / settlement / outcome token.
- `distance_to_optimum.py`: new measure `CF` (`counterfactual()`), outside E1-E3, label printed first (also when no result exists); `render` prints a measure's `label` before its value. Test in the existing "other rows unchanged" list.
- Box task `prod_counterfactual_fill_read` (allowlisted, read-only, no arguments). `thin_market_depth_capture` books are reused where they cover a ticker; no second capture.

## TO RUN
- `TO RUN: prod_counterfactual_fill_read` - match rate per family, the counterfactual fill rate under both rules, touch, markout. About 1 market + 1-4 trades + 1 candle call per sampled ticker, budget 780 s; outside 16Z-04Z. **Window decision before running:** COMMON_RULES rule 3 bars "a mean, CI ... from forward rows of H-EXEC-4" and any NBA/NHL 2026-27 row "in any score". This read computes production-print rates and cent markouts on the arm-order stream and joins no demo fill or outcome, as the block asks. I read that as allowed; the block does not say it overrides rule 3, so please confirm.

## Not verified
- It has not run against Kalshi. The candle response shape (`yes_bid` / `yes_ask` with `close` or `close_dollars`), the trades `taker_side` field and the `/markets/<ticker>` 404 for an unlisted ticker are taken from the existing readers and fixtures, not from a live call.
- "Has a book" is a proxy: production keeps no historical order book, so it means a recorded snapshot or a quoted candle. Thin-capture books cover only NFL/NBA series in its SERIES list, 30-minute cadence.
- Whether live vs historical candle/trade tiers cover every 11-18..12-08 market: both candle paths are tried and a double failure is counted.
- Whether our limit was the production touch at submit (155.1's question): this read measures the touch over the rest, not at submit.
- Claim row: the first `claim_session.sh` attempt refused (unpushed commits); a second landed as commit 4767edc. Check it reached origin/main.
- No match rate, fill rate or markout number exists yet.
