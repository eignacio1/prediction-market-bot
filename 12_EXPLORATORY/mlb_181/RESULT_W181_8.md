# W181.8 — baseball before the lineup is posted (2026-12-25)

## Verdict
| Bar | Result |
|---|---|
| Expected lineup beats "same nine as last time" | **Met.** 7.41 of 9 starters named right against 6.82 |
| New rates beat the level shift on hit 1+ and strikeout 1+ (2026, interval clear) | **Missed.** Both point the right way; neither interval is clear after correction |
| A slate prices using nothing from that day | **Met.** `slate_2026-06-28.json`, identical with that day's rows removed and its starters and scores blanked |

As the SPEC set in advance, the price ships **180.4's rates plus one fitted level shift per line**. The lineup part ships.
Every 2026 number here is a **third look** at 2026. Nothing is installed, scheduled, ordered or switched on.

## Tomorrow's lineup (4,858 team games of 2026; fit 2024-25)
| | Model | Same nine as last time | Last nine against the same hand |
|---|---|---|---|
| Starters named right, of 9 | **7.41** | 6.82 | 7.20 |
| Spots within one, of 9 | 5.85 | 5.71 | **6.23** |
| Named right, first 14 days (334 team games) | 7.00 | 6.76 | 6.97 |
| Spots within one, first 14 days | 5.25 | 5.75 | 5.98 |

- Named right: model minus same nine +.59 (95% .558 to .626); minus same-hand nine +.21 (.189 to .240).
- **The batting spot is the weak part.** Against the same-hand nine the model is worse (-.37, -.42 to -.33), and early in the season
  it is worse than both. The next version should take the spot from the same-hand lineup.
- 0.11 starters per team game were not on the candidate list (no one can name them from earlier games of that team).

## Tomorrow's starter
| | Model | Who started five team games ago |
|---|---|---|
| Top pick right | **69.3%** | 65.2% |

Mean chance given to the man who did start: .53. Starter not on the list at all: 9.6%. First 14 days: top pick right 46.7%.
Length of start, batters-faced error (RMSE): engine 4.09 / 4.58 (2025 / 2026), weighting the last three starts 3.97 / 4.31.
**The better length is not in the shipped price**: it was judged only together with the new rates, so the fallback uses 180.4's length.

## Rates, 2025 (which part did the work; 182,926 PA, log loss all PA / starter PA)
| Version | Log loss |
|---|---|
| Engine | 1.43592 / 1.43066 |
| Recent league level only | 1.43597 / 1.43078 (adds nothing) |
| Refitted shrinkage only | 1.43364 / 1.42864 (most of the gain) |
| Shrinkage + level | 1.43367 / 1.42871 |
| All three (declared) | 1.43367 / 1.42798 (times through helps starter PA) |

Shrinkage picked per outcome (K, BB, 1B, 2B, 3B, HR, out): batter 50, 150, 400, 1200, 700, 150, 150; pitcher 50, 150, 700, 1200,
1200, 700, 700. Several sit at the ends of the grid (50, 1200). Times through, strikeouts: 1.08 first, .97 second, .90 third.

## Judged once on 2026 (43,718 starter rows, real lineups; bias = priced minus real)
| Line | Real | Bias new rates | Bias 180.4 | Bias level shift | **Bias shipped (180.4 + shift)** |
|---|---|---|---|---|---|
| Hit 1+ | .6065 | +.0099 | +.0108 | +.0070 | **+.0044** |
| 2+ hits | .2151 | +.0040 | +.0052 | +.0045 | **+.0031** |
| TB 2+ | .3501 | +.0075 | +.0091 | +.0064 | **+.0049** |
| HR 1+ | .1149 | +.0028 | +.0023 | +.0030 | **+.0028** |
| K 1+ | .6106 | +.0153 | +.0159 | +.0065 | **+.0077** |

"Level shift" is the frozen engine with a shift (the comparator). "Shipped" is 180.4's version with its own shift, fitted on 2025
(logit: h1 -.027, h2 -.013, tb2 -.019, hr1 +.005, k1 -.037). First 14 days, hit 1+: +.022 / +.022 / +.017 / +.015.

| Log loss | New rates | 180.4 | Level shift | Shipped |
|---|---|---|---|---|
| Hit 1+ | .66420 | .66475 | .66474 | .66454 |
| 2+ hits | .51318 | .51364 | .51381 | .51359 |
| TB 2+ | .64086 | .64144 | .64143 | .64131 |
| HR 1+ | .34923 | .34932 | .34933 | .34933 |
| K 1+ | .64289 | .64366 | .64328 | .64323 |

**The ten declared comparisons** (new rates minus other, log loss, Holm-adjusted 95% interval, clusters = games):
| Line | Against 180.4 | Against the level shift |
|---|---|---|
| Hit 1+ | -.00055 (-.00106, -.00003) | -.00054 (-.00110, +.00002) not clear |
| 2+ hits | -.00046 (-.00093, +.00002) not clear | -.00063 (-.00121, -.00005) |
| TB 2+ | -.00058 (-.00114, -.00002) | -.00057 (-.00118, +.00003) not clear |
| HR 1+ | -.00009 not clear | -.00010 not clear |
| K 1+ | -.00077 (-.00145, -.00009) | -.00039 (-.00102, +.00023) not clear |

So the new rates are a small real gain over 180.4 and not a proven gain over a shift. Not declared, unadjusted, descriptive only:
new rates minus shipped is -.0003 to -.0005 on every line but home run. That is a reason to declare them again on 2027, not to use them now.

