# W177.4: paper stake sized by evidence

**Last reviewed:** 2026-12-24. EXPLORATORY. Paper only: no order changed, Kelly 0, nothing on the box, `PM_PAPER_STAKE` default OFF.

## The rule in three sentences
A routed pick with no positive result on unseen games gets the $1 floor, and an unrouted one gets nothing.
A leaf that was positive on unseen games (or passed a forward look) is sized by a fraction of Kelly on its edge shrunk toward zero, smaller the less certain it is; five times the floor or more needs the forward pass plus two agreeing reasons and none against.
One game may lose at most $5 and one night $100 in the worst 1% of cases, on a $1,000 paper bankroll.

## Verdict
**The declared pass rule passed, and it is a hollow pass.** The rule beats flat only because flat $1 on every routed contract stakes about $38,000 a season on $1,000 and goes broke in 92% to 99% of seasons.
**The rule itself lost money in every world, including +4c (-$125 a season).** It never lost half the bankroll. Do not read PASS as "sizing by evidence makes money".

Why it loses in +4c, from the diagnostic books (not part of the pass rule):

| +4c world, mean P&L per season | $ |
|---|---|
| flat $1 through the same game and night limits | -187 |
| **the rule** | **-125** |
| the rule with 4x the history | -74 |
| the rule told the true edges (floor kept) | -62 |
| the rule with the $1 floor removed | **+175** |
| half Kelly / plain Kelly | +1,314 / +4,772 |

- **The floor is the loss.** About 82% of bets are still unproven and pay $1 each plus fees. Without the floor the rule makes +$175 (+$12 at +2c). `nofloor` was added after the first smoke slate, so it is a diagnostic, not a tested rule.
- **The evidence is too weak by this much:** sizing by evidence adds $62 over flat under the same limits at +4c ($14 at +2c). Knowing the true edges would add $125 ($73 at +2c). Four times the history recovers most of that gap.
- **Plain and half Kelly** make far more when the leaves are right and are ruin-like when they are not: in the fair world they lose half the bankroll in 95% and 68% of seasons, and in the wrong-leaves world 98% and 68%.
- **Not changed after the run.** Whether unproven picks should carry $1 on paper is a choice about what measuring costs. It would need its own pre-registered run.

## World table
2,000 seasons per world. Full table with diagnostics: `WORLDS.md`.

| world | rule | mean P&L $ | median worst drawdown | P(lose half) |
|---|---|---|---|---|
| fair | flat / plain / half / rule | -2510 / -782 / -538 / -235 | 246% / 88% / 62% / 24% | 100% / 95% / 68% / 0% |
| +2c | flat / plain / half / rule | -2240 / +209 / +92 / -189 | 212% / 40% / 21% / 20% | 100% / 23% / 5% / 0% |
| +4c | flat / plain / half / rule | -1995 / +4772 / +1314 / -125 | 193% / 18% / 9% / 15% | 100% / 2% / 0% / 0% |
| wrong leaves | flat / plain / half / rule | -2507 / -797 / -554 / -241 | 247% / 83% / 57% / 25% | 100% / 98% / 68% / 0% |

Flat drawdown over 100% means the season lost more than the whole $1,000.

## Real history (NBA 2025-26, each month sized from earlier months only)
The block expected near zero. It came out near flat instead, because of the floor.

| | contracts | staked $ | P&L $ | per $ staked |
|---|---|---|---|---|
| flat | 7,100 | 7,100 | -450 | -6.3c |
| rule, after limits | 7,100 (4,656 measuring, 2,444 unseen) | 6,936 | -403 | -5.8c |

October stakes nothing (no earlier games). JUDGED cannot occur: no forward look covers these games. Month table: `HISTORY.md`.

## Best leaf today
`NFL|NFL_SPREAD|T3|4|down`, RIDE, **JUDGED**: +7.5c on 39 forward games (90% interval +4.5c to +10.4c). After shrinking: +0.95c, sd 1.87c, at cost 0.878. **Paper size $4** (a larger ticket is not qualified). Its decay-watch status was not checked.
Forward-look steps by sport: NBA 20 measuring / 13 unseen; NFL 1 judged / 18 unseen / 25 measuring; NHL 5 unseen / 25 measuring. Several unseen leaves have means near +0.1c.

## Larger ticket
`LARGER_TICKET.md`. $5 needs all of: JUDGED, math that asks for $5, two agreeing reasons none against, room on the night. $10 is impossible under the $5 game limit. No pick qualifies today.
For a +900 pick that truly wins 12% of the time, $5 tickets hit a 1-in-20 losing run worth about a fifth of the bankroll over 100 bets.

## Row fields and reader
- With `PM_PAPER_STAKE` on, `row_decision` adds `paper_stake_usd`, `paper_stake_why`, `paper_evidence_step`, `paper_side`, `paper_price_yes`. A failure writes `paper_stake_error` and leaves the order alone.
- The fields are the size **before** limits. `read_book.py --day YYYY-MM-DD` applies the game and night limits in one pass and prints the paper book beside the flat one.
- Placed orders are identical with the switch on or off (`tests/test_paper_stake.py`).

## For the joined run at landing
`saved_slate.csv`: 2026-03-25, 99 contracts, each with a step, a size and a reason, before and after limits. The reader on the same night: 55 routed contracts, flat $55, paper $52 (the game limit cut 18).

## Not verified
- Prices are the touch plus fee, not fills.
- The reader ran on a log built from the saved slate, not on a real box log.
- Fields land on arm-order log rows (skips included), **not** on shadow ledger rows.
- `reasons` comes from W177.2 and is not on this branch, so the larger-ticket path ran only in tests. The count of two is a draft.
- NBA history leaf ids differ from the serving ids, so every routed row on the saved slate reads MEASURING. Props have no leaf id and read MEASURING.
- The rule reads the published forward looks at run time; they likely include games on or after 2026-11-01. No constant here was fitted on them.
- The simulated nights were not checked against real demo volume.
- `conviction.Trust` is not used: these rows carry no engine probability or settled history. `arm_sizing.py` is unchanged.

## To run
Nothing. The switch stays OFF and no box key is needed.
