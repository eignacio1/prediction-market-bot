# W185.3: does waiting pay in football props, hockey props, and NBA totals and team totals

## Answer

- **No kind passed.** 184.3's rule, unchanged, on 10 kinds x 2 sides (Holm over all 20): 13 `fail`, 7 `short`, 0 `pass`.
- **The closest two are NFL:** receptions unders +2.08c an order (90% lower bound +0.78c, corrected p 0.41; 145 games, 169 needed) and
  passing-yards overs +2.67c (lower bound +0.63c, corrected p 0.94; 194 games, 572 needed). Neither survives the correction.
- **This does not show waiting is only an NBA prop habit.** Seven kinds could not have shown a 2c effect.
- **Nothing changes what the bot does.** The resting arm reads only rows that passed; none of these did.
- One season, 2025-26. No game from 2026-11-01 on. No order of any kind, $0.

## What exists (step 1)

| Series | Games | First to last | Markets | With one-minute prices | Two-sided 240 min before | Median spread there | Median contracts 240 to 30 min |
|---|---|---|---|---|---|---|---|
| KXNFLRECYDS | 204 | 2025-10-06 to 2026-02-08 | 2,002 | 1,971 | 1,666 | 7c | 15 |
| KXNFLRSHYDS | 199 | 2025-10-06 to 2026-02-08 | 883 | 880 | 824 | 7c | 101 |
| KXNFLPASSYDS | 202 | 2025-10-06 to 2026-02-08 | 375 | 371 | 358 | 6c | 190 |
| KXNFLREC | 161 | 2025-10-27 to 2026-02-08 | 1,575 | 1,554 | 1,028 | 6c | 0 |
| KXNFLANYTD | 236 | 2025-09-25 to 2026-02-08 | 3,597 | 3,552 | 3,451 | 4c | 869 |
| KXNHLPTS | 788 | 2025-11-24 to 2026-06-14 | 4,686 | 4,358 | 1,336 | 7c | 0 |
| KXNHLGOAL | 807 | 2025-11-21 to 2026-06-14 | 4,841 | 4,811 | 854 | 7c | 0 |
| KXNHLAST | 792 | 2025-11-24 to 2026-06-14 | 4,707 | 4,346 | 1,332 | 7c | 0 |
| KXNBATOTAL | 1,272 | 2025-10-27 to 2026-06-13 | 1,272 | 1,269 | 1,240 | 2c | 1,046 |
| KXNBATEAMTOTAL | 529 | 2026-02-09 to 2026-06-13 | 1,054 | 994 | 829 | 11c | 0 |

No series is empty, so none is dropped. Games and markets are what was pulled (NFL and NBA totals: every listed game; NHL: a random
sample with 6 players a series). 24,992 markets.

**Settlement check (before scoring):** 200 markets a sport, box score against strike. NFL 194 of 194 agree (6 with no box row, none
paid yes), NHL 198 of 198 (2), NBA 200 of 200. Some markets paid a part (NFL 129 of 8,432, NHL 260 of 14,234); they are scored at what
was paid.

## The judged table (per order sent, worst place in line)

Games = games with an order (two-sided book, spread 2c or more). Lower bound = one-sided 90%. "Need" = games to show +2c at 80% power.

