# W185.2: does our price help choose where to wait? (2026-12-28)

**No. Our price added 0.00c per listed market, so the simple rule stands and ships in the choices format (`PM_REST_TREE` OFF).**
NBA 2025-26, 16,844 listed markets, 10,177 possible unders orders, 1,095 games, through 2026-06-13. Seen data. Shadow only, Kelly 0, no
order, nothing run on the server. Specification: `SPEC.md`, committed before any score.

## The steps (held out by date; cents)

| Step | Orders | Per order | Per listed market | Halves (per listed) | Against the step before (per listed, 80% interval) |
|---|---|---|---|---|---|
| S0 simple rule (points, threes) | 5,403 | +1.88 | +0.60 | +1.14 / +0.31 | |
| S1 stat, spread | 9,482 | +1.42 | +0.80 | +1.35 / +0.50 | +0.20 [+0.01, +0.39] |
| S2 plus our gap | 9,482 | +1.42 | +0.80 | +1.35 / +0.50 | 0.00, no answer differs |
| S3 plus how sure, hours | 9,386 | +1.32 | +0.74 | +1.17 / +0.50 | -0.06 [-0.10, -0.03] |

S3 against S0: +0.13 [-0.05, +0.33], not clear. Price level in place of our gap, and star out added to S1: no answer differs.

The smallest gain stated before scoring was about 0.13c per listed market; the interval seen on S1 minus S0 is wider (about 0.19c either
side), so small gains could not be seen.

## Why our gap adds nothing

- Pooled, the leaves split by our gap show differences no bigger than their noise, and all take their parent's value.
- The raw leaves point no one way. At spread 4c or more, under the middle / within / over: points +3.29 / +2.28 / +1.45, rebounds
  +1.62 / +1.55 / +1.52, assists +0.42 / +1.91 / -0.49.
- **Added after the first look (not declared): no pooling.** Splitting on our gap then loses 0.39c [-0.49, -0.28] against S1, in both
  halves. The pooling is what stops the tree from reading noise.
- The pilot's rebounds cut (+1.82c under the middle against +0.41c over) does not survive held out.

## The shuffle (200 runs, our gap permuted within night and stat)

Median S2 minus S1 0.00c, 90th percentile 0.00c; 55% of runs do as well as the real gap. Shuffling `v2` itself: median 0.00c. There is
no gain for a shuffle to remove. The shuffle confirms nothing beyond that.

## The bar

| Bar | Result |
|---|---|
| Tree beats the simple rule, interval above zero | S3 as declared: **no**. S1, the last step that counted: yes, by 0.01c at the low end |
| The shuffled version does not | no gain to reproduce |
| At least 10% of answers change on a 3-point move | **no, 0 of 200** (S2 and S3). Without pooling 14 up, 10 down (7%, 5%), and that tree loses |

The block's rule for a failed last test: ship the simple rule and say our price is not yet needed. SPEC.md named S3 as the shipped tree;
the block says a step counts only if it beats the one before, which makes it S1. Either reading ends at the same file.

## Overs

Not paying, even where our price is well above the market.

| Our price minus the middle | Orders | Filled | Per order, 80% interval |
|---|---|---|---|
| all | 10,177 | 21% | -0.18 [-0.45, +0.11] |
| 3c or more | 3,033 | 14% | +0.07 [-0.32, +0.49] |
| 8c or more | 1,380 | 10% | -0.02 [-0.53, +0.48] |
| under 3c | 7,144 | 25% | -0.29 [-0.64, +0.06] |

## The file

`decision_trees/rest_choices/nba.json`, `check_choices` clean. One question, the spread (2c or more).

| Cell at T2 | Pick | Per order at the server's minute | Standard error | Filled |
|---|---|---|---|---|
| points | rest | +1.94c | 0.72 | 74% |
| threes | rest | +1.77c | 0.90 | 63% |
| rebounds | no bet | +1.17c | 0.68 | 52% |
| assists | no bet | +1.29c | 0.76 | 52% |

These match the pilot's numbers, from separate code.

## One night, 2026-04-12, 15 games, 133 listed markets

The file and the simple rule give the same answer on all 133. **Nothing decides differently because of this block.**

| Stat | Simple rule and file: orders, filled, cents | Stat-and-spread tree (not shipped) |
|---|---|---|
| points | 32, 20, +360 | 28, 16, +196 |
| threes | 18, 9, +39 | 18, 9, +39 |
| rebounds | 0 | 19, 3, +87 |
| assists | 0 | 18, 2, +105 |

ORL at BOS, one market a stat: Bane threes 2+ (60/63, ours .545) rest NO at .38, filled, +62c · Bane points 20+ (41/44, ours .352)
rest NO at .57, filled, +43c · Suggs assists 6+ and rebounds 4+: no order under either. One night shows the decisions, not the worth.

## Open for the window

- Resting **all four stats** did better than points and threes alone by 0.20c per listed market [+0.01, +0.39], both halves positive.
  It is one of several cuts of the season that found the arm, its low end is barely above zero, and 184.3 did not pass rebounds or
  assists. It does not use our price. A candidate for 185.1's untouched games, not a change now.

## What was not verified

- Queue position: a fill needs a print through our price, so fills at our price are not counted.
- "How sure" is our minutes spread over expected minutes; no live row was checked for it (it is not in the file).
- The stars-out fact and `v2` come from the four-hour quotes file, which lacks 184.4's tries term.
- No runner calls `rest_answers.py`; the switch has not been read on a live row.

Files: `table.py`, `steps.py` (`steps.json`), `unpooled.py` (`unpooled.json`), `night.py` (`night.json`), `make_choices.py`,
`tests/test_w185_2_rest.py`. Run each from the repo root with the raw folder of `nba_props_tree_182/pull.py`.

Method: M3 (replayed orders, worth per order sent), M4 (nested pooling, shuffle, held-out date blocks). Source read:
[arXiv 2502.18625](https://arxiv.org/pdf/2502.18625v2).

Hypothesis closed (EXP-W185.2, parked for R&D): our NBA prop price helps choose which resting orders to send.
