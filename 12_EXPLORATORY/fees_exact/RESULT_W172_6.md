# W172.6: exact fees and a loud order log

**Last reviewed:** 2026-12-22. Demo only, Kelly 0, no capital. Measure: E1 / E2 inputs (execution cost and the order record). No order, price or size changed.

## Plain English

- We were charging ourselves **no maker fee** on NBA, NFL and NHL game lines (Kalshi does charge one: 0.44c a contract at 50c) and **half the MLB fee**, which has been full since 12-14.
- No conclusion that was checked flips. One thing moves by enough to matter: the placement brief's "today" net had a lower bound of +0.2c, and the missing maker fee can be up to 0.44c.
- The frozen tests give the same numbers as before, because their old fee table is kept and pinned. **That means they are slightly generous** (see "For the window").
- A failed log write, a failed cancel and a half-read market list now all say so and are counted.

## The table

`scripts/refresh_kalshi_fees.py` rebuilds `quant/kalshi_fees.json` from `/series/<S>` and `/series/fee_changes?show_historical=true`: 280 series, fetched 2026-12-23T02:45:20Z.
Run by hand and at wave close; no cron. Six names in our code have no Kalshi series (KXEMERGENCY, KXLEADER, KXMLBWINS, KXMVE, KXNFL, KXNFLRUSHYDS): they print UNLISTED, are counted, and pay the standard fee.
The old table is `quant/kalshi_fees_w92.json`, verbatim.

| Series | Old (taker, maker) multiplier | New | Cents a contract at 50c, old → new | Effective |
|---|---|---|---|---|
| 107 series incl. NBA game / spread / total, NFL game / spread / total, NHL game, both multi-game combos | 1, 0 | 1, 1 | maker 0 → 0.44 | per series; combo maker 2026-08-20, KXNFLGAME 2026-01-01, KXNBASPREAD / TOTAL 2025-11-15 |
| 13 MLB (F3, F5, F5SPREAD, F5TOTAL, F7, HIT, HR, KS, RBI, SPREAD, TB, TEAMTOTAL, TOTAL) | 0.5, 0 | 1, 0 | taker 0.875 → 1.75 | 0.5 only from 2026-08-07 to 2026-12-14 |
| KXMLBGAME | 0.5, 0.5 | 1, 1 | taker 0.875 → 1.75, maker 0.22 → 0.44 | as above; maker from 2025-10-04 |
| KXNEXTIRANLEADER | taker 1 | taker 0 | 1.75 → 0 | n/a |

`money.fee(..., at=<trade time>)` gives the fee of that day. The old table put 0.5 on every MLB date, so MLB numbers on trades before 2026-08-07 were undercharged too.
KXNBAGAME, KXNFLSPREAD, KXNFLTOTAL and KXNHLGAME have no change row in Kalshi's history; they are **assumed** to have always charged maker.

## Blast radius

| Committed result | Series, side | Error, cents a contract at 50c | Could the conclusion change? |
|---|---|---|---|
| `placement_decision/BRIEF.md` (placement recommendation) | NBA / NHL game lines, maker ("+1c / +2c if filled", "today net / fill") | up to 0.44 too high | Recommendation: no (it rests on crossing losing, a taker number). "+1c / +2c" rows were already at or below zero or spanning it. **"Today net / fill" All +0.075 [+0.002, …] and NBA +0.081 [+0.004, …]: the lower bounds can cross zero.** Restate if anyone leans on them |
| `thin_fair_value` RESULT_W171_4 (maker column) | game lines, maker | up to 0.44 too high | No. No cell passed; a higher cost cannot make one pass |
| `edge_location/h4_execution/RESULT.md` | maker | up to 0.44 too high | No. All 18 cells negative by 7.6c or more |
| `quant_w106_costs/RESULT.md` | A1 table and "Known table gap" lines; MLB pre-game 0.5 | text only; its maker column used the full coefficient already | No. The two lines describing the table are now out of date |
| `exec_backfill` RESULT_W164_5 / W166_3, net_read 12-22 | resting: none filled. MLB taker rows at 0.5 | 0 on 08-07 to 12-14 trades | No. 0.5 was the real fee on those days |
| `line_moves` RESULT_W170_4, `market_calibration` RESULT_W170_1 (MLB families) | MLB taker at 0.5 | 0 if the trades are 08-07 to 12-14 (**not verified**), else 0.875 | No MLB finding is acted on. A rerun of either now charges MLB 1.0 (they pass no trade date): up to 0.875c stricter than the day's fee |
| EXP-035 fee re-score | KXMLB taker 0.5 | as above | No |
| `pot_of_gold` RESULT_W171_2 | KXMVE maker | 0; over-charges KXMVENBASINGLEGAME (maker 0) by 0.44 | No (same number old and new) |
| `info_arrival` RESULT_W170_3, `structural_consistency` RESULT_W170_2, `market_calibration` scorer H-FLB-TT-1 (KXNFLTEAMTOTAL) | NBA / NFL / NHL taker | 0 | No |
| `h5_flb`, `nfl_splits`, `nfl_playlevel`, `archive_nhl_xg` (via `costs.taker_entry_cost`) | NBA / NFL / NHL taker | 0 | No |
| W105.6 / W122.2 pot-of-gold, W94.Q exact-fee recompute | MLB taker 0.5 | pinned, so unchanged on rerun; same date caveat as the MLB rows above | No |
| `forward_entry_cost` | maker sensitivity column (headline is taker) | up to 0.44 on NBA / NFL / NHL game lines on a rerun; **not pinned** | Headline no. A rerun's maker column is stricter than the committed one |

