# W182.7: the NBA total as possessions x points per possession

Built, wired behind `PM_NBA_TOTAL_V2` (default OFF). Never run on the box. Challenger only; no order, no Kelly. Plan and expert sheet: `SPEC.md`.

## Verdict
On the judged seasons (3,642 games, opened twice before this block and **twice inside it**) the new total, blended with today's, misses by 18.312 points against 18.479 for today's and 18.395 for the pilot's blend.

| Squared points, by date, 95% | Judged | 2025-26 (beside) | From 1 Feb |
|---|---|---|---|
| new blend vs today's | -6.12 [-8.96, -3.25] | -6.46 [-12.19, -0.91] | -3.55 [-7.95, +0.60] |
| new blend vs pilot blend | -3.05 [-5.17, -0.80] | -3.08 [-6.55, +0.61] | -1.37 [-4.65, +1.93] |
| scoring-level fix alone vs pilot | -4.83 [-7.17, -2.49] | -0.41 [-4.21, +3.33] | -3.77 [-7.15, -0.22] |
| **who plays on top of level** | **+0.74 [-1.75, +3.18]** | -2.39 [-6.60, +2.10] | +2.09 [-1.77, +6.03] |

**Who plays is not shown to help on the judged seasons.** It passed the layer rule on 2021-22 and the fitting seasons, where the minutes are the ones actually played. The gain on the judged seasons is the scoring level and the pace-and-efficiency base. From February the gain over today's total is not clear of zero.

| Points missed (root mean square) | n | today | pilot | pilot blend | level only | new, alone | new blend |
|---|---|---|---|---|---|---|---|
| judged | 3,642 | 18.479 | 18.467 | 18.395 | 18.336 | 18.356 | 18.312 |
| 2025-26 | 1,213 | 18.837 | 18.796 | 18.747 | 18.785 | 18.721 | 18.665 |
| from 1 Feb | 1,500 | 18.534 | 18.559 | 18.475 | 18.457 | 18.513 | 18.438 |

Share given to the new total, fitted on the other judged seasons: .62 to .68 (pilot: .42 to .59). The switch uses .659.

## The second opening
The first judge run had a bug: the research code keyed players by numeric id, the name cleaner strips digits, and so no official "Out" mark ever matched in the fitting seasons' minutes. The parity check found it. The fix refit the who-plays weights; the layer decisions were rerun and the same layers were kept. Then the judged seasons were opened again. First run (`JUDGE_FIRST_RUN.json`): new blend 18.302, vs pilot blend -3.41 [-5.31, -1.46], who plays on top of level -0.61 [-1.95, +0.76]. The second run is the one above; it is worse, and it is the honest one for the code that ships.

## Diagnosis (pilot, 2017-18 to 2021-22, 5,829 games, miss 18.89, actual minus predicted +2.25)
| Cut | Finding |
|---|---|
| possessions or efficiency | share of squared miss: possessions .31, points per possession .80, cross -.10 |
| overtime | 311 games (5.3%), too low by 24.4; miss 32.3 against 17.8 elsewhere |
| scoring level | too low every season (+1.5 to +3.5); by month from -0.3 (Oct) to +4.5 (Feb) |
| absences, back-to-back, blowouts | no clear pattern in the lean |

The two largest causes, overtime and a lagging level, set the order. The block said the pilot runs high; in the re-run it ran **low** (-2.86 in 2022-23, -1.68 in 2024-25, predicted minus actual).

Misses on the judged seasons, before (pilot) and after (new, alone): miss 18.467 to 18.356; too low by 1.67 to 0.45; possessions share .334 to .336; efficiency .849 to .854; overtime games still too low by 21.3 (was 22.5). **Possessions are not predicted better than the pilot did.**

## What each layer added (2017-18 to 2021-22 leave-one-season-out / 2021-22)
| Layer | Miss | Kept |
|---|---|---|
| pilot, no overtime allowance | 18.892 / 18.548 | |
| + overtime allowance | 18.781 / 18.356 | yes |
| + 30-day league level and feedback on its own recent miss | 18.741 / 18.166 | yes |
| + who plays (tonight's players move pace and both efficiencies) | 18.559 / 17.966 | yes |
| + points built from parts, half and half | 18.544 / 17.979 | no: worse on 2021-22 (every full version was worse on both) |
| + rest (both; pace only) | 18.561 / 17.971; 18.561 / 17.979 | no |
| travel | not built (cut, as the block allowed) | |

Why the two failed: rest moves the lean by little (1.8 to 2.4 across 0, 1, 2 tired sides). Parts lose to the whole; that separate noisy rates compound is my guess, not tested.

Who-plays effects frozen at season start (as live does) instead of refit every 14 days: 18.623 against 18.559.

## The spread
A normal plus an overtime component, width rising with expected possessions (best log score of five on the fitting seasons, by a small margin). Chance of over, every half point 200 to 250:

| | lines outside 95% (of 101) | worst gap | mean gap |
|---|---|---|---|
| judged, new alone | 2 | .010 | .006 |
| judged, new blend | 0 | -.007 | .003 |
| 2025-26, new alone | 0 | -.024 | .011 |
| 2025-26, new blend | 4 | -.028 | .013 |

**This spread is scored, not wired.** The board still draws with the engine's own spread; the switch moves only the middle.

## Distance to Kalshi (863 games)
Miss: today 19.206, pilot blend 19.111, new blend 19.031, Kalshi 18.752. Mean points away from Kalshi's total: today 3.46, pilot blend 3.11, new blend 3.15 (closer than today, not than the pilot's).

| Month | n | points from Kalshi: today / new | miss: today / new / Kalshi |
|---|---|---|---|
| 2025-10 | 49 | 2.99 / 4.12 | 20.98 / 20.49 / 20.15 |
| 2025-11 | 84 | 3.18 / 3.10 | 19.37 / 19.35 / 18.11 |
| 2025-12 | 114 | 3.19 / 3.12 | 21.65 / 21.68 / 20.89 |
| 2026-01 | 123 | 3.98 / 3.23 | 18.97 / 18.59 / 17.87 |
| 2026-02 | 158 | 3.80 / 2.97 | 19.02 / 18.61 / 18.79 |
| 2026-03 | 239 | 3.49 / 3.13 | 17.51 / 17.53 / 17.71 |
| 2026-04 | 96 | 2.98 / 2.99 | 19.66 / 19.45 / 19.43 |

## Wiring
`nba_engine/total_v2.py`, called from `board_draws/box_sources.py` only when both `PM_NBA_WHO_PLAYS` and `PM_NBA_TOTAL_V2` are on. It moves the total .659 of the way from today's to its own; the margin is untouched. Anything missing leaves the total as it was and the row's stamp says why. Off: nothing is loaded. Reference file: `data/reference/nba_total_v2_2026_27.json.gz` (`export.py` writes it into this folder's `cache/`; copy it to `data/reference/`).

Ten games, live code against offline (`PARITY.json`): largest gap 0.007 points. On a Mac with a made-up 2,400-row season table: 1.6 s a game, about 25 MB over the load for a 15-game night. Not measured on the box.

## Not verified
- No box run, and never run end to end against the real raw stores.
- Team totals should follow through the engine's means; no team total was tested.
- The late re-price keeps the morning's correction.
- 5.5% of minutes did not match a player.
- Possessions are not yet fed to the player price or the rest-of-game price, so the block's "one game behind all three" is **not done**.

## Open
Who-plays weights are fitted on the minutes actually played. Fitting them on injury-report minutes (2022-23 on) may stop them over-reacting to noisier shares; untested.
