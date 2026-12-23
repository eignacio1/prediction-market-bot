# W174.2 SPEC: are player scorer contracts too cheap? (EXPLORATORY look-back, challenger only, Kelly 0)

## Expert sheet
1. Discipline: player-prop pricing / behavioural market efficiency (M7), calibration by price (M1), one primary test (M4).
2. Terms: touch = pay the ask; mid = (bid+ask)/2; DNP = player who never played, settled by the market's rule (a fair price, not a miss).
3. Method: realised net per contract to settlement after fee, clustered by game. Rejected: calibration gap at the mid as the verdict (cannot be bought).
4. Evidence: the pooled YES mean, 90% game-clustered interval above zero at the touch, one look. Everything else is description.
5. Reference class: favourite-longshot bias (longshots OVERpriced: Burgi, Deng & Whelan on Kalshi, takers lose most on longshots,
   https://www.ifo.de/en/cesifo/publications/2026/working-paper/makers-and-takers-economics-kalshi-prediction-market). The lead runs the other way, so the prior is low. 12-23 search: nothing prop-specific or better found.
6. Failure modes here: (a) DNP scored as a loss; (b) a mid gain from wide books nobody would trade; (c) drawing players by volume or result, or reusing the lead's rows.
7. Have: Kalshi lists, hourly candles, settled values, official starts, who played. Lack: depth history, fills. Proxy: resting bid scored "if filled" (an upper bound).

## Fixed before any pull
- **Contracts:** anytime scorer only (the 1+ rung): KXNHLGOAL 1+, KXNFLANYTD players, KXNFLTD 1+. No team, defence or no-scorer markets.
- **Games:** starts before 2026-11-01 UTC. NHL: store games (regular + playoffs) with a listed event. NFL: 2025 season (ANYTD) and 2026 to 10-31 (TD).
  Start = NHL_EVENTS `start_time_utc`; nflverse gameday + gametime (US/Eastern). No start = dropped and counted.
- **Order:** within sport, games shuffled per month (seed 1742) and taken round-robin over months; sports alternate NHL, NFL.
- **Players:** each event's markets sorted by ticker, shuffled with seed `1742:<event>`, probed one at a time until 3 are quoted with mid in 3-40c
  (at most 12 probes). Volume and result are never read for selection.
- **Exclusion:** both goal-rung players W173.2 would draw for each 2025-26 NHL game (its seeded `pick`, reproduced; its saved lists are gone,
  so lists are pulled again). All their rows in that game are out. October 2026 NHL was not scored by W173.2; W164.4 read its mid calibration.
- **Quote:** the last two-sided hourly candle ending in [start - 65 min, start - 5 min] (bid >= 1c, ask <= 99c). No spread cap.
- **Calls:** 3,600 in all, 1.0 s apart; on 429 wait 5 s and double the gap for a minute. Raw stays in `cache/` (not in git).
- **Fee:** `quant/money.py fee_rate`, today's table (a forward question), taker at the ask, maker for the resting bid.
- **Settlement:** `settlement_value_dollars`; no value = dropped and counted.
- **PRIMARY (one):** buy YES at the touch, NHL and NFL pooled, all rows at settled value. `variance.clustered_mean`, 90%; bootstrap as a check.
- **Described after, no verdict:** by sport; price (mid 3-10, 10-20, 20-40c); price paid (touch, mid without and with taker fee, bid + 1c capped
  at ask - 1c, never below the bid); buy NO at the touch; DNP rows apart and the primary without them; spread <= 10c; NHL by season;
  stars vs depth (share of team games scored in before this game); favourite vs underdog team; first quote in the 30 h window vs last.
- **If the primary's interval is above zero:** one live book snapshot, dollars a night, a DRAFT forward test. Positive at the mid only: a lead for resting orders.
