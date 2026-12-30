# W186.1 — a football price that knows who starts, and keeps working in the playoffs

Everything is behind switches, OFF. Shadow only: no order, no install, Kelly 0, $0. Spec and expert sheet: `SPEC.md`.

## Short answer
- **Quarterback: passes the bar.** 524 change games 2018-2026: miss 13.98 points today, **13.74 judged**, 13.30 closing line. Squared miss
  judged minus today -6.69, 90% interval [-11.93, -1.75]. All 2,467 games: 12.98 -> 12.92, interval [-2.51, -0.35].
- **The date does the work, not the fitted size.** Using the dated starter alone scores 13.72, a hair better than the judged version with
  the fitted extra drop (13.74). The size is shipped because it was the declared version; it is **not proven** to add anything.
- **Playoffs:** 13 of 13 past games price, and every game from the Divisional round on uses the round before with the switch on.
- **Stale stores:** the session scan now prints RED when the matchup book or player store is over a week behind.

## Numbers (walk forward: each season priced from earlier seasons; miss = root mean squared, points)
| games | n | today | dated starter only | judged | flat points (not judged) | close | judged - today, squared, 90% |
|---|---|---|---|---|---|---|---|
| change games 2018-26 | 524 | 13.982 | 13.724 | 13.741 | 13.792 | 13.302 | -6.69 [-11.93, -1.75] |
| all games | 2467 | 12.976 | 12.917 | 12.921 | 12.932 | 12.669 | -1.42 [-2.51, -0.35] |
| through 2026-10-31 (the 180/181 cut) | 501 | 13.974 | 13.701 | 13.687 | 13.772 | 13.313 | -7.93 [-13.19, -2.99] |
| 2018-23 | 348 | 13.767 | 13.506 | 13.551 | 13.634 | 13.141 | -5.90 [-12.46, +0.09] |
| 2024-26 (read before) | 176 | 14.399 | 14.146 | 14.110 | 14.100 | 13.617 | -8.27 [-17.78, +0.52] |
| with a dated change | 335 | 14.325 | 13.929 | 13.955 | 14.033 | 13.437 | -10.47 [-18.60, -2.84] |

Fitted size by season: 0.85 0.89 0.81 0.43 0.43 0.14 0.32 0.43 0.59 (2018..2026). It is not stable. Every row per change: `change_table.csv`.
Read these as not fully clean: the diagnosis read all seasons before the multiple was chosen over flat points; 2024-26 had been read
before; the base rating's settings were chosen on 2022-23 and its weights fitted on 2016-2021, so 2018-2021 is in-sample for the base.

## What the miss was (step 4)
- Today names the wrong man in 255 of 589 team changes (miss 14.34 there; 13.64 with the right man; close 13.16).
- Benched starters are named right 12% of the time (15.54 against close 14.52). New men with under 100 dropbacks: today leans 3 to 3.5
  points toward their team.
- Changes with no public date stay where they were: they count as unknown.
- Check of Muse against the true-starter file: 50 sampled rows 47 agree, 2 spellings, 1 not found; all 591, 536 agree.

## What changed in code
| what | switch | where |
|---|---|---|
| WC, DIV, CON, SB count in player rates, matchup plays and book, pre-kickoff capture, event-store build, passing-yards shadow (from 2026) | `PM_NFL_PLAYOFF_INPUTS` | `nfl_engine/playoffs.py`, `player_layer.py`, `matchup_cross.py`, `matchup_book_v3.py`, `scripts/nfl_prekickoff_capture.py`, `.github/workflows/nfl_event_store.yml`, `pregame_shadow/passyds_model.py` |
| A starter change counts from the day it is public; the price row's stamp says who and since when (`game_rating_qb`) | `PM_NFL_QB_KNOWN` | `nfl_engine/game_rating.py` |
| Ratings file also carries every passer of this season and last, with names | none | `nfl_passer_181/weekly.py` (takes effect at the next rebuild) |
| RED when a store is over a week behind | none | `scripts/nfl_store_staleness.py`, one line in the session scan |

