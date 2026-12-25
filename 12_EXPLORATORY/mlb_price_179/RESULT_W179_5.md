# W179.5 RESULT - what the baseball engine was missing

Ships OFF: no install, switch or order. Kelly 0. Frozen EXP-MLBENGINE-SPLIT-2027 and its engine files untouched.
Every read of the 2026 quotes below is a SECOND USE of W173.3's judge half: a description, not proof. No betting test was run (add-in, 12-24).

## In short
- **The lean was base-running.** The old draw loop moved runners by fixed rules. The same plate-appearance odds played through
  measured transitions add about 1.0 run a game, against a shortfall of about 0.9.
- **The moving team rating is the next real piece.** It moves us toward Kalshi's price; against results it is not told apart from a re-level.
- **The pass rule against results passes both ways, but re-levelling the old engine passes it too.** Nearly all that gain is level.
- **Distance to Kalshi (runs, RMS, all 2026): run margin .601 to .440, total 1.295 to .957.** A level-only refit of the old engine gives .513 / .999.
- Kalshi still scores better than we do. This is matching the floor, not an edge.

## The yardstick
`season_table_mlb.csv.gz`: 7,288 games, 2024-26 (expected runs old and new, real runs, starters, bullpen use, rest, park, Kalshi winner and
totals where held; weather not held). Bar checked before any change: engine Brier total .24788, winner .24294 (W173.3: .2479 / .2429).

## The lean (runs a game)
| Season | Real | Old engine | Measured base-running | First 5: real / old / new | 6th on: real / old / new |
|---|---|---|---|---|---|
| 2024 (warm-up, in-sample) | 8.79 | 7.81 | 8.83 | 4.94 / 4.34 / 4.92 | 3.85 / 3.47 / 3.91 |
| 2025 | 8.89 | 8.03 | 9.05 | 5.00 / 4.46 / 5.04 | - |
| 2026 | 8.96 | 8.08 | 9.09 | 5.01 / 4.47 / 5.03 | 3.95 / 3.61 / 4.05 |

- Cause: run conversion. It is there in the first five innings and after. Extras are not it (2026: real .086, old .105, new .099).
- Not the PA mix: it barely drifts (2026 walks .101 against .093-.095; doubles .041 against .042-.043; home runs .030-.031).
- The new loop is about .13 high in 2026. The fit's constant takes that out.
- **No home field in either loop:** home teams won .529 in 2026; both say .500. Only the fit's margin constant covers it.
- Fix: `mlb_engine/team_form_mlb.py` (`pa_transitions`, `simulate_chain`): (bases, outs, outcome) to (bases, outs, runs), taken from one PA
  start to the next, so steals, wild pitches and errors are inside. Season Y uses seasons before Y.

## Where the gap opens (our squared error minus Kalshi's, 95% interval by date)
Full table: `gap_table.csv`. Buckets whose interval excludes zero, measured base-running:

| Factor | Bucket | Games | Gap | Interval |
|---|---|---|---|---|
| Month | August | 331 | +.0062 | .0012 to .0107 |
| Starter's recent strikeout change | middle third | 360 | +.0066 | .0006 to .0121 |

No factor separates cleanly: the largest-change bucket is not the worst. Starter strikeout change was taken as the declared factor.
Relief arms out, regulars missing, starter speed and total size: no gap that grows with the factor.

## The joint fit (margin + total squared error, held-out season)
Declared: new expected runs + moving rating (half-life 30 games, shrink 20, set before any score) + starter's recent strikeout change.

| | Fit 2025, judge 2026 | Fit 2026, judge 2025 |
|---|---|---|
| Engine as is | 41.44 | 41.96 |
| Old engine, level refit only | 40.59 | 41.11 |
| Declared | 40.57 | 41.06 |
| Declared minus as is | -.88 [-1.23, -.53] | -.90 [-1.26, -.56] |
| Declared minus level refit | -.03 [-.19, +.13] | -.05 [-.19, +.09] |

Pass rule as written (below the engine as is, both ways): **passes**. Beyond level, results cannot tell it apart.

Kalshi's judge quotes, last quote (SECOND USE), declared version fitted on 2025:

| Family | Old engine | Declared | Kalshi mid | Declared minus mid |
|---|---|---|---|---|
| Total (784 games) | .2479 | .2461 | .2447 | +.0015 [-.0029, +.0059] |
| Winner (783 games) | .2429 | .2422 | .2387 | +.0035 [+.0006, +.0062] |

So the Brier gap goes .0032 to .0015 on totals and .0042 to .0035 on the winner. Neither move against the old engine excludes zero.
Spread and team totals were read only for the raw new loop (no rating): spread .2312 to .2306, team totals .2511 to .2521.