This list is from a search of committed result files for fee use; it is not a re-run of each.

## Frozen tests, proven unchanged

`tests/test_w172_6_fees.py`, with literal numbers from the old table:

| Test | How | Fixture test |
|---|---|---|
| H-POOLED-1, LEAF-MAP-FWD, LEAF-MAP-V2-FWD (router-v2) | `quant/retro_route.py` pinned to "w92" | `test_retro_route_and_pooled_1_unchanged` |
| H-DESK-LATE-1, H-DESK-MID-1, H-DESK-LATE-MLB-1 | `desk_confirm/scorer.py` pinned | `test_h_desk_scorer_unchanged` |
| H-EXEC-4 | actual charged fee when the API gives one; otherwise "w92" in `exec_fills_export.py` and `look_3_cut.py` | `test_h_exec_4_export_fee_unchanged` |
| POT-OF-GOLD-W125 (and the W122.2 cells) | `quant/longshot_bias.py` pinned | `tests/test_longshot_bias.py`, unedited |

`exact_fee_recompute.py` (W94.Q) is pinned the same way; its test is unedited. Two placement tests had their expected numbers changed, on purpose: NBA game lines now carry the maker fee in the live placement code.

### For the window

The pre-registrations say "the exact taker fee"; the pinned scorers charge the old one.
- MLB: 0.5 where Kalshi has charged 1.0 since 12-14. **H-DESK-LATE-MLB-1, any MLB pot-of-gold leaf and the MLB leaves in `retro_route` need a decision before the first 2027 MLB forward row.**
- H-EXEC-4: a maker fill with no reported fee on a game line is charged 0 instead of 0.44c.

Options: keep the pin (the registered code) or unpin by dated amendment (the registered words). This wave kept the pin, as the block ordered.

## One fee in the code (GG-755)

`src/` now takes every fee from `quant/money.py` (7 runners, `paper_trader.py`, `coherence.py`, `pregame_shadow/fees.py`); an AST test fails on a new hand-written fee in `src/`. Multiplier-1 numbers are identical.
Left alone: hand-written formulas in about 20 `scripts/` files (most are old one-off studies; `nfl_combo_shadow` / `nba_combo_shadow` use 0.07, which is the correct combo taker rate).

## The order log (GG-675)

| Fault | Now | Test |
|---|---|---|
| Audit row dropped on write failure | stderr `DEMO_FILL_LOG_WRITE_FAILED`, `LOG_WRITE_FAILURES` counter | `tests/test_w172_6_order_log.py` |
| Failed cancel never retried | up to 3 tries (`cancel_failed_retry` rows), then `cancel_failed` and stderr | same |
| Partial market page returned as complete | `ok=False`, no markets, stderr, `PARTIAL_READS` counter | same |

Not changed: `kalshi_client` still stops paging on a short page even if a cursor is present (whether Kalshi ever does that was not checked).

## The readers

- GG-2024: `scripts/d6_trace_read.py` counts fills from the complete fill join (`d6_read.join_fills_for`) over every order, `L7_orders_by_fill`.
- GG-2065: the dashboard parser uses `distance_to_optimum.parse_fill_join`, so it reads every row, the earned-leaf row included.

## Method

M3 (cost accounting): the failure mode "fee table goes stale or silently charges zero" is closed by the refresh script and the UNLISTED count; "production facts applied to demo" still applies, since these are production fee rules and demo fills report their own fee. M9 (append-only logs, loud failure): each failure has a test.

## Not verified

- Demo orders' actual charged fee against this table.
- Any in-play fee different from the series multiplier (the old table had a phase override; the series endpoint shows none).
- The combo maker formula (taken as half the taker coefficient x the multiplier, per the schedule already in the file).
- The dashboard page was not viewed in a browser; the box sweeper's retry has not been seen on the box.
