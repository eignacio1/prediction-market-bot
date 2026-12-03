# W138.1 — the evidence-rate funnel, slate to settled fill

Last reviewed: 2026-12-03 (W138.1). Sources: box `arm_funnel_read` (`scripts/arm_funnel_read.py`, PR #667 / #671) results
`04_EXECUTION/BOX_TASKS/results/20261203T042100Z_arm_funnel_read.md` and `20261203T045524Z_arm_funnel_read.md`
(read 2026-12-03T04:24Z / 04:55Z, log 210,078 rows since the 11-06 epoch, 28 archive days), and `20261203T013840Z_fill_join_read.md` for E1/E2.

**Caps profile the numbers come from: `raised` (25 / 2,500 / 1,500 per event / day / arm, demo USD).** Deployed env line
`ARM_BOOK_CAPS=raised`; 14,731 rows carry `raised`, 393 carry `base`, the rest never reached sizing (or predate the field).
The raise took effect 11-17/18; weeks below are 7-day blocks of the row's own time, w0 = 11-06 to 11-12, w1 = 11-13..11-19, w2 = 11-20..11-26, w3 = 11-27..12-03.

## The answer in one paragraph
The trees do **not** see ~8 games a week because of caps or bugs. 8.24 is the power ledger's yield for H-EXEC-2: FADE **filled and settled**
games. Games with an arm order **sent** run 10–37 per week per arm × family (e.g. NBA/spread/FADE 22, 11, 24 for w1–w3). The loss is between "order sent" and
"order filled": NBA 60 of 111 spread games filled, 36 of 100 total, **0 of 84 team-total**; NHL 8 of 81, 4 of 66, 1 of 92. Sampled unfilled NHL orders: 79 of 80 had no
trade at our price in the 60 s (fill_cause_read 11-29; NBA 385 of 400). That is class (d), market. The caps and routing bugs that did cost games are
**already fixed and are history in this data** (below). I found no live cap or bug that costs games, so **no flag was added** (an empty flag is surface with nothing behind it, Hard Rule 14).

## Funnel by game, each game counted once by the furthest it got in any arm (S0 slate → seen → sent → filled → settled)
| sport / family | S0 slate | S1 seen | S3 sent | S4 filled | S5 settled | routed, not sent | unrouted only | NO_BET only |
|---|---|---|---|---|---|---|---|---|
| NBA moneyline | 202 | 156 | 0 | - | - | 0 | 0 | 156 |
| NBA spread | 202 | 154 | 111 | 60 | 60 | 16 | 5 | 22 |
| NBA total | 202 | 154 | 100 | 36 | 36 | 19 | 18 | 17 |
| NBA team total | 202 | 153 | 84 | **0** | 0 | 25 | 0 | 44 |
| NBA props | 168 | 152 | 0 | - | - | 0 | 0 | 152 |
| NHL moneyline | 198 | 159 | 81 | 8 | 8 | 11 | 33 | 34 |
| NHL spread | 198 | 159 | 66 | 4 | 4 | 9 | 34 | 50 |
| NHL total | 198 | 159 | 92 | **1** | 1 | 7 | 33 | 27 |
| NFL spread | 58 | 44 | 6 | 3 | 3 | 38 | 0 | 0 |
| NFL total | 58 | 44 | 6 | 2 | 2 | 38 | 0 | 0 |
| NFL team total | 58 | 44 | 2 | 1 | 1 | 42 | 0 | 0 |
| NFL moneyline | 58 | 44 | 0 | - | - | 0 | 0 | 44 |

Rows, per arm: `arm_funnel_read` cell table (e.g. NBA/spread/FADE 2,434 rows seen, 784 orders over 58 games, 66 fills over 28 games).

## Each loss step, with a number and a class
(a) routing by design · (b) cap/filter on the demo path with no derivation · (c) bug · (d) market.

| step | loss | class | evidence |
|---|---|---|---|
| S0→S1 slate games never seen by the router | NBA 48 of 202 per family, NHL 39 of 198, NFL 14 of 58 | **cause not verified** | archive has the game, no shadow row reached `arm_orders.act`. Owner: shadow_route / filter_supply (138.2) → **GG-2031** |
| S1→S2 NO_BET | 157,302 rows; moneylines and props NO_BET in every game | (a) | `arm_orders.act` NO_BET; a routing result, kept |
| S1→S2 ERROR / UNROUTED | 11,913 rows, 302 game-arm pairs; unrouted-only games: NBA 5 spread / 18 total, NHL 33-34 per family | (c), **fixed, historical** | rows only in w0 (1,820) and w1 (10,093); **0 in w2 and w3** (GG-1939 #503/#507, NHL store 11-18) |
| S2→S3 NFL per-leaf rule | 13,364 rows (w1 248, w2 7,398, w3 5,718); NFL games with an order 6 of 44 | (a) by operator decision | `arm_orders.py` `NFL_PER_LEAF_REASON`, operator 11-17 17:45 PT. Largest remaining NFL loss; his to revisit, not changed here |
| S2→S3 day cap | 9,486 rows; 13–23 games per NBA family had it as the dominant skip | (b), **fixed** | all in w1 under base ($50/day); **0 rows in w2/w3** under raised. `arm_sizing.RAISED_CAPS`, derivation: W116.2 addendum, operator 11-17 |
| S2→S3 `daily_breaker` | 690 rows | (b)→fixed | w0 only; real-money constant removed (GG-1935, #504) |
| S2→S3 event cap (25 raised) | 4,307 rows under `raised` (event-cap rows by week: w1 1,771, w2 818, w3 3,299) | (b) but costs rows, not games | no routed-not-sent game lists it as dominant skip; a game that hits the event cap already has orders |
| S2→S3 same-game cluster cap | 3,402 rows | (b) rows only | correlated legs sized as one by design (`arm_sizing._cluster`, 110.4 joint) |
| S2→S3 `mid_gap_above_threshold` | 276 rows | (a) | ADR-0072 registered `DEMO_FILL_MAX_MID_GAP` 0.05, a frozen-test parameter: not touched |
| S2→S3 `not_listed_on_demo` / one-sided book | 248 / 77 rows | (d) | demo venue and book |
| S2→S3 `side_unavailable_or_disagrees` | 25 rows, 16 games | unclassified | `arm_orders.side_for`; too small to matter |
| S3→S4 sent, not filled | NBA team total 0 fills of ~1,400 orders; NHL 16 of 1,035 (1.5%); overall 453 of 6,931 (6.5%) | (d) | `fill_cause_read` 11-29: unfilled = market, no print at our price (NHL 79/80, NBA 385/400) |
| S4→S5 filled, not settled | 0 | - | every fill in this read is settled |

## The flag
**None.** Step 3 asked for fixes to (b) and (c) behind a flag. Every (b) or (c) that cost games is already fixed and shows zero rows since w2; the (b) that remains
(event cap, cluster cap) costs rows, not games. A flag would change nothing measurable. Nothing in `arm_sizing.py` or `arm_orders.py` was edited. Frozen tests count the same rows as before.

## Projected rate and the earliest-earned-arm dates (`funnel_calendar.py`, W137.1's functions unchanged, R only)
No flag, so the projected rate with a flag equals today's: **8.24 games/wk**, the dates are W137.1's: +0.10 pooled 2027-05-05..12, +0.05 pooled 2028-09/10, +0.02 and +0.03 never.
The only larger rate the data supports is the SENT-game rate, usable only if CLV licenses unfilled orders as outcomes (H-MEAS-1 / H-EXEC-2 "with clv_outcome"), so it is
conditional, not earned: NBA/spread/FADE sent games 22, 11, 24 (mean 19 per week):
| net | share of family | 8.24/wk pooled | 19/wk pooled | 19/wk judged alone |
|---|---|---|---|---|
| +0.10 | 1/2, 1/4, 1/8 | 22–23 wk (2027-05-05..12) | **10 wk (2027-02-10)** | 16 / 32 / 63 wk (2027-03-24 / 07-14 / 2028-02-16) |
| +0.05 | 1/2, 1/4, 1/8 | 94–98 wk (2028-09/10) | 41–43 wk (2027-09-15..29) | 71 wk / never / never |
Not in any split PREREG.

## What was not verified
- Why 24% of the slate never reaches the router (no log for it; GG-2031).
- The archive's slate counts games for series the archiver covers; a game with no shadow row is not necessarily a router fault (postponed, pre-window).
- "Game" = distinct date-coded game key; weeks use the game date, so w0 is partial and w3 counts games through 12-03.
- Fills are only as complete as the fill join (complete=True, 49,874 fills, 12-03). The 8.24 = FADE filled games reading is my match to the data (NBA/spread FADE 28 filled games over ~3.9 weeks ≈ 7), not a re-derivation of the power ledger.
- The two events-per-day caps were not tested for their own derivation beyond the W116.2 addendum text.
