# W181.4 — Compound splits (2026-12-25)

**Answer: nothing here to build branches on.** NFL passed the declared rule by a hair and fails the checks around it. NBA could not be judged: its shuffled-facts check found "something" in 7 of 20 runs. The module ships OFF. No bet was tested.

The block's lead number (power_compound.py: scored on the stat, a known-shape 1c effect is found 64% NFL to 94% NBA of the time) reproduced.

## Rows (price = our newest player price; path: the tables build.py writes)
| Sport | Fit / choose / judge | Judge rows (player x stat) | Player games | Games |
|---|---|---|---|---|
| NBA | 2023-24 / 2024-25 / 2025-26 | 73,636 | 18,409 | 1,265 |
| NFL | 2022-23 / 2024 / 2025 + 2026 to 10-31 | 18,916 | 7,692 | 380 |

NHL and MLB left out: no saved player rows on this Mac.

## The judge (declared before any result; slope 1.0 = the combinations' correction is the right size)
| | NBA | NFL |
|---|---|---|
| Slope, 95% by game | 1.35 [0.92, 1.74] | 0.72 [0.05, 1.38] |
| p after Holm over two sports | <0.001 | 0.034 |
| Shuffled facts, runs above zero (expect about 0.5 of 20) | **7 of 20** (median slope 0.60) | 0 of 20 |
| **Declared verdict** | **FAILS the check** | **passes** |

**Why NFL's pass is weak**
- Holm lets NFL be tested at 0.05 only because NBA took the 0.025 step, and NBA's test is not trustworthy. At 0.025, NFL (p 0.034) fails.
- The season before (2024, models fitted on 2022-23 only): slope 0.01 [-0.76, 0.79]. Nothing.
- Each judged season alone is not clear: 2025 0.59 [-0.23, 1.41], 2026 1.02 [-0.09, 2.21].
- On the choose season the combinations made the error worse than single facts.
- By stat, only passing yards (690 rows) is clear: 1.24 [0.36, 2.20]. Catches and receiving yards show nothing.

## Single facts against combinations (held-out season)
| | NBA | NFL |
|---|---|---|
| Squared miss, in the price's sds: nothing / single / combinations | 1.0653 / 1.0600 / 1.0591 | 0.9180 / 0.9174 / 0.9171 |
| Log loss at line heights: price / single / combinations | 0.39766 / 0.39672 / 0.39659 | 0.31902 / 0.31878 / 0.31861 |
| Combinations' gain over single, 95% | 0.00014 [0.00006, 0.00022] | 0.00017 [-0.00001, 0.00035] |
| Quotes moved 1c or more / 2c or more | 11% / 4% | 18% / 6% |

Line heights are the ones listed in `lines.py`, not the lines Kalshi listed. Cents here mean shift in sds / 0.025, a line near the mean.

## Power on our own rows (POWER.json, 10 runs a size)
| Planted three-fact pattern | 0.5c | 1c | 2c | 3c |
|---|---|---|---|---|
| NBA found | 0.6 | 0.6 | 0.9 | 1.0 |
| NFL found | 0.0 | 0.0 | 0.1 | 0.5 |

**The NBA line is not usable**: the same method fires on shuffled facts 7 times in 20, so 0.6 at 0.5c is mostly false alarms. NFL could not see a pattern under 3c even half the time.

## The NFL combinations, as sentences (COMBOS.csv; 2025 to October 2026)
"Seen" is the average miss left after single facts, in sds. Only 2025 and 2026 are out of the fit.
| When | Price moves | Player games a game day | Seen 2025 / 2026 |
|---|---|---|---|
| A quarterback who is a 1-point-or-worse underdog against an average or tougher pass defence throws for less | -2.3c | 3.1 | -0.14 / -0.05 |
| A quarterback who is not a big underdog against a soft-to-average pass defence, throws for more | +2.4c | 4.7 | 0.00 / +0.07 |
| A deep-threat receiver (average target over 15 yards downfield) who does not run gets more receiving yards | +2.0c | 3.8 | +0.13 / +0.12 |
| Against a stingy catch defence in a game totalled over 39, fewer catches | -0.9c | 9.5 | -0.07 / -0.03 |
| A runner against a very tough run defence gains less | -1.3c | 4.4 | -0.02 / -0.24 |

These are the strongest paths of 25 shallow trees a stat, chosen for how much they move; none was tested on its own. The 2022-24 columns in the CSV are rows the models were fitted on and prove nothing.

## Later versions, run after the judge (not the judge)
1. Count only differences among players on the same night (DIAG.json). NBA 0.96 [0.49, 1.43], shuffled above zero 1 of 20; but the shuffled median is -0.56, so this ruler is off centre too. NFL 0.58 [-0.10, 1.25], shuffled 0 of 20: not clear.
2. The season before, fitted on the fit seasons only: NBA 2025 0.53 [0.26, 0.80]; NFL 2024 0.01. Both seasons had picked the settings.

**What (1) suggests for NBA, not proven:** facts that are alike for a whole night (games played, rest, stars out) survive the shuffle, and the price's miss drifts with the time of season (May and June -0.14 sd, October +0.07). The trees can learn the calendar and call it a combination. A new test would level by night in the declared judge and take a fresh season (2026-27, forward).

## Versions tried
| # | Version | Seen real results? |
|---|---|---|
| 1 | Slower grid (rate 0.02, more rounds): timed on shuffled planted rows, dropped for speed | No |
| 2 | **Judged**: rate 0.05, 25 to 250 rounds, per stat, one-split step in the single-facts model | Yes, once |
| 3 | Within-night slope (after judging) | Yes |
| 4 | Season before (after judging) | Yes |

## Doctrine
The block asks for a doctrine draft only if nothing holds up. By the declared rule NFL did, so none is written, and these results do **not** support ruling that branches are dead: NBA went unanswered. Recommendation: matchup facts stay in the price as single facts; no branch goes into the tree from this until a forward season clears.

## Shipped
`src/prediction_market_bot/decision_trees/compound.py`: facts in, correction and three reasons out, NFL only. OFF: nothing imports it. The export equals the judged correction to 3e-17 on every row (name.py). No unit test (the block owns no test file).

## Not verified
- Kalshi's last pre-game price beside the NFL correction: not run (the earlier NFL file covers 30 games).
- That calendar drift is what failed NBA's shuffle.
- The judge seasons were read by earlier waves: held out of this fit, not unseen.
- Rebuilding needs local caches that are not in git (w180-1 rows180.pkl, NBA event store, nflverse files).

## Re-run
`<out>` is a folder inside `12_EXPLORATORY/` (the pre-push fence refused writes elsewhere; the judged run wrote its tables to a scratch folder, and only the output path changed after it).

`build.py <out> <rows180.pkl> <NBA_EVENTS/raw> <nflverse>`, then `run.py power <out>`, `run.py judge <out>`, `lines.py <out>`, `diag.py <out>`, `name.py <out>`.
