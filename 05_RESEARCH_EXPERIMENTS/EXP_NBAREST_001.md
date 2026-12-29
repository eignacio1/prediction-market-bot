# EXP-NBAREST-001: a resting NO on NBA points and threes, placed the afternoon of the game

**Pre-registered 2026-12-28 (W185.1), before any row exists.** Registry line: H-REST-PROP-1. Spec: `12_EXPLORATORY/resting_forward_185/SPEC.md`.
Shadow only: no order of any kind is sent, demo included. Kelly 0. $0.

## The claim
A NO offer resting one cent inside on an NBA points or threes prop, from the afternoon of the game until 30 minutes before tip, is worth more than
zero **per order sent** (an order that never fills is worth 0).

## The rule. Nothing is left open
| | |
|---|---|
| Kinds judged | player points and player threes, the **under** (NO) side |
| When | once, on the server's hourly props run at :39 that falls **at least 4 h and less than 5 h before the game's scheduled tip** (the run's minute is its hour's :39). If that run does not happen, that game has no order: nothing is filled in later |
| Which strike | one per player and stat: the listed strike nearest the player's average over earlier games **this season** (3 or more games played; games not played are left out; a tie takes the lower strike). Chosen before the book is read; if that strike fails the book test there is no order, and no other strike is tried |
| Book test | yes bid and yes ask both present, 0 < bid < ask < 1, ask − bid at least $0.02 |
| Price | buy NO at `1 − yes_ask + 0.01` |
| Pull | 30 minutes before the scheduled tip recorded on the order. If the game moves earlier, 30 minutes before the real tip |
| How many | one order per player, stat and game. A second run, or a re-run, never declares a second |
| Size | one contract; worth is in dollars per contract sent. Kelly 0 |
| What it reads | the book, the schedule and the season's box scores. **It reads no lesson file and no model**: `rest_worth` lessons may be re-written nightly (185.5) without changing this rule. Our engine's probability is saved on the row and not used |

The row is written to `exp_output/PREGAME_SHADOW_NBAREST/orders.jsonl` before the game, append only. **A row that was not written before tip cannot be
scored.** `rule_version` on the row is a hash of the numbers above; a change to any of them is a new experiment.

## What counts
- **A fill** is a real trade printed strictly **through** our price (a yes price strictly above `1 − our NO price`) after the order was placed and before
  it was pulled, read from Kalshi's one-minute trade candles the morning after. A touch is reported beside it and never judged.
- **Worth of an order** = filled ? `(1 − yes settlement) − price − maker fee` : 0. The maker fee on these series is $0.00 today and is read from
  `quant.money.fee_rate` at the fill, so a change is charged.
- **Settlement is Kalshi's own result**, including the fractional ("scalar") value it pays when a player does not play. Each night the scorer checks it
  against the box score and reports mismatches; a mismatch is investigated, Kalshi's value is still what is scored.
- **Late scratch:** the order stands, as it would unless we pulled it. If it filled it settles at Kalshi's value; if it did not it is 0. The same orders
  are also reported "as if pulled at the first injury-report change after placement": reported, never judged.
- **Postponed or cancelled game:** its orders are void and are not counted.
- A settlement not yet available is left blank and filled on a later run, never inferred.

## The judged test
- Unit: the game night. Statistic: mean worth per order sent, points and threes **pooled**, standard error clustered by night
  (`12_EXPLORATORY/resting_forward_185/power.py`, `summary`).
- **Judged number: 92 game nights** (the first 92 game dates that have a declared, scoreable order). One look there.
- **Pass:** mean − 1.2816 × se > 0 (one-sided 10%). **Not passed:** anything else; the hypothesis is closed, parked for R&D.
- **One early stop, for harm only,** at 46 nights: stop if mean + 1.645 × se < 0. There is no early stop for success, and no other look is a verdict
  (the nightly figures are a record, not a test).
- Cells: points and threes are each reported with their own mean and se. A cell becomes a **candidate** for first orders only if the pooled test passes
  and that cell's own mean is above zero. A pass places no order: orders need the operator's approval.

## Power, recomputed by night at the real minute (2025-26, seen data)
`power.py`: the strike population of `nba_props_tree_182`, placed at the last :39 at or before tip − 4 h.

| | orders | nights | a night | filled | mean per order | se by night | nights for 80% at this size | at half |
|---|---|---|---|---|---|---|---|---|
| points | 3,540 | 180 | 19.7 | 74% | +1.94c | 0.78c | 132 | 525 |
| threes | 1,863 | 169 | 11.0 | 63% | +1.77c | 0.83c | 170 | 677 |
| **pooled (judged)** | 5,403 | 181 | 29.9 | 70% | **+1.88c** | 0.63c | **92** | 367 |

At 92 nights the chance of a pass is 0.80 if the true worth is +1.88c, 0.62 at three quarters of it, 0.41 at half. **The effect size was picked on this
data, so plan on less.** The schedule has 94 regular-season game dates from 2027-01-01 to 2027-04-11: starting on 1 January the 92nd night is about
2027-04-08; every night the install is later pushes the last nights into the playoffs, which count.

## Most likely outcome, in plain words
The average will be above zero but smaller than last season's, and 92 nights will not be enough to tell it from zero: **not passed, parked.** Only about
half of nights made money last season even with the average positive.

## Tried and not judged
Rebounds and assists (declared and scored by the same rule, reported only). The "pulled at the first injury-report change" variant. Touch fills.
Seen-data reads of this season by W182.1, W184.3 and the window are why only games after this file can confirm.

## Amendments
None.
