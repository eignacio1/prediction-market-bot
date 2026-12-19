# RESULT W164.5 — execution backfill (REPORT ONLY, no verdict)

**Last reviewed:** 2026-12-18. **Label on every number here and in the keys' output: BACKFILL from archived books and the production tape. Never live execution evidence (GG-527).**

## Status, plainly
**The code is built and tested (22 tests incl. fence and box-key checks, fixtures only). The two box keys have NOT been run: the data (archive, tape, demo fills, shadow rows) is on the box and this
session had no box access. So this file holds NO calibration number and NO net number.** The tables below are the empty shape the keys fill; the window runs
`exec_backfill_calibrate_read` and `exec_backfill_net_read` after merge, outside 16Z-04Z, and pastes their tables into section 2 and 3. Nothing is estimated from memory.

## 1. What was built (12_EXPLORATORY/exec_backfill/)
- `backfill.py`: pure. Decision + archived books + depth samples + prints -> `taker_fill` (yes / no / unknown_depth / no_book), `taker_price`, `resting` (sure / maybe / no /
  unknown_tape / na), `resting_price`, taker `fee`, maker `resting_fee`.
  - **Taker:** price = the far touch of the latest archived book row at or before ts and no older than **N = 300 s** (the dense capture's 5-minute game cadence, the finest the
    archive has; older and the quote has drifted a tick on NBA / NHL boards; the 20-minute rows qualify only by luck). Marketable only if the touch is at or inside the limit.
    Size: a two-sided quote proves >= 1 contract, so a **1-contract decision needs no depth**; larger needs a depth sample within 300 s whose own far touch is within a tick of the book
    row's, else `unknown_depth` (counted, not guessed). Fee: `quant.money.fee`, the series' own schedule.
  - **Resting = `at_or_through` over [ts, ts + lifetime]** (demo_fill_counterparty_read's rule, volume-weighted): `sure` = prints strictly THROUGH the limit carry >= the order's contracts;
    `maybe` = prints at the limit, or through it with less size; `no`. **No tape for that ticker / time = `unknown_tape`, never `no`.**
  - Adverse selection on resting orders is **understated by construction**: a print at our price does not say we were at the front of the queue, and the fills a resting backfill adds are the ones
    that print through us. Read the resting column as a range and as an upper bound on fills.
- `data.py` loaders (one UTC day of tickers in memory), `calibrate_read.py` (box key `exec_backfill_calibrate_read`), `net_read.py` + `sealed.py` + `scripts/exec_backfill_net_read.py` (box key `exec_backfill_net_read`; the wrapper holds the one sealed-file write because the EXPLORATORY fence forbids writes outside its folder).

## 2. Calibration (costs only, no outcome): backfill vs what demo did — TO FILL from `exec_backfill_calibrate_read`
Population: every placed game-arm order since 11-06 (the props arm-order log is NOT read; a gap). Per arm x placement: orders, resolved, demo filled (taker-flagged), backfill taker yes / no /
unknown_depth / no_book, resting sure / maybe / no / unknown_tape, then agreement for the LOWER prediction (taker yes or sure) and UPPER (plus maybe): TP, FP (**over-fill**: backfill filled, demo did not),
FN (under-fill), TN, undecidable (never in a rate); price gap (demo fill price minus predicted, cents).
**Two venues, one comparison.** The demo exchange is a separate book (GG-2073) and orders since 12-17 are priced off the demo book, so a miss mixes backfill error with venue difference. The key cannot split them.

**Pre-registered modal outcome for the calibration (written before any number):** (1) the backfill **over-fills resting orders** (FP > FN on the upper prediction) wherever a tape exists; (2) taker agreement
is high for 1-contract decisions; (3) for the order sizes demo actually places, most taker predictions are `unknown_depth` because depth is sampled, not continuous; (4) most resting predictions are
`unknown_tape` — see section 4, this one is structural and known today without a run.

## 3. Backfilled net after costs — TO FILL from `exec_backfill_net_read`
Per arm / arm x family / arm x leaf, game-clustered (interval printed at >= 15 games), pre and post the 11-06 floor, three columns: **taker** (every decision crosses), **sure_rest** (every decision
rests at the touch, only sure fills count), **taker_plus_sure_rest** (those fills pooled). 1 contract, exact fee. Routing words come from the taker column only: "survives costs as a taker" needs an interval above 0;
"loses to costs as a taker" an interval below 0; otherwise "not told". **Which arms survive costs as takers: UNKNOWN until the key runs.**

### Held back, sealed, computed blind (operator addendum 12-18 15:01 PT)
The queue's list was verified against the code; two corrections:
| test | population | start | verdict of the check |
|---|---|---|---|
| H-POOLED-1 | MODEL_FADE x NFL_SPREAD / NBA_SPREAD / NHL_PUCK_LINE | 2026-12-14T00:00Z | **confirmed** (`pooled_1_look.py` F; PREREG_POOLED_1: frozen 12-09, the F guard is met) |
| LEAF-MAP-FWD | every (leaf, arm) of the v1 map | **2026-11-12T00:25Z, not 11-06** | **corrected** (`quant/leaf_map_forward.py` FREEZE; its PREREG: rows before it are "fit or held-out data, never forward"). 11-06 .. 11-12T00:25 is therefore usable |
| LEAF-KEY-FAV-FWD | per-leaf arms keyed by favourite price | 2026-12-05T16:42Z | inside the LEAF-MAP-FWD rule (later start, same rows) |
| H-EXEC-4 | demo FILLS from 2026-11-20T20:00Z | 11-20 | **not in this read**: it has no demo fills (the net key reads shadow rows; the calibration key reads fills with no outcome field) |
| LEAF-MAP-V2-FWD / H-ROUTER-2 | v2 / pooled arms | 12-04 / weekly | not in this read: it replays v1's router, no v2 arm is computed |
**Consequence the window should see:** because the replay IS v1's router, LEAF-MAP-FWD's rule seals every routed decision from 11-12T00:25Z on. What stays open is everything before it (pre-floor AND 11-06..11-12) and
any decision with no routed arm. If the operator wants post-11-12 games open for a different arm set (not v1's leaves), that needs a different replay (a new arm table), not a different seal.
The sealed tables go to `exp_output/sealed/exec_backfill_net_<UTC>.json` on the box, mode 0600, gitignored; the key prints that path and the file's **sha256 only**. The window records the sha256 here at run time.

## 4. What is already known without a run (structural, from the capture code)
- **The tape covers only PRINT_SERIES**: NBA player props, KXNBAGAME, KXNBATEAMTOTAL, KXNFLGAME, inside each market's 3 h pre-start window, forward from 2026-11-10 (`archive_dense_capture.py`, W127.4). **Spreads, totals, NHL
  everything and NFL props have no tape.** For those arms the resting column is `unknown_tape` by construction, so the "taker + sure-resting" column equals the taker column there. Before 11-10 nothing has a tape.
- To open the resting side for the other families (the biggest gap in this block), the tape capture's PRINT_SERIES must widen (it was cut from 159 MB/day for disk). Or candles (the W156.1 production-candle path) as a tape proxy: a minute's low print below the limit is a "sure". Neither is built here.

## 5. STRETCH — depth coverage (proposal only; the measurement is in the calibrate key's `coverage` block)
The key prints, per market family, the share of decisions with a depth sample within 60 / 300 / 900 s (and a book within 60 / 300 / 1200 s, and a tape). The archiver already runs
`--depth-sample-per-family 2` on its `*/20` lines (RUNTIME_REGISTRY), so coverage can only be low for the families those lines do not cover. **If low, the one-line change** is raising that flag on the NBA / NHL / NFL game lines.
Request cost = N x families x runs per day, each at the 0.3 s floor: at N 5, 12 game families, 72 runs a day = 4,320 requests a day, about 22 minutes of paced reads, about +0.05 requests a second on average. Re-derive from the installed cron lines before proposing it; not applied.
