# W182.1: where our NBA prop price is wrong, on a season of Kalshi quotes (2025-26)

2026-12-25. Description only, per the operator's add-on: no verdict on our price, nothing built or stopped turns on it.
13,665 quoted player-stats that were played, 1,021 games. Kelly 0, no orders.

**Unit used below ("gain").** Brier score of the over/under chance, times 10,000, per quote. Lower Brier is nearer the
results, so a positive gain is an improvement. Over all quotes Kalshi's middle is **24.1** ahead of our price
(game-clustered 95% interval 7.9 to 39.9).

## 1. Build list (from B, C, D), in order of points gained

No simple fix tried here gained anything that is clear of zero. The two that gained are small.

| # | Build | Measured gain (90% interval) | Status |
|---|---|---|---|
| 1 | Threes mean: add recent tries, shrink hot accuracy harder, cut the star-out boost | +1.2 (-2.5 to +4.7) | Held out. Not clear of zero |
| 2 | Star teammate out: who really takes the minutes and shots | +0.8 (-1.6 to +3.1) | Held out. Not clear of zero. Overlaps 1 |
| 3 | **Playoffs:** rotation minutes and pace. We are 1.8 minutes short and 11% high on rate | not measured | Carries 14.0 of the 24.1. All playoff rows sit in one date block, so no held-out fix was possible |
| 4 | **Points, starters:** the per-minute rate (usage and shot volume tonight) | simple rescale loses 3.6 to 5.0 | Carries 15.8 (points) and 16.8 (starters). Needs new information, not a multiplier |
| 5 | **Assists:** who handles the ball tonight | simple rescale loses 0.9 | Carries 14.0 |
| 6 | **Minutes trend:** falling or rising minutes over the last five | -0.1 to +0.1 | Carries 9.8 (falling) and 5.6 (rising) |
| 7 | **Team consistency:** price the whole roster with each player's chance to play, then check the team sum | scaling to force the sum loses 97 to 122 | See section C. Do not multiply players up to the team number |

"Carries N of the 24.1" is rows in the group times how far Kalshi is ahead inside it. It is the size of the prize if that
group were fully closed, not a measured gain. Groups overlap, so they do not add up.

**Do not build:** a level rescale by stat (-5.4, -8.3 to -2.4), a wider or narrower count distribution (-0.2), or any
"scale the players to the team total" step.

## 2. B: where we are wrong and why

### Minutes against rate

Each miss (actual minus our mean) split into the part from minutes and the part from rate per minute.

| Stat | Share from minutes | Share from rate |
|---|---|---|
| all | 20% | 80% |
| points | 21% | 79% |
| rebounds | 17% | 83% |
| assists | 10% | 90% |
| threes | 6% | 94% |

Knowing the real minutes in advance would gain 207; knowing the real rate, 1,369. Both are hindsight ceilings (the real
rate includes shooting luck), not targets. Kalshi's price sees about 11% of our minutes miss and 3.5% of our rate miss.

### The ten groups that carry the most of the gap

| Group | Quotes | Carries (of 24.1) | Simple fix, held out | Change it points to |
|---|---|---|---|---|
| starters (28+ a game) | 11,400 | 16.8 | -5.0 | starter minutes and rate: foul, blowout, rest |
| points | 4,710 | 15.8 | -3.6 | usage and shot volume tonight |
| assists | 2,856 | 14.0 | -0.9 | ball-handling from tonight's lineup |
| playoffs and play-in | 2,567 | 14.0 | not testable | playoff rotation and pace |
| minutes falling (last five 3+ under season) | 2,005 | 9.8 | +0.1 | weight recent minutes |
| rotation (18 to 28 minutes) | 2,261 | 7.3 | -0.8 | rotation minutes from lineups |
| minutes rising (last five 3+ over season) | 1,636 | 5.6 | -0.1 | weight recent minutes |
| lopsided game expected (10+) | 1,983 | 5.2 | -0.6 | minutes depend on expected margin |
| back-to-back | 1,796 | 3.7 | -0.8 | rest term in minutes |
| rebounds | 3,652 | 3.3 | -0.8 | chances from both teams' shots |

Where we are nearer the results than Kalshi: threes (9.0 in our favour) and quotes with a bid/ask gap of 6c or more (6.2).
All 21 rows with intervals: `causes.csv`.

### How far we sit from Kalshi, and who is nearer