| Kind | Side | Orders | Games | Fill worst / best | Worth [lower] | Error | Best | At the ask | Halves | p (Holm) | Need | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| NFL anytime TD | under | 2,725 | 234 | 80% / 88% | +0.37c [-0.43] | 0.65 | +0.50 | -5.59 | +0.18 / +0.56 | 1.00 | 113 | fail |
| NFL anytime TD | over | 2,725 | 234 | 19% / 28% | -0.11c [-0.55] | 0.36 | -0.06 | -3.16 | -0.26 / +0.05 | 1.00 | 35 | fail |
| NFL receiving yards | under | 1,597 | 196 | 52% / 58% | +1.38c [+0.26] | 0.87 | +1.89 | -12.47 | +0.48 / +2.36 | 1.00 | 167 | fail |
| NFL receiving yards | over | 1,597 | 196 | 10% / 13% | +0.30c [-0.15] | 0.38 | +0.38 | -8.46 | +0.28 / +0.33 | 1.00 | 32 | fail |
| NFL receptions | under | 995 | 145 | 41% / 47% | +2.08c [+0.78] | 1.02 | +2.17 | -6.48 | +1.73 / +2.43 | 0.41 | 169 | short |
| NFL receptions | over | 995 | 145 | 14% / 16% | -0.92c [-1.66] | 0.59 | -0.73 | -10.81 | -0.53 / -1.31 | 1.00 | 57 | fail |
| NFL rushing yards | under | 760 | 193 | 61% / 66% | +1.14c [-0.37] | 1.20 | +0.76 | -12.68 | +3.10 / -0.53 | 1.00 | 316 | short |
| NFL rushing yards | over | 760 | 193 | 16% / 20% | -0.16c [-0.91] | 0.58 | +0.13 | -5.92 | -0.68 / +0.28 | 1.00 | 73 | fail |
| NFL passing yards | under | 334 | 194 | 65% / 74% | -1.40c [-4.30] | 2.27 | -0.87 | -8.51 | -4.16 / +1.53 | 1.00 | 1,122 | short |
| NFL passing yards | over | 334 | 194 | 31% / 38% | +2.67c [+0.63] | 1.62 | +2.84 | -4.48 | +2.24 / +3.12 | 0.94 | 572 | short |
| NHL points | under | 1,291 | 248 | 30% / 38% | +0.96c [-0.13] | 0.86 | +1.07 | -5.00 | +0.20 / +1.78 | 1.00 | 206 | fail |
| NHL points | over | 1,291 | 248 | 4% / 7% | -0.22c [-0.59] | 0.30 | -0.40 | -7.23 | +0.08 / -0.55 | 1.00 | 25 | fail |
| NHL goals | under | 784 | 255 | 51% / 59% | +0.35c [-0.99] | 1.04 | +0.60 | -6.20 | +0.53 / +0.22 | 1.00 | 313 | short |
| NHL goals | over | 784 | 255 | 5% / 9% | +0.18c [-0.27] | 0.36 | +0.19 | -6.52 | +0.10 / +0.24 | 1.00 | 37 | fail |
| NHL assists | under | 1,318 | 245 | 16% / 21% | -0.10c [-0.76] | 0.53 | -0.06 | -4.63 | +1.16 / -1.44 | 1.00 | 79 | fail |
| NHL assists | over | 1,318 | 245 | 2% / 3% | -0.25c [-0.45] | 0.16 | -0.60 | -7.66 | -0.33 / -0.16 | 1.00 | 8 | fail |
| NBA game total | under | 816 | 816 | 73% / 81% | -0.80c [-2.59] | 1.44 | -0.55 | -2.74 | +1.25 / -2.89 | 1.00 | 1,905 | short |
| NBA game total | over | 816 | 816 | 63% / 73% | -0.33c [-2.07] | 1.34 | -0.48 | -4.36 | -0.93 / +0.28 | 1.00 | 1,659 | short |
| NBA team total | under | 808 | 456 | 23% / 26% | +0.95c [-0.07] | 0.78 | +0.91 | -13.29 | +0.07 / +1.98 | 1.00 | 317 | fail |
| NBA team total | over | 808 | 456 | 10% / 12% | +0.37c [-0.27] | 0.49 | +0.08 | -11.70 | +0.68 / +0.00 | 1.00 | 126 | fail |

**Power was lower than stated before scoring.** SPEC's table counted games listed. An order needs a two-sided book 240 minutes before the
start, and in hockey only about a third of the sampled games had one (245-255 of about 800). Only the one declared setting was run.
Price ranges and the 100-contract variant are in `RESULT.json`; none is judged.

## Is it the overs? (the side at the strike tested; descriptive, not corrected for the number of kinds)

