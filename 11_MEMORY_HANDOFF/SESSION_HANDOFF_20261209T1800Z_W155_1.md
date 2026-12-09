<!-- session-meta
task_id: W155.1
tier: STANDARD
timestamp: 2026-12-09T18:00:00Z
one_line_summary: W155.1: fill_cause now reads the DEMO tape; sweep done; demo fills were production-priced buys crossing resting demo asks; why that liquidity left is UNKNOWN until demo_liquidity_read (built, not run) is run
gg_touched: GG-2073 (updated, still OPEN)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: E1/E3 unchanged (no box read run); GG-2073 narrowed to one open question
gap_delta: 0 GG opened or closed
pattern_sweep: grep src/ scripts/ for unauthenticated _get / get_market_book / /markets/trades / candlesticks: 1 fixed, 4 listed in GG-2073 (arm_orders_read:190, demo_fill_timing_audit_collect:47, w102_3_night/collect_night:21, paper_trader:389) plus the order path
surface_delta: 0 live components (one allowlisted read-only box task demo_liquidity_read; built, not run; no cron, service or switch)
-->
# Handoff W155.1 (EXECUTION), 2026-12-09

## Cause and its strength
- **Mechanism of the fast fills: production-priced crossing. Strong (code-verified + W154.1 box data).** `demo_fill_policy.decide` reads the book with an unauthenticated `_get`, which goes to production (T-114); the limit is production's best bid. A buy there that fills as taker (99% of fills 11-29) hit a demo ask at or below production's bid. All 225 fills had a demo print at our price.
- **Why the liquidity left: UNKNOWN** (venue-wide withdrawal vs we depleted it). Not separable from existing data: no tape on tickers we never traded. Evidence so far: 225 fills in 10 days against 5,375 orders is small, nothing shows us walking a book; Kalshi's changelog has no demo change 11-20..12-09 (docs.kalshi.com/changelog; its status page did not resolve). Who posted the liquidity is not in the API and is not inferred.

## Done
- `fill_cause.fetch_trades` -> demo tape (`authenticated=True`), `tape_venue` printed; tests pin it.
- Sweep list and affected published numbers (W133.2 11-29, 20261209T053826Z, H-EXEC-5 cause line, W153.2 candidates) in the GG-2073 update; DECISION_LOG correction row (new row only); H-EXEC-5 row annotated.
- `scripts/demo_liquidity_read.py` + box task + `tests/test_w155_1_demo_liquidity.py` (11 tests, no network; pin demo calls all authenticated, production calls all unauthenticated, no settlement/outcome/P&L word).
- Not changed, by rule: order path, `kalshi_client`, `demo_fill_policy`, H-EXEC-4 population, `arm_orders_read.py:190` (feeds frozen Look 3 inputs).

## TO RUN (window, outside 16Z-04Z, one at a time)
- `TO RUN: demo_liquidity_read` - separates venue-wide withdrawal / depleted / converged books. Streams fills pages once plus about 300-500 public GETs under a 700 s budget; peak RSS printed (W154.1's read printed 64 MB, over the 60 MB bar; not verified lower here).

## Decision (RULED by Earl 12-09: keep production-priced; no order-path change; demo-priced arm only as a draft PREREG after the read, on the depleted / persistent-crossing branch)
Keep the production-priced order for H-EXEC-4, and decide whether a demo-priced arm (price read from the demo book) is a new arm with its own PREREG. Changing `get_market_book` changes H-EXEC-4's population.

## Not verified
- demo_liquidity_read has not run: whether demo `/markets` accepts `min_close_ts`/`max_close_ts` and `status=open` listings, and the orderbook shape (parser handles `orderbook_fp` dollars and legacy cents), are untested against the live demo. Failures print as counts.
- No step-0 number from the box: the fill-vs-limit and fill-vs-production-ask distances are in the reader, not computed.
- Changelog: read from docs.kalshi.com only through the first ~40k characters (covers the date range); status page unread.
- Local tests: the system Python lacks `tomllib` and some deps, so only the files named here were run (68 passed); CI not run.
- Nothing pushed to main; branch `w155-1-demo-liquidity`, draft PR.