Distance is the root mean square of our price minus Kalshi's middle. "Kalshi ahead" is in gain units; negative means we are nearer.

| Cut | Quotes | Distance | Kalshi ahead (95%) |
|---|---|---|---|
| points | 4,710 | 9.6c | 46 (20 to 72) |
| rebounds | 3,652 | 8.3c | 12 (-14 to 38) |
| assists | 2,856 | 8.8c | 67 (38 to 96) |
| threes | 2,447 | 8.3c | -50 (-84 to -17) |
| expected minutes under 20 | 98 | 11.5c | 243 (43 to 432) |
| 20 to 28 | 2,414 | 9.8c | 76 (33 to 119) |
| 28 to 34 | 7,661 | 8.6c | 24 (4 to 43) |
| 34 and up | 3,492 | 8.6c | -18 (-49 to 11) |
| star teammate out | 1,145 | 9.7c | -5 (-66 to 54) |
| back-to-back | 1,796 | 8.6c | 28 (-18 to 70) |
| playoffs | 2,397 | 9.5c | 82 (39 to 124) |
| regular season | 11,083 | 8.7c | 13 (-4 to 30) |
| bid/ask gap 1-2c | 4,488 | 8.3c | 56 (30 to 81) |
| gap 11c or more | 1,733 | 13.6c | -134 (-204 to -66) |

By month the distance is 17.8c in November 2025 (median Kalshi gap 54c, so its middle is not a price) and 7.6c to 10.0c
after. Full table: `distance.csv`.

### Is the market off anywhere

Over-hit rate minus Kalshi's middle, all quoted rows (`ruler.csv`; many cuts, uncorrected, on the same season).

| Cut | Result minus middle (95%) |
|---|---|
| all | -0.5c (-1.5 to +0.4) |
| middle under .35 | +4.8c (+1.9 to +7.6) |
| middle .55 to .65 | -1.8c (-3.4 to -0.2) |
| middle .65 and up | -2.7c (-5.1 to -0.5) |
| playoffs | -3.3c (-5.4 to -1.2) |

No stat and no role is clear of zero. These are distances from the middle, not from a price you can take: the taker tree
below, which pays the ask and the fee, found nothing to bet.

## 3. C: one game or several

Our players' expected points added by team, against our own team price (`season_table.csv.gz`), 2,338 team games
(`team_games.csv`).

| | Players summed | Summed, scaled to 240 minutes | Team price | Actual |
|---|---|---|---|---|
| mean points | 104.5 | | 116.2 | 115.5 |
| average miss | 19.2 | 12.2 | 9.5 | |

- **3 points or more apart: 87% of team games** (72% even after scaling to 240 minutes; game totals 92%). The team price
  is then nearer the result 73% of the time.
- **Which games:** those where our expected minutes add to 220 or less (1,354 of them; average miss 24.1, short by 23),
  and late season (February 15.5 short, March 17.8, April 24.2; November 7.7). Lopsided games are only a little worse
  (20.5 against 18.8).
- **Why:** players outside the pricing rule (top ten by season minutes, four games) scored 21.4 points a team game. The
  players inside it were given 104.5 and scored 94.1, partly because 0.8 of them a game did not play.
- **So it is several games, not one.** The two errors partly cancel. Multiplying players up to the team number makes the
  player prices far worse (-97). The quoted players already play close to what we expect (0.3 minutes more on average),
  so there is nothing to add to them; the shortfall sits with players we do not price or count wrongly.
- The team table labels every game regular-season, so playoffs could not be cut out of this part.

## 4. D: threes

2,447 quotes. "Did not pass" in Wave 180 was against its own comparison price, not against Kalshi. Against Kalshi, threes
are where we are nearer the results (by 50 gain units).

- **Attempts or makes:** of the squared miss, accuracy 58%, attempts per minute 36%, minutes 6%. Most of the accuracy
  part is one night's shooting and will not be predicted. Expected tries 5.98, real 5.77.
