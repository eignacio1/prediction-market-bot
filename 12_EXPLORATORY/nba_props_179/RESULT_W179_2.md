# W179.2 result (2026-12-24)

## Leaks (ONE_PROP.md)
Closed: the `NBAENG` label in `filter_supply` (matchup filters 0 -> 68 per row, depth and PAM now reached); the frozen `nba_props`
candidate takes `filters=None` (picks identical, tested); test from minutes to a placed demo order.
Also closed: tonight's expected minutes now go on each NBA prop row (`nba_engine/prop_minutes.py`, `tonight.exp_min`, the judged
rule, no report = `tonight.error`, never "nobody out"); switch `PM_PROPS_TONIGHT`, default OFF, logged only.
Open: the engine's own price still uses season minutes (changing it would change EXP-047 / EXP-NBAPROPS-002 probabilities: a dated
call, not made here); the opponent term is not wired because the box's store has no field-goal attempts or shot locations for
2026-27 (source: ESPN or NBA shot data); no runtime referee source (and the crew did not earn); `make_props_supply` returns None
on any exception, silently. The matchup already on a row is the context's `opp_defence` (`PM_PROPS_CONTEXT`).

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
`deploy/cron.props_arm_orders` moved :47 -> :42 (registry and installer key too). From `nba_schedule_2026_27.json`, games from
12-25, T3 window 0.25-1.0 h: at :47, 561 of 778 games miss T3 (every on-the-hour tip); at :42, 0 miss. Over the 15.3 weeks left
that is about **37 games a week saved**. The refusal of orders after tip is covered by the end-to-end test.
NOT verified: that the :39 row job (nice 10) finishes by :42. Read its log before installing; if it does not, the order job reads
the previous hour's rows. Install needs Earl by name: `props_arm_orders_install`.

## Switch list (the window, in this order)
| # | turn on | how | proof it worked |
|---|---|---|---|
| 1 | merge this PR | window merges on green | box HEAD contains it |
| 2 | read the :39 job's run time | a box log read | it ends before :42 |
| 3 | :42 cron | `props_arm_orders_install`, Earl's approval by that name | `props_arm_orders_counts_read`: orders placed for an on-the-hour tip, `no_props_candidate` 0 on new rows |
| 4 | `PM_PROPS_CONTEXT=on` | line in `deploy/demo_fill.env` | NBA prop rows carry `context` (player type, role, opponent, who is out) |
| 5 | `PM_PROPS_TONIGHT=on` | same file | rows carry `tonight.exp_min`; count `tonight.error` (e.g. `no_injury_report`; the box fetching the report is NOT verified) |

No arm reads `context` or `tonight`. No filter decides anything yet: (a) and (b) earned as price terms, so a tree split or an engine
change on them is the next dated step.

## Money on past quotes
2025-26, 127 games with markets (of 130 seeded), 1,464 two-sided quotes about an hour before tip, 2,275 public calls
(`money.py`, `MONEY.json`, `quotes.json.gz`). The side each price preferred, after the taker fee, net per bet, 90% interval:

| price | bets | net per bet | smallest effect this could see |
|---|---|---|---|
| engine (B0) | 965 | -2.1c [-4.6, +0.4] | 4.2c |
| + minutes (a) | 868 | -2.5c [-5.1, +0.2] | 4.5c |
| + minutes + opponent (b) | 834 | -1.6c [-4.4, +1.1] | 4.7c |

Per quote, (a) minus engine -0.1c [-1.5, +1.4]; (b) minus (a) +0.5c [-0.1, +1.2]. The better log score did not show up as money
here: hypothesis closed (W179.2 money look, parked for R&D). The look was stated able to see about 3.4c; the realised figure is
wider (4.2-4.7c), so an effect of a few cents is not ruled out. This is a taker price at one time, not a demo fill.
