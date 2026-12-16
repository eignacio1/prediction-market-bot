# E1 restated from the demo venue's own records (W157.3)

**Written:** 2026-12-10 (W157.3). **Last reviewed:** 2026-12-10. **Status:** READER BUILT AND TESTED, **NOT RUN** (no demo credentials outside the box; TO RUN after 04Z by the window).
Counts and prices only (COMMON_RULES_W157 rule 3): no settlement, outcome, markout or P&L is read. Demo only, Kelly 0, $0.

## What the reader does (`scripts/e1_restated_read.py`, box task `e1_restated_read`)
Per book (family) x UTC day since the 2026-11-06 epoch, from authenticated demo GETs only:
- `/portfolio/orders`: placed, filled (fill_count > 0), cancelled (canceled / expired, no fill), still resting, other.
- `/portfolio/fills`: fill rows, taker rows (`is_taker`), contracts, taker contracts, and **taker share of fills** (rows and contracts).
- Both pulls print the oldest row the venue still returns (it drops old orders, W115.2). A day before that horizon is UNMEASURED, not zero.
- LOCAL placed count (our arm-order log) beside each cell, labelled, so a venue-vs-log gap shows where it is. The venue count includes books the arm-order log does not (props, anything else on the account).
Production is never read in this part. The one JSON line `E1_JSON: {...}` carries every number (schema `e1_restated/1`; `python3 scripts/e1_restated_read.py --from-result <box result .md>` prints it and the one-line answer).

## Published E1 numbers to compare (source, instrument, restated cell)
Fill in the right-hand column from the box result; mark DIFFERS when the venue figure differs from the published one.

| Published number | Source | Instrument | Restated (demo orders / fills endpoint) |
|---|---|---|---|
| E1 ALL 453 / 6931 filled = 6.5%; NBA 421 / 5833; NFL 16 / 63; NHL 16 / 1035 | `distance_read` 20261209T055813Z, fill join read 2026-12-03T01:46Z | local arm-order log joined to venue fills | PENDING BOX RUN |
| per-day sent / filled, 11-18 .. 12-09 (11-29 955 / 116; 11-30 582 / 17; 12-01 657 / 53; 12-02 925 / 8; ...) | `order_attribution_read` 20261209T0514Z | local log joined to venue fills (order ids) | PENDING BOX RUN |
| 225 fill ROWS 11-29..12-08 (116, 17, 77, 8, 4, 1, 0, 1, 0, 1 per day) vs 53 orders-filled on 12-01 | GG-2073 RESULT, `demo_fill_counterparty_read` 20261209T1615Z | demo fills endpoint (rows, not orders) | PENDING: this reader prints rows AND filled orders per cell, which reconciles 77 vs 53 |
| taker share 99% (11-29), 94% (11-30), 65% (12-01), "nearly all after" | same | demo fills `is_taker` | PENDING: per day x book |
| "385/400 NBA and 79/80 NHL sampled misses saw no print at our price" (W133.2, 11-29); "flow if k ticks inside ~ 0" (20261209T053826Z) | `fill_cause_read` | **PRODUCTION tape** (GG-2073): wrong instrument, already corrected by W155.1 | NOT restated here; this reader makes no flow claim |
| E1 per-order "placement at the touch" rows built on `book_at_submit` | `placement/*`, `ab_read`, `exec_fills_export` | **PRODUCTION book** (T-114) | the order PRICES are production-derived; E1 COUNTS (placed / filled / taker) are demo records and stand |

What stands regardless: fill counts, `is_taker` and latency come from the demo fills endpoint and were never wrong. What was wrong is any number that said something about demo FLOW or the demo BOOK at submit while reading production.

## Earned leaf: can its taker orders fill on today's demo book?
`NFL|NFL_SPREAD|T3|4|down`, RIDE, `placement = earned_leaf_taker`, live in config since 12-08 (`deploy/demo_fill.env` carries `PM_EARNED_LEAF_TAKER=on`, `PM_NFL_PER_LEAF_SCOPE=earned_leaf`). The reader answers from numbers, nothing else:
1. Local tally since 12-08T10:00Z: skips by reason, placed, placed with the taker tag, refused-before-Look-2 (GG-1935).
2. Each placed taker order: limit, the PRODUCTION book at submit (the only book recorded at submit), the venue's order status and fill rows.
3. Demo book NOW for its tickers, and for every open NFL spread market (the leaf is a subset): resting size at or through the price a taker order pays. That price is the PRODUCTION far touch (the order path reads production's book, T-114), so a YES buy at production's ask needs demo NO bids >= 100 - ask.
4. **Pre-stated readings.** Zero size at or through the taker price on every open NFL spread market with a production quote -> "cannot fill now" (the leaf cannot, it is a subset). Size on some markets -> "can fill on those tickers only", read against the leaf's own tickers. No production quote anywhere -> UNDETERMINED, not a yes or a no.
5. **Not claimed:** the demo book AT SUBMIT. It was never recorded. A book snapshot is "now", and a fill or no-fill on a past order is the venue's status, not an inference from the snapshot.

### Dated note for the qualification DRAFT (Earl's; `PREREG_QUALIFICATION_DRAFT_W146_1.md`), 2026-12-10, to be completed from the box result
- The draft's placement B accrues evidence only when a taker order fills. Fills need resting demo size at or through the production far touch. GG-2073's own result: demo fills fell from 116 (11-29) to 0-1 a day after 12-03, and 12-04..12-08 had 0 or 1 fill a day across ALL books (taker share is not published for those days).
- So, **before the box read is in**, the expectation is that the leaf accrues few or no fills this season unless the NFL spread demo book carries size at the production touch. This is an expectation from the published fill counts, **not a measurement of the leaf**.
- After the read: if "cannot fill now" holds on two reads a day apart, the draft should say placement B accrues zero fills until the demo book changes, and that any qualification count this season comes from the archive CLV path (`closing_line_read`), not from demo fills. If it holds only on some tickers, name them.
- Nothing here changes the draft's win rule, n*, or any pre-registration. Earl decides what the draft says.
