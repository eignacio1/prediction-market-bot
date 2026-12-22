# Program DESK field audit (W167.6, 2026-12-21)

Sources: **ledger v2** = `board_draws/challenger.py` rows (`FIELDS`); **backfill** = `exec_backfill/` over settled shadow rows (`net_read.KEEP`), the price archive and the trade tape. Read from code; box data files were not opened.

**The II.10 opportunity set is not available yet.** II.10 names ledger v2 rows. The runner is manual and default OFF (`RUNTIME_REGISTRY.toml`), no `exp_output/BOARD_CHALLENGER/` exists locally, and the box keys write scratch ledgers only. Ledger v2 also carries no settlement. The first round therefore uses settled shadow rows routed by router v1 (the W164.5 replay).

| Field | Ledger v2 | Backfill (shadow row + archive + tape) |
|---|---|---|
| Price at decision | yes (`yes_bid`, `yes_ask`, `quote_ts`) | yes (`yes_bid`, `yes_ask`, `ts_utc`) |
| Book top size and depth | **missing** | depth archive exists (`depth_<day>`); the 12-19 calibrate run found almost no order within 300 s of it. **Missing in practice** |
| Time to start | **missing** (only `band`) | yes (`start_time_utc`, `horizon_hours_to_start`) |
| Line move | **missing** | derived (`retro_route.add_moves`, between logged rows) |
| Fee | derivable from series + price | computed exactly (`quant.money.fee`, taker and maker) |
| Settlement | **missing** (join by ticker needed) | yes (`y`) |
| Model probability | `serving_p`, `engine_p` | `p_yes` |
| Trade prints | **missing** | from 2026-11-10, only NBA player props, NBA moneyline, NBA team total, NFL moneyline, within 3 h of start |

| Axis | Can it be replayed now? | What is missing |
|---|---|---|
| How | partly | resting fills need tape (dates and series above); size beyond 1 contract needs depth |
| When | partly | time to start and line move are there; news windows are not on the rows |
| What | partly | single markets yes; combo quotes and combo settlement **missing** |
| How much | no | depth **missing**; a portfolio-level replay is not built |
| With what | no | no combo price or combo settlement on either source |
| Exit | partly | the archive gives later bids about every 20 min, no size; no exit replay is built |

**Seals limit the window.** LEAF-MAP-FWD seals every routed decision whose game starts from 2026-11-12T00:25Z. The replay sees games before that only. Tape starts 11-10, so resting policies have about two days of tape on four series. Taker and cross-if-edge need no tape and use the whole pre-seal history.
