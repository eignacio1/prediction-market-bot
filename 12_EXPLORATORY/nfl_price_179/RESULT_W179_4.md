# W179.4 result - football: Week 18, the playoffs, the shape around the line (2026-12-24)

Everything is OFF. Nothing installed, no order, Kelly 0.

## 1. Playoffs: what would have broken
| fault | what would have happened | now |
|---|---|---|
| `nfl_schedule.csv` ended at Week 18 | every playoff game raised `nfl_game_not_in_schedule` | playoff rows 2022-2025 added; `nfl_build_snapshots.py --schedule-only` adds each new round |
| `tip_for` asked for regular-season rows | no start time for a playoff game | fixed |
| forward test and combo shadow kept REG only | playoff games silently dropped | fixed (the combo ledger will now hold playoff rows; the window decides whether EXP-NFLCOMBO-001 excludes them) |
| the board could end tied | a playoff game priced as if it could tie | tied draws are resolved, `board_draws` only |

All 13 playoff games of the 2025 season price end to end in a test (synthetic price ladders, no ties).

**Price:** nothing else changed. The centre is the market's, so rest and home field are in the line. Playoff margins 1999 to January 2026 (309 games): D 1.05, p 0.59.

**Left open:** GG-2184, REG-only filters outside this block's files. The one that matters: playoff games never enter player rates or matchup terms. The `board_v2` paths can still tie in a playoff game.

## 2. Is the shape right?
2,869 games, 2016 to 2026-10-31, closing spread and total as the centre. D = actual squared miss / board variance; above 1 the board is too narrow. Full table: `SHAPE.md`.

| test | judged on | games | D | verdict |
|---|---|---|---|---|
| overall | margin | 2869 | 0.92 | holds (4% too wide, under the 5% bar) |
| favourite by 10+ | margin | 349 | 0.93 | holds |
| total under 40 | total | 287 | 1.35 | **FAILS** (16% too narrow, Holm p 0.010) |
| backup quarterback | margin | 747 | 0.94 | holds |
| wind 15+ mph | total | 204 | 1.19 | holds (p 0.34 after correction; 9% narrow, so not cleared, not shown) |

**Two things the verdicts do not cover, both larger than they look (GG-2185):**
- Margin exactly 3: the board says 9.5%, it happens 14.8%. Exactly 6: 4.7% against 6.9%. Exactly 10: 6.2% against 4.7%. The older `board_v2` is close on all three. Alternate spreads near 3, 6 and 10 should not be priced from v3 as it stands.
- Totals across all games are also narrower than reality (D 1.15). This was not a declared test.

The simulator's play parameters were fitted on 2013-2025, so only 2026 is clean: overall D 0.82 (108 games), low totals 0.99 (13 games). Too few to confirm the failure or the fix.

## 3. The fix: `nfl_engine/shape_v4.py`
Total under 40: the total's standard deviation times 1.16, both centres kept. Everything else unchanged. Called by nothing.

Each season held out (`S2_FIT.md`): total RPS 7.574 to 7.543 (-0.4%), better in 7 of 11 seasons, so it passes the declared rule. It is a small gain, not tested for significance; 2016, 2020, 2021 and 2024 got worse.

On a two-game slate (2026 week 4, totals 38.5): total over 31.5 goes 72.5% to 69.8%, over 45.5 goes 27.9% to 30.7%, team totals move 1.3 to 1.6 points of chance, spreads barely move. Full ten lines in `S2_FIT.md`.

Versions judged: one. Fitted per held-out season: eleven multipliers, 1.11 to 1.19.

## 4. Week 18
Both W178.6 hooks are behind `PM_NFL_SEASON_STAKES` (OFF); a test shows the draws are byte-identical when off. With it on, on a placeholder slate (no Week 18 lines yet; `WEEK18_DEMO.md`): team scores do not move, player props do. Largest: Purdy 231+ passing yards 50% to 20%, Allen 229+ 50% to 24%, McCaffrey 44+ rushing 51% to 34%. The table behind it is from before Week 16.

## 5. Dates for the window
| date | do |
|---|---|
| Tue 12-29, after Monday night | `12_EXPLORATORY/nfl_price_179/monday_table.sh 2026-12-29` |
| Tue 01-05 | same script with `2027-01-05`, then decide `PM_NFL_SEASON_STAKES` for Week 18 (01-10) |
| Mon 01-11 | `scripts/nfl_build_snapshots.py --schedule-only <nflverse games file>`; commit; check every Wild Card game prices |
| 01-18, 01-25, 02-01 | the same after each round is set |
| before 01-16 | settle GG-2184's player-rate and matchup filters |

## Not verified
- Nothing ran on the box. `box_sources.py` football changes are tested with a fake source only.
- Last-quarter rows (EXP-NFLINPLAY-004, not touched) and playoff tickers were not exercised.
- Props on a playoff date were checked with synthetic ladders, not real markets.
- The Monday script's fetch ran; its final `tables.py` step did not (it rewrites another block's `stakes_2026.json`).

## Method
M1 (score the whole distribution), M6 (one set of weights prices every line), M4 (four declared situations), Holm. Failure modes checked: situations declared before scoring; backup flag uses earlier games only; seal at 2026-11-01. Not handled: wind is game-time wind, not a forecast.

LIBRARY: M1 - a distribution can pass a dispersion test and still be badly wrong on single integers (margin 3); score key values beside the width.