Files outside this block's table: `passyds_model.py`, `nfl_event_store.yml`, `governance_scan_full.sh`, `weekly.py`, and two tests'
allow lists: `test_w142_3_matchup_book_v3.py` (the stale-store check reads the dated book's list of weeks) and `test_w119_4_readers.py`
(the two replay scripts only write made-up ladders). `playoffs.py` is listed as plumbing in `ASSET_REGISTRY.toml`.
Left regular-season only on purpose (training or player-attribute builds): `nfl_pam_wr_build.py`, `nfl_wr_mass.py`, `nfl_pit_archetype.py`,
`nfl_play_callers.py`, `calibration_engine.py`, `fit_nfl_player_layer.py`, `train_nfl_pregame.py`, `pam_nfl_pit_build.py`,
`nfl_build_board_library.py`, `freeze_nfl_qb_challenger.py`, `w160_5_compare_v2.py`, `nfl_passer_181/sim_study.py`. `passer.py` unchanged.
The frozen forward test (EXP-037..039) reads the matchup book: with the playoff switch set on GitHub, its playoff-game inputs change.

## Stale-store check
Replayed with the book of 12-04 as of 12-23: RED (holds through week 12, newest finished 14). It would first have gone red about 12-18;
a person found it 12-26. Today: the book is current through week 16; the player-week cache is only checkable on the server.

## One change game and one playoff game (`TWO_GAMES.md`, `PLAYOFF_REPLAY.md`)
- **CIN at MIA, 2025 week 16** (MIA benched its starter): our home margin +6.06 -> +0.76 (close -3.5, result -24); home win 65.9% -> 50.8%;
  74 of 89 prices moved; **0 changed side** of the closing-anchored price. A large example, picked for size.
- **Super Bowl LX**, playoff inputs off -> on: 78 of 89 prices moved; 11 crossed 50% at a fixed line. Total 46.00 -> 45.30.
- **Live choices changed: 0.** No order or choice reads the second price's own margin.
- **Seen in the change game:** the player rows still list the benched passer. The date moves the game margin; it does not re-cast who
  throws (GG-2212). Whether the server's player list differs was not checked.

## Travels
Down: every NFL game line in the second price; player cells through the playoff rows. Across: a public date per change (`first_date`) is the
shape other sports' news can use. Back up: the draws stamp on each price row says which starter it assumed and since when.

## To run (window)
1. `PM_NFL_PLAYOFF_INPUTS` and `PM_NFL_QB_KNOWN` are in `deploy/board_switches_184.env` (second price only). Run `bundle_nfl_dry`.
2. The GitHub store build needs the repository variable `PM_NFL_PLAYOFF_INPUTS=on` before Wild Card weekend.
3. Run `12_EXPLORATORY/nfl_passer_181/weekly.sh <data_dir>` and commit the ratings file: until then `PM_NFL_QB_KNOWN` says "NOT applied"
   (the current file has no names). Re-run it each playoff round, and `scripts/nfl_build_snapshots.py --schedule-only <games.csv>` too.
4. Run `scripts/nfl_store_staleness.py` on the server.

## Not verified
- Nothing ran on the server. `bundle_nfl_dry` was not run; only that its switch file parses these keys.
- **No automatic feed adds rows to `nfl_qb_change_dates.csv`.** New news counts only when someone commits a row.
- 46 confirmed changes have no date. GG-2189, GG-2202, GG-2185 not touched.
- `tests/test_copies.py`: 15 tests fail on this Mac, on a clean `origin/main` too (GG-2213). This branch does not touch what they test.
- The player-week cache check on the server; the playoff switch in the pre-kickoff capture against a real playoff week.

## Method
Toolbox `quant/inference.py` `cluster_bootstrap` (season-week clusters, 10,000 draws, seed 186). Failure modes checked: news after our price
(only dates before game day count), the failed draft-round prior not re-run, walk-forward fit, interval beside the dated-starter-only control.

LIBRARY: M2 - score a fitted availability size against the dated fact alone before keeping it; here the date did all the work.