| Kind | Markets | Middle price | Over hit | Hit minus middle [80% interval] |
|---|---|---|---|---|
| NFL rushing yards | 760 | 43.3% | 46.8% | +3.5 [+1.4, +5.4] |
| NFL receiving yards | 1,597 | 40.5% | 42.7% | +2.2 [+0.6, +3.8] |
| NFL anytime TD | 2,725 | 21.8% | 23.2% | +1.3 [+0.4, +2.3] |
| NFL passing yards | 334 | 49.5% | 51.5% | +2.0 [-1.3, +5.6] |
| NFL receptions | 995 | 54.3% | 52.2% | -2.1 [-4.0, -0.3] |
| NHL points / goals / assists | 1,291 / 784 / 1,318 | 53.2 / 21.6 / 38.9% | 52.1 / 21.6 / 37.4% | -1.1 / -0.0 / -1.4, all inside noise |
| NBA game total / team total | 816 / 808 | 45.3 / 43.1% | 44.5 / 43.9% | -0.8 / +0.9, inside noise |

The interval level is the one `resting.ci` uses by default (80% two-sided), not 95%.

- **Football:** the overs were **not** overpriced at the middle here. Yards and touchdowns hit more often than the price; receptions is the
  one that hit less, and it is the kind whose unders came closest.
- **Hockey:** no kind is clearly away from its price.
- **NBA totals:** no lean either way.
- Buying at the ask lost on every side of every kind, mostly the spread.

## One game each (`slate.py`, in-sample, illustration only)

With `PM_RESTING_ARM=on` and these rows loaded:

| Game | Markets quoted 240 min before | Before | After |
|---|---|---|---|
| NFL 2026-02-08 SEA at NE | 56 | no rest | no rest (0 of 56) |
| NHL 2026-06-14 CAR at VGK | 17 | no rest | no rest (0 of 17) |

Example: `KXNFLRECYDS-26FEB08SEANE-SEAABARNER88-30`, book 42 / 45. No rest answer before or after.

## Decisions

| Cell (T2) | REST answer |
|---|---|
| NFL anytime TD | none: both sides fail |
| NFL receiving yards | none: both sides fail |
| NFL receptions | none yet: under short (145 games, 169 needed), over fails |
| NFL rushing yards | none yet: under short (193, 316), over fails |
| NBA game total | none yet: both sides short (816; 1,905 under, 1,659 over) |
| NBA team total | none: both sides fail (only since February) |
| NHL points, goals, assists | lesson rows only, no pass |

Outside the named cells, NFL passing yards is short both sides (194; 1,122 under, 572 over).

## Into the choice

`lessons/resting_other.jsonl`: 76 rows (20 judged kinds and sides, and price ranges with 2 games or more), 184.3's format plus `verdict`,
all `passed: false`. No borrowed `*` row. Rebuild: `python3.11 12_EXPLORATORY/resting_everywhere_185/lessons.py > src/prediction_market_bot/decision_trees/lessons/resting_other.jsonl`.

## Not verified

- One season, already read. One strike a player, team or game.
- No depth, queue or direction data. A real bid can move the price.
- No 2026-27 game, no live or demo order.
- Settlement agreement is a 200-a-sport draw, not every market.
- `check.py` compares who Kalshi's market names with the box row by name; markets with no matched player were never pulled.

## OPEN FOR THE WINDOW

- Receptions unders is 24 games short. Reading more games of this season would need its own pre-registered look; nothing here reads them.
- 184.3's open item stands: nothing calls `with_rest` yet (`board_draws/challenger.py`).

## Method

M3, M4, M9, M10. Expert sheet and the declared test committed before any code (`SPEC.md`); power by kind committed before any score.
Failure modes checked: touch counted as fill (worst place needs a print through), strike or settlement numbering (600-market check),
rule re-tuned per sport (one setting run), many kinds tried (Holm over 20), one half carrying a result (halves), maker fee on the series that
charge one (`money.fee_rate` at game day; no UNLISTED series in the pull log).

Reproduce: `pull.py`, `check.py`, `score.py <raw>`; inputs sha256 `fd756649f99981fa310f85c8966e8cd0994b9a7a82854342c0ad99ce40f2c811`,
seed 20261228.

LIBRARY: M4 - state power from the games that have a quote at the decision minute, not from games listed (hockey props: about a third).
