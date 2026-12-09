# Handoff W153.2 (EXECUTION), 2026-12-09 ~05:30Z

vision_pillar: EXECUTION (E1). gap_measure: open GG count. gap_delta: +2 (GG-2067, GG-2068). surface_delta: +0 live components (one allowlisted read-only box task, `order_attribution_read`; no cron, no service, no switch). pattern_sweep: the per-day / per-cell attribution is one script; `arm_funnel_read`, `capacity_read`, `fill_join_read` were not touched beyond #758.

## Done
- **#758 merged 04:42Z.** Rebased three times (append-only logs; main moved each time), fixture tests 21 green, 851 passed across every file touching the placement / reader modules, CI green. **Look 3 guard:** `tests/look3_guard_w153_2.py` runs `load_placed -> fill_join.run -> look_3_cut.cut_rows -> compose_header` on a main checkout and on the #758 branch over the same synthetic log, with and without earned-leaf taker orders: output (1 header + 35 rows) byte-identical (`cmp`). Look files not edited.
- **#766, #767 merged:** `scripts/order_attribution_read.py` + `order_attribution_read` box task. Per day x sport x family x arm x placement: sent, filled, cancelled, ended, cancel_failed, no_cancel_row; non-fills by distance from own touch and cancel delay; per-day hours-to-start and spread splits; `local_filled` cross-check. **Joins no settlement, close, markout or won field** (tests pin it). Box: 52 MB peak, seconds. Results: `04_EXECUTION/BOX_TASKS/results/20261209T0456Z_...` and `20261209T0514Z_...`.

## The cause (what the counts show, and what they do not)
Per day, all sports (sent / filled): 11-29 955/116 · 11-30 582/17 · 12-01 657/53 · **12-02 925/8** · 12-03 492/4 · 12-04 285/1 · 12-05 415/0 · 12-06 504/1 · 12-07 455/0 · 12-08 105/1. NBA team totals never filled (0 of ~1,000 resting); NHL totals near zero all season.
Ruled out by the counts:
- **Orders stopped:** ~450 a day are still sent. **Cancel path:** cancels land at ~60 s every day since 11-29, 0 cancel_failed, 0 no_cancel_row. **Fills pull blind spot:** venue fills and the cancel path's own fill evidence (`local_filled`) agree to within 2 on every day.
- **Placement / distance:** all NBA orders rest at their own touch (<=0c) or 1c inside, on every day.
- **Mix:** tight-spread (<=1c) orders filled 29 of 233 on 12-01, 2 of 190 on 12-02, 0 of 97 to 1 of 116 on 12-04..12-07; orders <=2 h to start 20 of 92 then 7 of 147 then ~0. Same mix, fills gone.
- **Code:** no order-path commit 11-29..12-08 with a flag ON (flags built OFF: placement branch, A/B, taker until 12-08 02:53Z, per-leaf scope). The D13 flip is after the stall.
**One real change:** cancels were late before 11-29 (mostly 65-120 s, tail over 120 s; 15-30% of orders per day already ended by the venue) and on time since (W131.2 streamed `pending_cancels`, 11-28 15:48Z). That doubled the effective lifetime of the earlier orders, so it explains part of the higher early fill count but not the 12-02 drop (11-29..12-01 had the 60 s lifetime and 3-12% of orders filled). Logged GG-2067.
**Two candidates, not separated:** (A) the demo book no longer trades through resting touch orders (thin or changed flow, queue); (B) the book logged at submit is off the venue's real touch, so orders rest where nothing trades. **Separate with TO RUN below:** public trades during each order's 60 s window on 12-01 vs 12-05: trades at or through our price with no fill = venue/matching (A); no trades = flow (A, market); trades only away from our price = book mismatch (B).

## Fix
None. Nothing found is a defect in a demo path with a small test-gated fix, and any change to placement or lifetime changes what H-EXEC-4 measures: **proposal for Earl:** none yet; if (B) is shown, fix the book read; if (A), consider whether H-EXEC-5's 20 s / cross arm is the better measurement. `demo_cancel_sweeper` is not implicated (153.1's file).
Look 3 population: score nothing before 12-15; state or split the 11-18..11-28 vs 11-29+ cancel-delay populations (GG-2067).

## TO RUN (window, outside 16Z-04Z)
- `TO RUN: fill_cause_read` - separates (A) from (B) above; it samples public trades, so it is not light.
- `TO RUN: order_attribution_read` weekly, counts only, until fills recover.

## Not verified
- Candidate (A) vs (B) (needs fill_cause_read). Whether other Kalshi demo participants changed on 12-02. `arm_orders_read` still times out (GG-2068). No E2/E3 number after 12-03 was computed (Look 3 rule).
