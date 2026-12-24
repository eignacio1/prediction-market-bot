# W177.3: the way out of a bet (first look at DESK-EXIT), 2026-12-24

**Answer: HOLD for favourites, underdogs and longshots. No exit rule beat "hold, but bet less" on games it was not chosen on.**
Only the "reason is dead" pull on resting orders ships, and everything is OFF. NBA winners only; challenger, Kelly 0, no order sent.

550 games (2025-10-24 to 2026-06-10), $1 on each side bought an hour before tip, every rule on the same minute path, exits at the
next minute's bid after fees. Rules were chosen on the first 275 games and judged on the last 275 (from 2026-01-20).
Re-run: `score.py <176.3 games dir> <exp_output/EXIT_RULES_W177_3/games>`; all numbers in `results.json`, every table in `TABLE.md`.

## The table (judge half; cents per $1; "worst night" = 1 night in 100 at 15 bets)

| rule | what it does | average | worst night | left early | beats betting less by |
|---|---|---|---|---|---|
| hold | keep to the end | -15.6 | -72.6 | 0% | 0.0 |
| stop 10c | out when 10c against us | -13.2 | -47.4 | 70% | -3.1 |
| stop 19c | the old T4 buffer (ADR-0018) | -16.8 | -60.7 | 52% | -3.7 |
| stop 30c | out when 30c against us | -17.7 | -68.2 | 36% | -3.1 |
| stop half | out at half what we paid | -11.2 | -51.5 | 59% | -0.1 |
| take 70c | sell 3/4 at 70c | -13.9 | -63.6 | 31% | -0.2 |
| take 85c | sell 3/4 at 85c | -13.6 | -67.5 | 42% | +0.9 |
| take 95c | sell 3/4 at 95c | -16.1 | -71.8 | 44% | -0.7 |
| half time | out if behind at the half | -16.2 | -61.1 | 50% | -3.0 |
| half time -15c | out if 15c behind at the half | -16.6 | -69.9 | 21% | -1.6 |

"Beats betting less" compares a rule with holding a smaller stake that has the same worst night. Negative: just bet less.

## By kind of bet

| kind (price paid) | hold: average / worst night | chosen on first half | on the second half | recorded exit |
|---|---|---|---|---|
| favourite (50c+) | +4.7 / -34.2 | half time -15c | 1.5c WORSE than betting less, 90% [-4.9, +1.5] | HOLD |
| underdog (20-49c) | -30.4 / -90.6 | none beat holding | (not tested further) | HOLD |
| longshot (<20c) | -52.3 / -106.3 | stop half | +6.8c, 90% [-8.7, +20.7], 75 bets: cannot be told from zero | HOLD |

**Primary** (the chosen rule map, all kinds): +0.8c per $1 over betting less, 90% [-1.7, +2.9]. Not above zero, so nothing ships.

**What leaving would have cost.** In a fair market each exit just pays half the spread plus a fee. Per $1 bet that is 0.6-2.1c for
favourites, 0.5-4.5c underdogs, up to 7.7c longshots (the "fair-market cost" column in `TABLE.md`). Favourites paid for protection
they could have had free by betting less: stop 10c removed 16c of the worst night and gave up 5.3c of average (3.0 per cent given up),
while a smaller stake got there giving up less.

**Worst night removed per cent of average given up** (the block's ratio; judge half, all kinds): stop 19c 9.9, stop 30c 2.1,
take 95c 1.6, half time 20, half time -15c 2.6. The rules not listed did not give up average against full-size holding on this half,
only because holding itself lost 15.6c there. That is why the primary is measured against betting less.

## Read with care
- The two halves disagree far more than the rules do: underdogs held made +12.9c in the first half and lost -30.4c in the second.
  That swing is luck of the games; a 1-3c rule effect cannot be seen under it.
- **Lead, not a result:** on underdogs, take 85c (+7.3c) and take 70c (+5.5c) looked good on the second half but were worse than
  holding on the first (-4.8c, -10.9c). They were not chosen and are not claimed.
- **Seen early:** a smoke run on 342 cached games printed judge-half numbers before the full run. The SPEC was already committed and
  nothing in it changed afterwards.
- Depth at the bid is unknown; $1 stakes assume we could hit it.

## "The reason is dead" (resting orders only)
`exit_rules.reason_dead`: pull when the middle price has crossed our number, when a player on our team is newly listed out after the
order, or when a player our reason rested on is back. A missing field means hold. Tested on a real 2025-26 Questionable-to-Out change.
A filled bet is never sold for news (H-EDGE-3: the price has it within about a minute).

## The manager (`scripts/run_exit_manager.py`)
One decision per open bet per pass, written to `logs/exit_manager/`. `PM_EXIT_STREAMS` empty and `PM_EXIT_MODE` off by default;
`log` writes only; `on` cancels and closes on the demo host. It holds, and says why, when: the order or position cannot be read, the
kill switch is set, another stream shares the ticker, a close was already sent, or the market is not an NBA winner. The arm-order
stream cannot be named. A dry run over a saved order log gives one decision per open bet (tested).

## Netting on Kalshi (read in the docs, not proven with an order)
Buying the other side of a market you hold nets the two out; only the net position settles. The v2 create-order call takes
`reduce_only` (capped at what you hold, immediate-or-cancel only), which `close_position` sets, so a close cannot open or enlarge a
bet. Not found stated: exactly when the cash from a netted pair comes back. One demo buy-and-close settles that and proves v2 netting.

## Before `log`
An install task for `deploy/cron.exit_manager` (none written), your approval of it by name, box memory green, streams named.
## Before `on`
A week of `log` rows read; one demo buy-and-close (netting, cash, fill on the demo book); 177.1's `reasons` / `who_out` rows carrying
`team`, or the "now out" pull never fires.

## Not verified / limits
- No order was sent; nothing ran on the box; demo books are not real books.
- The half-time rules cannot act in the manager (it has no game clock); moot while every kind is HOLD.
- One close per position: a partly filled close leaves the rest held.
- The decision log grows every pass and nothing trims it.
- NBA props and the NFL leaf, which are what order today, are untested and default to HOLD.

**Vision pillar:** EXECUTION. Manager built OFF (R1: +1 built, 0 running). No pillar measure moved.
