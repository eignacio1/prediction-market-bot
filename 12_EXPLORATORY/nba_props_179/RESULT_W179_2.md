# W179.2 result (partial: stopped at the session usage limit, 2026-12-24)

## Leaks (ONE_PROP.md)
Closed: the `NBAENG` label in `filter_supply` (matchup filters 0 -> 68 per row, depth and PAM now reached); the frozen `nba_props`
candidate takes `filters=None` (picks identical, tested); test from minutes to a placed demo order.
Open: the roster reads no injury report; tonight's minutes are not on the row; the minutes and opponent terms are not wired;
no runtime source for lineups or referees; `make_props_supply` returns None on any exception, silently.

## Filters, judged on 2025-26 (18,409 player-games, 1,265 games; FIT.json frozen first; JUDGE.json)
Log loss, arm minus baseline, four-stat average, game-clustered, 90% interval, Holm over four.

| filter | baseline | mean [90%] | Holm p | earned |
|---|---|---|---|---|
| (a) minutes given who is out | engine | -.01207 [-.01301, -.01113] | <1e-90 | yes, all four stats (points -.031) |
| (b) opponent profile | engine + a | -.00057 [-.00071, -.00043] | 3e-11 | yes, small; not rebounds |
| (c) player type | engine + a | -.00020 [-.00040, -.00001] | .17 | no: hypothesis closed (W179.2 c, parked for R&D) |
| (d) crew | engine + a | +.00001 [-.00004, +.00006] | .73 | no: hypothesis closed (W179.2 d, parked for R&D) |

Minutes error: 4.91 (season mean) -> 4.59. These are against the engine's mean priced by a negative binomial, not against Kalshi.

## Order job
`deploy/cron.props_arm_orders` moved :47 -> :42 (registry and installer key too). NOT verified: that the :39 row job (nice 10, big
lock) finishes by :42. Check its log on the box before installing; if it does not, the order job reads the previous hour's rows.
Install needs Earl by name: `props_arm_orders_install`.

## Not done
Money look on past quotes (no pull made); switch list; games-per-week count; GG-2175 and HYPOTHESIS_DOCTRINE lines; prepush, push, PR,
handoff.
