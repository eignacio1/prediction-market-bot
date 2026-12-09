# Why "resting" arm orders filled as taker, and whether the demo venue left or we used it up (W156.1-A, GG-2073)

**Last reviewed:** 2026-12-09 (W156.1). Counts and prices only; no settlement, outcome or P&L (rule 3). Demo only, $0, Kelly 0.
**Evidence used:** 154.1's `demo_fill_counterparty_read` result `04_EXECUTION/BOX_TASKS/results/20261209T1615Z_demo_fill_counterparty_read.md`
(ran 2026-12-09T16:19Z) plus the code at `e5bc7ec`. **`demo_liquidity_read` has NOT run: no result of it is on main** (checked
`origin/main`, 2026-12-09 ~21:50Z). Parts 2 and 3 below are therefore open, and say so.

## 1. The mechanism (answered: from code, confirmed by 154.1's numbers)

Three facts, each read in the code at `e5bc7ec`:

| # | Fact | Where |
|---|---|---|
| 1 | The limit price of an arm order is the **production** own-side best bid. `decide()` calls `client.get_market_book`, which is an **unauthenticated** `_get`, and an unauthenticated `_get` is routed to `_price_discovery_url()`, which is always production. | `demo_fill_policy.py:229-249`, `kalshi_client.py:530-540, 1214` |
| 2 | The order is a plain limit, `time_in_force: good_till_canceled`, with **no post-only flag** (`post_only` appears nowhere in `kalshi_client.py`). A "resting" order is only resting if the venue's own book has no ask at or below the limit. | `kalshi_client.py:1150-1158` |
| 3 | The policy's own comment says the aim is "join the queue, never cross", but "never cross" was checked against production's book, not the demo book it is sent to. | `demo_fill_policy.py:9` |

So when the **demo** book held an ask at or below production's best bid, the order crossed and filled as a taker. 154.1's result shows
exactly that signature, on 11-29..12-08 (5,375 arm orders, 225 fills):

- 11-29: 116 fills, **115 taker (99%)**, all 115 within 1 s of submit, median latency 0.52 s. A rested order would not fill in 0.5 s.
- Every one of the 225 fills had a demo print at its own price within +-2 s, taker side consistent (`taker_side_ok/bad` = 225/0).
- No self-cross, no order from another account paired to ours: `own_cross=0`, `other_account_order=0`, `external_print=225`,
  `no_print_at_price=0`. Liquidity at our price came from outside our own orders every time.
- Overall 191 of 225 fills were taker (85%); the 34 maker fills are 27 on 12-01 and 7 later.

**Still not shown on the order rows themselves:** the demo book *at submit*. Kalshi keeps no book history and the order log's
`book_at_submit` is production's book (GG-2073). What the rows do show is fill price at our limit with `is_taker` true inside 1 s. The
fill-price-vs-limit-vs-production-ask table is `demo_liquidity_read`'s CROSSING section; it has not run.

## 2. Venue withdrawal vs our consumption (NOT answered; one read decides it)

What 154.1 does show, per day (orders / fills / demo prints inside our order windows, 60-ticker sample):

| day | orders | fills | fills per 100 orders | orders with a demo print at their price |
|---|---|---|---|---|
| 11-29 | 955 | 116 | 12.1 | 15% |
| 11-30 | 582 | 17 | 2.9 | 3% |
| 12-01 | 657 | 77 | 11.7 | 5% |
| 12-02 | 925 | 8 | 0.9 | 0% |
| 12-03 | 492 | 4 | 0.8 | 2% |
| 12-04 | 285 | 1 | 0.4 | 0% |
| 12-05 | 415 | 0 | 0 | 0% |
| 12-06 | 504 | 1 | 0.2 | 0% |
| 12-07 | 455 | 0 | 0 | 0% |
| 12-08 | 105 | 1 | 1.0 | 1% |

Orders kept going out at about the same rate; demo flow at our prices went quiet from 12-02. That is consistent with **both** causes:

- *we used it up:* our taker fills are a large share of everything printed on the tickers we trade, while tickers we never traded
  keep printing and keep deep books;
- *the venue withdrew:* tickers we never traded fall over the same days, and their books are thin.

154.1 sampled only tickers we ordered, so it cannot separate them. `demo_liquidity_read`'s TAPE section does (heavy vs never-traded
tickers per day, and our taker contracts as a share of every print on a ticker), and its SNAPSHOT section gives the books now.

**Gap found while preparing this (GG-2073 note): the box task `demo_liquidity_read` runs TAPE only 11-25..12-02 (script default).** Fills
fell off on 12-02 and 12-03, so that window ends where the question starts. Added `demo_liquidity_read_tape_1208` (same script,
`--tape-to 2026-12-08`; read-only, one job alone, outside 16Z-04Z).

`TO RUN: demo_liquidity_read_tape_1208` (the window files it; it also carries CROSSING and SNAPSHOT, so a separate `demo_liquidity_read`
run is not needed). How to read it:

| Printed | Reads as |
|---|---|
| prints on never-traded tickers fall over the same days as ours; thin books there | venue-wide withdrawal |
| our taker share of all prints on traded tickers near 1, never-traded tickers still deep and printing, new listings deep | we used it up |
| CROSSING: fill < limit and production ask far above the fill, and SNAPSHOT crossable-now ~ 0 | the crossing stopped because demo asks moved to or past production's bid |
| CROSSING still shows taker fills after 12-03 | crossing persists |

## 3. The demo-priced arm PREREG draft: not written, by Earl's own condition

Earl's 12-09 ruling (DECISION_LOG, "Demo arm-order price source", W155.1 row): a demo-priced arm is drafted as `PREREG_DRAFT_*.md`
**only** if `demo_liquidity_read` shows we depleted the book **or** crossing persists; if the venue withdrew the liquidity, the
production counterfactual carries the execution question. On the evidence in hand:

- **Crossing persists?** Not on 154.1's numbers: taker fills went from 115 on 11-29 to 0-1 a day from 12-04, with 285-504 orders a day.
- **We depleted it?** Unknown. It is the one number 154.1 cannot give.

Neither branch is established, so writing `PREREG_DRAFT_DEMO_PRICED_ARM.md` now would pick a branch the data has not picked. It is
built the moment the read lands on the "depleted" branch: pooled across leaves, sequentially monitored, detectable effect and decision
date stated (B-198 / COMMON_RULES rule 4); a DRAFT for the window and Earl; no order path; `demo_fill_policy` and `kalshi_client`
untouched through Look 3. If the read lands on "withdrew", the answer is `placement_counterfactual/INPUTS_POST_LOOK3.md`.

## Not verified
- The demo book at submit for any order (never logged; not recoverable).
- Anything about tickers we never traded, or our share of all prints (needs `demo_liquidity_read`).
- Who the counterparty was. The public API has no counterparty field; a market maker and real flow look the same (154.1).
- That the 60-ticker daily sample in 154.1's FLOW section is representative of all orders.