- **For whom:** the split is the same at under 3, 3 to 6 and 6 or more tries. We are nearer than Kalshi in every group.
- **What Kalshi seems to know** (per one standard deviation; explains 10% of Kalshi's implied mean minus ours):

| Fact before the game | Kalshi mean minus ours | Result minus ours | Agree? |
|---|---|---|---|
| recent tries per minute above season | +.051 | +.096 ± .035 | yes |
| raw season accuracy above our shrunk one | -.036 | -.102 ± .028 | yes |
| star teammate out | -.059 | -.126 ± .029 | yes |
| opponent allows many threes | -.039 | -.001 ± .034 | no |
| recent minutes above season | -.029 | -.034 ± .035 | unclear |

## 5. The weight and the blend (description only)

**Read this first.** The headline weight comes mostly from quotes where the gap between bid and ask is 7c or more, where
the middle is not a price anyone can get. **This cut was added after the first look.**

| Quotes | Weight on (ours minus middle), 95% | Blend minus middle, log loss |
|---|---|---|
| all (13,667) | .36 (.24 to .49) | -.0015 (-.0028 to -.0002) |
| gap 4c or less (7,826) | .13 (-.04 to .31) | -.0000 (-.0008 to +.0007) |
| gap 7c or more (3,509) | .70 (.49 to .91) | -.0089 (-.0145 to -.0035) |

In plain words: on all quotes our price carries about a third of its disagreement into results. On tight quotes it may
carry nothing, or up to about a third; this season cannot tell.

- By stat, all quotes (Holm p): points .32 (.003), rebounds .32 (.023), assists -.08 (.52), threes .98 (under .001).
  Gap 4c or less: points .05, rebounds .28, assists -.19, threes .56 (.11 to 1.00). Threes alone stays clear of zero.
- Without the 127 games 179.2 read: .32 (.18 to .45). Those games alone: .69. Regular season .42; playoffs .15 (-.13 to .45).
- Kalshi's middle at 60 minutes: .29. At 30 minutes: .25 (our price still the four-hour one).
- Log loss: middle .67154, blend .67005, ours alone .67684. A logging weight of .34 is in `RESULT.json`; nothing was wired.

## 6. The tree and a resting price

- **Tree (taker at 60 minutes, ask plus fee): 0 leaves armed in all six blocks, with or without our price. 0 bets,** so
  there is no net and no upper limit to report. Of 346 leaves with 20+ games, none armed on all rows. Always over -5.5c a
  bet, always under -4.6c.
- **Shuffle check** (results permuted within date, stat and price tier): 20 of 20 runs armed nothing.
- **Plant check** (+3c planted in 3,277 real quotes): found in 50 of 50 seeds, about 187 bets at 7.3c net. The method can
  find a pattern of that size. This hypothesis is closed (W182.1, parked for R&D).
- **Resting bid one cent inside** (4 hours out, gap 2c+, filled only if traded through within an hour): 23,020 orders,
  19% filled, +1.6c a fill (0.2 to 3.1) across 862 games. Under +2.4c on a 33% fill rate; over -3.0c (-6.6 to +0.8) on 6%.
  Unfilled orders would have earned 3.9c, so the fills are the worse ones. Queue place is unknown. Not pre-registered.

## 7. What was pulled and checked

- 1,322 games pulled, 1,095 with prop markets, 17,119 markets, 16,844 rows priced. Two-sided quote at 4 h 14,169, at 60
  min 15,199, at 30 min 15,314. Settled at a fraction (never played) 664. Settlement disagrees with the box score 3.
- Strike distance from 50c: median 7.5c, 90th percentile 21c.
- Lead number re-measured before building: 127 games, 1,464 quotes, our price .1003 from the middle (RMS).
- Our prices match Wave 180's own rows on 18,409 player-games (largest mean difference 1e-14).
- v2 does not use the engine's tie-split draws (GG-2083).

## 8. Not verified, and limits

- **The served-code check (50 prices) was not re-run.** It rests on Wave 180's `PARITY.json` (91% of means within .01).
  Live code also gives no price before a report or lineup exists.
- v2 was fitted on 2023-24 and 2024-25, but its chance-to-play rates come from 2025-26.
- Players outside the roster rule have no price (275 quotes), and they are why team sums fall short.
- Quotes of 7c or wider are a quarter of the sample; their middles are not fills.
- The by-spread cut and every group in sections B, C and D are looks at one season, not corrected for how many were made.
- One playoff, all in one date block.
- The pull overran the block: about 25,900 calls against 16,000 planned, about 2.5 hours.

## Files

`quotes.json.gz` (1.2 MB, read with `build.read()`; columns in `README.md`), `causes.csv`, `distance.csv`, `ruler.csv`,
`team_games.csv`, `leaves.csv`, `GAPS.json`, `RESULT.json`, `SPEC.md`.