## What a morning price loses against the final price
Measured under the new rates (not the shipped ones), real lineup against 40 scenarios of 50 draws. 43,091 of 43,718 real starters
(98.6%) could be priced in the morning; the single likely nine prices only 82.4%. Positive = morning is worse.
| Line | Morning minus final, log loss (95%) |
|---|---|
| Hit 1+ | +.00077 (+.0002, +.0013) |
| 2+ hits | +.00135 (+.0008, +.0019) |
| TB 2+ | +.00112 (+.0006, +.0017) |
| HR 1+ | +.00036 (-.0001, +.0008) |
| K 1+ | +.00152 (+.0008, +.0022) |
| Home win (2,429 games) | +.0003 (-.0020, +.0026) |
| Total over 8.5 | +.0022 (-.0003, +.0045) |

- For hitters, waiting is worth more than the whole rates change. For games, no loss is visible at this sample.
- Scenarios against the likely nine alone: every interval includes zero. Their gain is coverage (98.6% against 82.4%), not accuracy.

## A hitter is priced given that they start
Read from Kalshi's public series and market rules on 2026-12-25:
| Series | Player does not start | Note |
|---|---|---|
| KXMLBHIT, KXMLBHR, KXMLBTB, KXMLBHRR | settles at fair market price | a start with no PA also; pinch at-bats do not count |
| KXMLBKS | fair market price if not the starting pitcher | relief does not count; settles once one batter is faced |
| KXMLBGAME, KXMLBTOTAL, KXMLBSPREAD | game contracts, no player clause | game postponed or cancelled over 2 days: fair price |

So the chance to quote for a hitter contract is the chance **given the start**, which the slate carries with `p_start` beside it.
The contract terms PDF was not read in full. KXMLBHRR is not modelled.

## What was built
- `mlb_engine/expected_lineup.py`, `mlb_engine/pa_rates_v2.py`, `tests/test_mlb_morning_w181_8.py` (8).
- `scripts/run_mlb_challenger_2027.py`: `freeze-v2`, `morning`, `posted` (re-price once lineups are out). Version 1 commands unchanged.
- `frozen/MLB-CH27-v2_2027.json.gz` sha256 `27681177801302230f5e269456f63dc34bb8cfe9166ded1638d54d488f3eaf12`;
  `frozen/MLB-CH27-v2_2026-demo.json.gz` sha256 `f08f5bcc190cb1e25ab4bbe5ffba2c7725abc9dcb540fe9cd5e5a974129052b8`. Version 1 is untouched.
- Checked on the 2026-06-28 slate: `posted` equals version 1's real-lineup hitter prices plus the shift (1,350 values, gap under .00005,
  which is rounding), and the shipped rates equal the engine's to 1e-12 on six dates.
- `lineups_2026.csv.gz` (each team game: model and comparators against what happened), `lineup_results.json`, `results.json` (rates).

**The morning game block is the raw simulation**: no park, rating or starter-change equations. Game prices stay version 1's `price`.

## March list (all due 2027-03-18; replaces 180.4's; opening day 2027-03-25 unverified)
| # | What | Status |
|---|---|---|
| 1 | Refresh the event store off the server, rebuild tables | open |
| 2 | Approve and freeze EXP-MLBCH27; decide whether its hitter lines are version 1's or version 2's (shifted) | DRAFT covers version 1; operator |
| 3 | Posted lineups and starters into the store the runner reads: `fetch_lineups` and `fetch_game_starters` in `mlb_ingestion.py` (single dates) | code takes them from the store; routes not tested from the server |
| 4 | A future date's games and day or night into the runner (today both come from the store and a saved schedule file) | open |
| 5 | Lineups and starters before they are posted | **done** (`morning`); not timed on the box |
| 6 | Team ratings and starter strikeout change as of each day, and the morning game price through version 1's equations | open |
| 7 | Frozen 2027 coefficients | done (versions 1 and 2) |
| 8 | Check park changes for 2027 | open |
| 9 | Scheduling install, only on the operator's approval by name after box memory is green | operator |
| 10 | Hitter rates: declare the new rates, the better start length and the same-hand batting spot as one new version | open R&D |

## Limits and not verified
- 2026 has been used three times; 2027 is the first clean read. Lineup models were fit on 2024-25 and are used as is in the 2027 file.
- The lineup model was fit knowing the hand that actually started; grading and pricing average over the likely starter's hand.
- No injury, transaction or roster list is read, so a player hurt yesterday is still projected.
- Weather, umpires, bullpen availability: not held. Server memory and run time: not measured (about 30 s for 15 games on this Mac).
- The shipped morning price (180.4 rates, shift, engine length) was not itself scored against the final price.

## Methods
M2 (who plays and how long first, then the rate; shrinkage refitted per outcome), M1 (bias and log loss at each line; not a reliability
table by probability level), M6 (scenarios simulate whole lineups, so hitters stay consistent with the game; team totals were not
re-checked), M10 (frozen files with hashes; cut-off test). Failure modes checked: same-day information (cut-off test), early season
(first 14 days apart), starters off the list (counted), doubleheaders (both priced from the previous day, by the date cut).

LIBRARY: M2 - when a volume input is unknown (who plays), draw it and price across the draws, then report the loss against knowing it; here it cost hitters .0008 to .0015 log loss, more than a rates refit gained.
