<!-- session-meta
task_id: W154.1
tier: STANDARD
timestamp: 2026-12-09T16:20:00Z
commit: a8831f0
one_line_summary: W154.1: found that fill_cause_read's "no flow at our price" used the PRODUCTION tape (authenticated=False routes to production), not demo; built demo_fill_counterparty_read (demo tape, self-cross, taker share, demo flow per day), TO RUN; GG-2073 opened; the fast fills' counterparty is NOT yet named
gg_touched: GG-2073 (opened), GG-2067 (Look 3 population stated in GG-2073)
adr_touched: none
plan_deliverable_moved: no
vision_pillar: EXECUTION
gap_measure: open GG count; E1/E3 unchanged (no box read run this session)
gap_delta: +1 GG (GG-2073); no E1-E3 number computed
pattern_sweep: grep src/ scripts/ for /markets/trades: fill_cause.py (the defect; read-only this block, not edited) and archive_dense_capture.py (a global production feed on purpose, not a demo-order read). No other demo-order reader fetches prints.
surface_delta: 0 live components (one allowlisted read-only box task demo_fill_counterparty_read; no cron, service or switch; built, not run)
-->
# Handoff W154.1 (EXECUTION), 2026-12-09

## What I found (code-verified, not box-verified)
- **The premise of this block was off.** `fill_cause_read` did not show "demo trade prints at our price". `fill_cause.fetch_trades` calls `/markets/trades` with `authenticated=False`; `KalshiMarketClient._get` sends unauthenticated calls to `_price_discovery_url()`, which is production (T-114). Every flow number in W133.2's 11-29 read and in 20261209T053826Z (385/400 NBA, 79/80 NHL, `flow if k ticks inside` ~0) is a **production** tape against **demo** orders: separate exchanges, separate books. It says nothing about the demo book. GG-2073 (HIGH).
- **What is still a demo fact:** fills, `is_taker`, fill latency (median 0.25-0.58 s; all hazard in the first third of the life) come from the demo fills endpoint. "Fills inside about 0.5 s or never" stands.
- **Downstream claims that rested on it:** H-EXEC-5's cause line (row annotated), the DECISION_LOG 11-29 W133.2 row (new row added, old row untouched), and candidates (A)/(B) in the W153.2 handoff. H-EXEC-5 is unsupported, not disproved.

## What the fast fills were
**Not answered.** No box read has run, and no ledger or fills data is on this machine. I can say what the reader will separate: own crossing (our opposite-side order or paired fill within +-2 s), other non-arm orders on the account, or a print at our price with no own-order signature (a demo market maker and real flow look identical in the public API, which has no counterparty field). Per-day demo flow 11-29..12-08: not measured.

## Built
`scripts/demo_fill_counterparty_read.py` + box task `demo_fill_counterparty_read` + `tests/test_w154_1_demo_fill_counterparty.py` (11 tests, no network, a fake demo venue and a fake production venue with different tapes; they pin that demo calls are all authenticated and production calls are all unauthenticated, that a failed tape is counted not guessed, and that no settlement / outcome / P&L word appears in the code). Per day: taker share and latency of our fills; demo prints +-2 s of each fill with `taker_side` consistency; self-cross; demo flow in a deterministic 60-ticker sample (same cap each day) with the share of orders that had a demo print at or through their limit in their 60 s life; a 12-order-per-day production sample as labelled counterfactual (ticker-match rate, print-in-minute rate, and a print-based proxy for the touch gap, because production books are not recorded historically). Wall-clock budget 780 s; every skip is a printed number. Streams; keeps small tuples; peak RSS is printed. 154.1 files only, plus own lines in `box_tasks.py`, one GG, one decision row, one H-EXEC-5 note.

## Look 3 population (GG-2067), in words
Through 11-28 cancels landed mostly 65-120 s after submit and 15-30% of orders had already ended at the venue, so those orders rested about twice as long as the PREREG's 60 s. From 11-29 cancels land at about 60 s, none ended early. By the W153.2 per-day counts about 200 of Look 2's 301 forward fills are on-time and nearly all of those are 11-29..12-01; the on-time half now grows by about one fill a day. Look 3 should count both halves and state the mix. Look 3 and its code were not touched.

## TO RUN (window, outside 16Z-04Z)
- `TO RUN: demo_fill_counterparty_read` - names the counterparty pattern and the per-day demo flow. Streams the fills pages once plus about 700 + 600 + 120 public GETs; it is not light, one at a time. Expect the 780 s budget to bind on the fill-window section first; a truncated read says so in its counts.

## Not verified
- The reader has not run against the real demo venue. Unknown until it does: whether the demo `/markets/trades` accepts an authenticated GET with `min_ts` / `max_ts` as the production one does (a refusal shows up as `failed` / `no_tape`, never silently falls back to production); that the fills endpoint still returns 11-29 fills (the horizon is printed); peak memory on the box.
- The 200 / 301 split is from handoff counts, not recomputed.
- No E1-E3 number was computed; the earlier fill_cause_read results were not re-run.
- `fill_cause.py` still fetches production prints. Not edited (block rule); a later block should fix or label it.
