# Decision for Earl: price demo orders off the demo book (W157.2, GG-2073, T-114)

**Last reviewed:** 2026-12-09 (W157.2). **Status:** BUILT, OFF. Nothing is switched on. The flip is yours, by name, and not before Look 3 (12-15).

## The problem, in two lines
Our ~450 demo orders a day are priced off Kalshi's PRODUCTION book, then sent to the DEMO exchange. Demo and production are two separate
exchanges with two separate books. So the order crosses a demo book it never looked at (99% of the 11-29 fills were our order hitting a
resting demo order), or misses it. E1-E3 (fills, P&L per fill, win rate on fills) cannot measure a real placement while that is true.

## What flips
One switch: **`DEMO_BOOK_PRICING=demo_book`** (exact value; anything else is OFF). It goes in `deploy/demo_fill.env` or the untracked
override file, the same way every other order switch does. ON means: the price an order rests at is read from the signed DEMO book,
not production. It covers every order path that calls `demo_fill_policy.decide`: router arm orders, NBA prop orders, shadow flat-stake
orders and paper-trader orders. Nothing else changes: same 60 s cancel, same stake, same mid-gap skip, Kelly 0, demo host only.
Under `BOT_ENV=live` the demo read refuses to run, so it can never price off a signed production book.

## What Look 3 is read on first (12-15)
H-EXEC-4's population is production-priced, rest-at-the-touch, 60 s orders. Look 3 reads that population as it is. While the switch is
OFF the order stream is byte-identical to today (golden tests, `tests/test_w157_2_demo_book_pricing.py`). Flip after Look 3 is recorded,
not before, or Look 3 reads a mix of two pricing rules.

## What E1-E3 can measure after
Every order row carries `book_at_submit.book_source = "demo"` once the switch is ON (absent when OFF), so the two populations separate
cleanly. Then:
- **E1** fills per order against the book the order actually met, not a book on another exchange.
- **E2** P&L per fill, for orders that rest on a real demo queue.
- **E3** win rate on fills vs non-fills (adverse selection), no longer confounded by crossing a book we never saw.

This is a **new population**, not a continuation of H-EXEC-4. Per your 12-09 ruling it needs its own PREREG draft before it is judged;
this block files none.

## The risk
- **Empty demo books turn orders into skips.** Fills stopped after 12-02 because the demo book stopped offering liquidity at our prices
  (cause not yet separated: `demo_liquidity_read` has not run). If demo books stay thin, ON places few orders. A one-sided or
  zero-size demo book gives **no order**, counted as `demo_book_empty`; a failed demo read is `demo_book_read_failed`. Production is
  never used as a fallback. Watch those two counts on day one.
- **Fewer orders is the cost of honest measurement.** A thin demo book that fills nothing is a result, not a bug.
- **Not yet seen on the real demo venue:** that the demo `/markets/{ticker}` reply carries bid, ask and size fields in the same shape
  production does. It is the same endpoint `is_listed_on_demo` already calls (200 vs 404), but the fields were not read here.
  If they are missing every order becomes `demo_book_empty`; that fails safe, and it would show on the first hour.

## To flip, and to undo
Flip: you say "turn on DEMO_BOOK_PRICING" by name; the window adds the line and reads back one cycle. Undo: delete the line.
At flip time the window also (a) updates `props_arm_orders_read.PRICE_SOURCE` (a fixed "production touch" label that will be wrong) and
(b) adds the two new skip reasons to `arm_funnel_read` (until then they show as class "x unknown", visible, not hidden).
