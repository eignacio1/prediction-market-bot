# W172.3 SPEC: do Kalshi game-winner prices overshoot after sudden in-game moves?

Committed before the candle pull is scored and before any settlement is joined to any jump. EXPLORATORY look-back; no order, no switch,
Kelly 0. EXP-NHLINPLAY-003 (forward, FLOW rows) is a different population and is not touched. (Endpoint probes before this file printed the
result field of a few markets; no jump had been computed.)

## Data
- Markets: series KXNBAGAME, KXNHLGAME, KXNFLGAME, KXMLBGAME. One game = one event. Market = the first ticker of the event, sorted.
- Start: NBA / NHL / NFL = expected_expiration_time - 3 h; MLB = the ticker's date and time, Eastern (checked against
  `market_calibration/rows.parquet` start_ts: equal on NHL 678/678, NBA 626/628, NFL 190/198, MLB 50/56). An MLB game whose
  expected_expiration_time - ticker time is outside [2 h, 5 h] (postponed / moved) is dropped.
- Current season: NFL start >= 2026-09-09, NHL >= 2026-09-29, NBA >= 2026-10-20 (preseason excluded). All of these are pulled.
- Then a uniform random sample (seed 1723) from the pooled list of MLB 2026 (2026-03-20 to 10-31), NBA 2025-26 and NHL 2025-26
  (2025-10-01 to 2026-06-30) until 2,800 calls in total (listing calls counted). One candle call per game, 1.2 s apart.
- Candles: one minute, start - 30 min to min(close_time + 1 min, start + 8 h). A missing minute carries the last quote.
- Outcome y: settlement_value_dollars of the pulled market (0.5 on a tie).

## A jump
- At candle close t: |mid(t) - mid(t-k)| >= 0.08 for some k in {1,2,3} minutes, mid = (yes_bid close + yes_ask close) / 2.
- t-k >= start. mid(t-k) and mid(t) both in [0.05, 0.95]. Both quotes two-sided (bid > 0, ask < 1, ask >= bid). t <= close_time.
- If several k qualify, the reference is the one with the largest absolute move (ties: smallest k). Size = that move; direction = its sign.
- First jump is the earliest such t; the next must be >= 10 minutes after the last; at most three a game.

## Trade
- Entry at the quote closing at t + 60 s (never the jump minute). Fade: buy the side the price moved away from at the touch
  (up move: NO at 1 - bid; down move: YES at ask). Follow: the mirror. If that side cannot be bought (price >= 1 or <= 0) or
  t + 60 is past close_time, that jump has no trade on that side (counted and reported).
- Fee: `quant.money.fee(series, q, 100, "taker", "live") / 100`.
- Primary exit: hold to settlement (entry fee only). Secondary: sell at the touch 10 or 30 minutes after entry, paying the exit fee;
  if the market has closed by then, settle.
- Delay check: the same trade entered at t + 120 s.

## Primary test (one)
Fade every jump, all sports pooled, held to settlement, on the JUDGE set: mean net per contract, game-clustered bootstrap, 90% interval.
Follow is reported beside it. FIT = MLB, NBA, NHL games starting before 2026-07-01; JUDGE = every game starting on or after
2026-07-01 (includes all NFL). One look. Smallest detectable effect = (1.645 + 0.842) x clustered standard error (80% power,
one-sided 5%).
**Survives** only if judge net > 0 with the 90% interval above 0, and the entry one minute later is still above 0 net.

## Secondary (family of cells, BH q = 0.10)
One dimension at a time, no cross-products: sport; size (8-12c, 12-20c, 20c+, lower bound inclusive); toward the favourite
(mid(t-k) >= 0.5 for an up move, < 0.5 for a down move) or the underdog; game quarter by elapsed wall clock over a fixed length
(NBA 150 min, NHL 160, NFL 190, MLB 170; last quarter open-ended); spread at the entry quote (<= 1c, 2c, 3c+). Each x {fade, follow}
x {settle, +10 min, +30 min}. A cell is CHOSEN if FIT net > 0 with >= 30 games. Chosen cells are tested once on JUDGE: one-sided
cluster-robust z against net <= 0, BH across the chosen cells with >= 30 judge games. Same survival rule (interval and delay). NFL has no
FIT games, so the NFL sport cell cannot be chosen; it is reported as description only.

## Also reported
- After a jump, the side the price moved to: mean mid at the jump close (p) against how often it wins, pooled and by p bucket (M1).
- For any survivor: seconds from jump to entry (>= 60 by construction), contracts traded in the entry minute, the delay result.

## Not covered
Depth at the touch (candles carry no size), fills, latency inside a minute, game clock and score, markets other than game winner.
A survivor is a candidate for a forward pre-registration (DRAFT only), not evidence for an order.

## Addendum, 12-23: fees (operator, during the pull; before any jump was computed or any settlement joined)

`quant/kalshi_fees.json` is out of date, so the fee line above is replaced. Taker fee for every NBA, NFL, NHL and MLB series is
`0.07 x p x (1-p)` a contract, MLB included (full fee again since 12-14, where the table still says half). No per-order rounding.
This study uses taker fills only, so maker fees do not enter. `money.py` and the table are not edited (block 172.6 owns them).
Nothing else changes.
