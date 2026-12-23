# W174.2 result: are player goal and touchdown scorer contracts too cheap? (2026-12-23, EXPLORATORY, Kelly 0)

**No at the price you can buy. There is a gap at the mid only, which is a lead for resting orders.**
Primary (buy YES at the ask, NHL + NFL pooled, held to settlement, after the taker fee): **-1.75c a contract,
90% [-3.13, -0.37]**, 2,016 contracts, 677 games. Contracts paid 19.4%; mid 17.9c; ask 20.1c; spread 4.4c.
Bootstrap [-3.15, -0.34]; without the best 3 games -2.10c [-3.45, -0.75].
This look closes "buy scorer YES at the touch" (EXP-W174.2, parked for R&D). SPEC: `SPEC.md`, committed before any pull.

## Cents a contract [90%, clustered by game]

| Slice | n | paid / mid | YES at ask | YES at mid, no fee | YES bid+1c, maker fee, if filled | NO at bid |
|---|---|---|---|---|---|---|
| **All** | 2016 | 19.4 / 17.9 | **-1.75** [-3.13, -0.37] | +1.48 [+0.10, +2.86] | +2.95 [+1.56, +4.34] | -4.51 [-5.91, -3.12] |
| NHL | 846 | 19.1 / 17.9 | -2.42 [-4.63, -0.20] | +1.21 [-1.00, +3.43] | +3.04 [+0.81, +5.26] | -4.62 |
| NFL | 1170 | 19.6 / 17.9 | -1.27 [-3.03, +0.49] | +1.67 [-0.10, +3.43] | +2.88 [+1.10, +4.66] | -4.44 |
| mid 3-10c | 547 | 8.1 / 6.6 | -0.67 [-2.51, +1.16] | +1.51 [-0.34, +3.36] | +2.57 [+0.69, +4.44] | -3.49 |
| mid 10-20c | 675 | 18.1 / 14.8 | -0.11 [-2.54, +2.33] | **+3.29** [+0.87, +5.72] | +5.01 [+2.58, +7.43] | -6.46 |
| mid 20-40c | 794 | 28.2 / 28.3 | -3.89 [-6.43, -1.35] | -0.09 [-2.63, +2.46] | +1.46 [-1.11, +4.02] | -3.57 |

YES at mid with the taker fee, all: +0.52 [-0.86, +1.90].

| Season slice | n | spread | at ask | at mid |
|---|---|---|---|---|
| NHL 2025-26 | 567 | 6.8c | -2.18 | +2.41 [-0.44, +5.27] |
| NHL October 2026 | 279 | 1.6c | -2.90 | -1.22 [-4.56, +2.13] |
| NFL 2025 | 846 | 4.9c | -1.57 | +1.95 [-0.13, +4.03] |
| NFL 2026 | 324 | 1.0c | -0.47 | +0.92 [-2.42, +4.26] |

The two tight-spread slices, where a mid means most, show the least or none.

## The W173.2 lead
It was 15.5% paid at an 11.2c mid on 139 NHL rungs. On new rows, NHL under 20c still pays about 3c over the mid
(3-10c +3.1, 10-20c +3.0; neither interval clears zero), and nothing at the ask (+0.4, -0.9).

## Why (describe only; many cuts, no correction)
- **Depth players, not stars**, hold the mid gap: depth +3.00c at the mid (-0.22 at ask), stars -0.07c (-3.74 at ask).
  It is an NHL effect (NHL depth +5.61 mid, +1.90 [-1.40, +5.19] ask; NFL depth +0.43 mid).
- **Underdog team** +2.78c at mid (-0.66 ask); favourite +0.63c (-2.56). NHL "favourite" is a season points-share proxy.
- **First quote** in the 30 h window: spread 10.5c, at ask -5.27c; the last quote is far cheaper to buy (-1.75c).
- **Spread 10c or less** (1,867 rows): -1.33c [-2.77, +0.10] at the ask.
- **Did not play:** 49 rows, held apart here and scored at the settled value in the primary, never as a plain miss: 46 settled
  at a fair price, 3 settled 0 (Brady Tkachuk, Dyami Brown, Drew Ogletree; likely match misses or dressed-with-no-snap).
  Paid 11.3 at an 11.7c mid; at ask -5.33c. The 1,967 played rows: -1.66c at the ask, +1.52c at the mid.

## Power and sample
- se 0.84c, so about 2.1c was detectable (80% power), not the 1.5c the block assumed. A 2c gain at the ask is unlikely
  (upper bound -0.37c).
- Planned 3,600 contracts / 1,200 games; got 2,016 / 677. The call cap bound. 2025-26 NHL goal books before February
  were mostly empty (no bid): December and January gave no rows from 172 games pulled, February 6 of 74. So the NHL
  2025-26 sample is in effect March on. NFL is nearly complete (392 games pulled).

## Dollars a night
**None at the price you can buy.** No live book snapshot and no forward test: the SPEC asks for them only if the
primary is above zero. The resting number (+2.95c) assumes every posted bid fills, which it will not; filled orders
are likely the worse ones. Next step if wanted: a forward resting-bid test on NHL depth scorers with real fills.

## Departures, calls, not verified
- W173.2's saved lists were gone (worktree removed). Lists were pulled again and its goal-rung draw reproduced from
  its seed (1732) to exclude its players.
- Team "Special Teams" markets slipped into the NFL player list; filtered and the pull restarted from the candle cache.
  The pull process died once with no error and was resumed; the script was renamed `scorer_pull.py`.
- After the primary look, the did-not-play match was fixed (sweater numbers, first names, nicknames). 20 flags moved;
  no price, settlement or row changed, so the primary is identical. Star / depth shares moved slightly.
- **Calls: 3,600 of 3,600**, 1 s apart, no 429.
- **Not verified:** fills, depth, size at the ask, adverse selection; hourly candles can miss a later quote; the three
  settled-0 did-not-play rows; how much the empty early books bias which games are in.

## Method
M7 (longshot bias), M1 (by price), M4 (one primary). Failure modes checked: a did-not-play scored as a loss (settled
value used); a mid gain nobody can trade (primary at the ask, spread reported); selection by volume, result or the
lead's own rows (seeded draw, W173.2 players out).

LIBRARY: M7 - a mid-price longshot gap can vanish at the ask; report the tight-spread slice beside the pooled mid, and
check early-season books are two-sided before counting games toward power.

## Re-run
`/usr/bin/python3 score.py` (from the committed `rows.csv`); `score.py <NHL_EVENTS dir>` rebuilds from `cache/`.
