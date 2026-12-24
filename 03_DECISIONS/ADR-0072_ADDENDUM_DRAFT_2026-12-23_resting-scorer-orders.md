# ADR-0072 Addendum — DRAFT — 2026-12-23 — resting scorer orders (`PM_SCORER_REST`)

**Status: DRAFT. Not accepted; the window rules on it.** Nothing here is live: the switch is OFF, no cron is installed. The frozen ADR-0072 file is not edited.
**Decisions logged:** false (none taken yet)
Measure: EXECUTION E1, E2, E3. Spec: `12_EXPLORATORY/scorer_rest/SPEC.md`.

## Why ADR-0072 does not cover it

ADR-0072 and its 2026-11-12 addendum cancel a demo order after `DEMO_FILL_CANCEL_AFTER_S` (60 s). The question here (do cheap scorer bids fill over hours, and only when wrong) needs an order that rests from 6 hours before the start to 5 minutes before it.

## What would change, for this stream only

| Item | Rule |
|---|---|
| Lifetime | Posted once, when start - now is in (5 h 45 m, 6 h]. Cancelled from start - 10 min (cron every 5 min), at the latest start - 5 min by rule. Never amended or re-posted. |
| Contracts | NHL goal 1+ and NFL touchdown 1+, YES, mid 3c to 20c at post time. |
| Price | Bid + 1c; the bid when the spread is 1c or less. Read from the production book; refused if the order would cross the demo book. |
| Size | Flat $1 demo stake, one order per contract. `kelly_fraction` 0. |
| Caps | $25 an event, $400 a day (demo measurement caps, sized for this stream: a slate of about 400 one-dollar orders; not a real-money constant, GG-1935). Every skip reason is counted. |
| Log | Own file `logs/scorer_rest/orders.jsonl`; own client order id namespace `scorer-rest/{ticker}`. Not a `shadow_order` row and not an arm order, so no ADR-0072 verdict population changes. |
| Overlap | Skips a contract any other order already exists on. |
| Cancel on restart | Intent is logged with the client order id before submit. Each run lists resting orders, cancels its own that are due, and cancels orphans matched to a logged intent. It never cancels another stream's order. |
| Switch off / uninstall | `off` cancels everything this stream has resting on the next run; uninstall runs `--cancel-all` before removing the cron line. |
| Kill switch | Global or shadow-band halt stops new orders, and the next run (every 5 min) cancels everything this stream has resting (W176.5). |
| Venue-side expiry | Each order carries `expiration_time` = start - 5 min (W176.5), so it leaves the book if the box or cron stops. |
| Host | `demo_host_ok()`; any other host is refused. |

## Known exposure

- A halt cancels on the stream's next run, up to 5 minutes later, not inside NFR-03's 60 seconds. **Window ruling needed** on whether that is enough for a $1 demo bid.
- `expiration_time` is in Kalshi's published V2 request schema (`CreateOrderV2Request`, docs.kalshi.com/openapi.yaml, read 2026-12-23) and is tested against a fake venue only. No demo order has been sent with it: the first placed order's readback is the check.
- The adapter change is an optional argument; with it absent the request body is unchanged, so no other stream's order differs.

## Not changed

Seed, share, judged n, the 60-second rule for every other demo stream, any verdict, any stake or Kelly value. No real capital (Hard Rule 2).