## Kalshi's price as the ruler (RMS distance, runs)
Kalshi's winner and total mids are turned into expected margin and total using the engine's score shape. Never an input to our model.
Check: implied total 8.895, real 8.862.

| Version | Margin, all 2026 | Total, all 2026 | Margin, after 07-15 | Total, after 07-15 |
|---|---|---|---|---|
| Engine as is | .601 | 1.295 | .626 | 1.270 |
| Old engine, level refit | .513 | .999 | .539 | .990 |
| Measured base-running, fitted | .490 | .989 | .510 | .978 |
| + moving rating | .449 | .959 | .459 | .949 |
| + starter strikeout change (declared) | .440 | .957 | .449 | .945 |

Declared minus level refit, squared distance: margin -.070 [-.087, -.051], total -.083 [-.117, -.053].
The biggest step beyond level is the rating. The starter term is small.

## What our price still misses (after the declared version; runs per 1 sd on later dates)
Fit up to 07-15, graded after. t is clustered by date. These are diagnostics against Kalshi, not model inputs. Full list: `leftover_rank.csv`.

| # | What explains it | Size | t (later) | Holds in the earlier half? |
|---|---|---|---|---|
| 1 | Total: the same park again and again | .40 | 15.0 | yes (.59, t 9.1) |
| 2 | Total: time of season | .15 | -4.2 | no, sign flips |
| 3 | Total: starter's recent speed change | .08 | -2.2 | no, sign flips |
| 4 | Margin: the same team again and again | .08 | 5.4 | yes (.22, t 10.9) |
| 5 | Total: starter's rest | .07 | 2.2 | weak (t 1.4) |

Then: regulars missing on the total .07 (t 2.4), size of our favourite on the margin .07 (t 5.2, sign flips).

Park, Kalshi's total minus ours: COL +.88, ATH +.69, AZ +.35, CIN +.23; SEA -.44, SD -.37, CWS -.26, SF -.24.

**Park was not built.** The block says not to rebuild it (W160.3 found park factors not distinguishable from nothing). That test ran on the
old base-running and on prop log-loss; this is a different measurement. Whether to reopen it is the operator's call.
The add-in's "build the biggest one": the biggest allowed and finishable was the starter term, graded both ways above (small).

## Method and limits
- M2 (ratings, shrinkage), M10 (yardstick first; each rating row uses earlier dates only), M3, M1. Toolbox `quant/inference.cluster_bootstrap`.
- Failure modes checked: same-day look-ahead (test), re-levelling read as skill (level refit run beside), price used as input (no).
- Not verified or weak: lineups are as played, not as posted; weather not held; 2024 is in-sample for its own transitions and rating centre;
  the factor was picked on 2026 quotes that the fit is then read on; runner speed is a league average; the conversion of Kalshi mids to runs
  assumes our score shape; spread and team totals not read for the declared version; nothing was run or measured on the server.

## The March list (in order; all due 2027-03-18; opening day 2027-03-25 is an unverified expectation)
| # | What | Reader | Memory on the server (estimated from shapes, not measured) |
|---|---|---|---|
| 1 | Refresh the event store off the server and rebuild tables | items 2-4 | none there (558 MB on this Mac, tables 83 MB) |
| 2 | Pre-register the challenger: base-running + rating + starter term, coefficients frozen, its own log | the forward look | none |
| 3 | A challenger runner beside the frozen engine (not written). The pinned files are not edited | the board job's cron slot | not measured |
| 4 | Transition table from 2024-26, frozen for 2027 | runner `simulate_chain` | about 170 KB (21,000 numbers) |
| 5 | Team ratings as of each day | runner | under 0.1 MB (30 rows) |
| 6 | Each probable starter's recent strikeout change | runner | under 0.1 MB |
| 7 | A daily route for items 5-6: the store is built off the server, and the Stats API has refused the box before | runner | none until settled |
| 8 | Home field, and park if reopened: each a tested term, not a constant added by hand | runner | under 0.1 MB |
| 9 | `mlb_board_install` or its successor, only on the operator's approval by name, after box memory is green | cron | not measured |

## Reproduce
The store is `~/mlb_store` (outside git). `run_sim.py OUT` (OUT a directory inside `12_EXPLORATORY/`, for example `mlb_price_179/sim`; about 40 minutes on a loaded machine), then `build_table.py OUT`, `analyze.py OUT`,
`ruler.py OUT`. This run's sim output is kept at `~/mlb_store/w179_5_sim`. Tests: `tests/test_team_form_mlb.py`.
