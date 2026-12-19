# PREREG DRAFT: the NHL engine's frozen training window for the board producer (W163.5, GG-2090)

**DRAFT FOR EARL. NOT FROZEN.** Drafted 2026-12-18. **Last reviewed:** 2026-12-18. A pre-registration change is Earl's: this file freezes only when he approves it by name.
No 2026-27 row, price or outcome was read to write it. The artifact it describes (`models/nhl_engine_board_v1.json`, canonical sha256 pinned in
`tests/test_w163_5_nhl_inputs.py`) is committed and frozen under Hard Rule 4 regardless: it is a challenger input (Kelly 0, no order).

## 1. What is fixed
| Item | Value |
|---|---|
| Store seasons read | 2021, 2022, 2023, 2024, 2025 (labels are start years: 2025 = 2025-26). **2026 (2026-27) is never in the fit.** |
| xG burn-in | 2021 (shots only; no GLM row) |
| GLM / dispersion / OT-share / tie-odds rows | regular-season games of 2022-2025, finished, with a play-by-play: 5,248 games (last puck drop 2026-04-17) |
| xG models carried | `2025`: logistic fit on shots of 2021-2024; `2026`: fit on shots of 2021-2025. Season t is always scored by a model that never saw t. |
| Period shares | regulation goals by period, regular season 2021-2025 (0.294 / 0.348 / 0.358) |
| In-season level recalibration (`model.level_adjust`) | **off** (needs the current season's results; stamped `level_adjust: off`) |
| Refit | never in production. A refit is a new artifact id (`nhl_engine_board_v2`), a new pin and a new draft of this file. |
| `k` | measured infinite (non-positive home-away goal covariance): the independent Poisson. `goals.fit_dispersion` documents this as a measured outcome, not a default. See GG-2155 for the joint-structure correction line. |

## 2. What the box does at run time (no refit)
Reads the two store seasons it keeps, scores shots with the carried xG models, folds finished games (puck drop + 4 h <= as_of) into the team-game table, appends a zero placeholder row at the tip,
runs `inputs.game_features`. Measured on the 47 finished 2026-27 games in the local store: the row equals the one-shot frame over the same seasons to 1.3e-18; the two-season history (no 2021-2024) moves a
side's goal rate by sd 0.066, max 0.18 (mean about 0), against the full-history pipeline the fit assumed. That gap is the cost of the box keeping two seasons; it shrinks as 2026-27 accumulates.

## 3. Pre-registered modal outcome of the next look
The first look is the on-box dry run (games written > 0, no `nhl_inputs_not_on_box`), then the existing board challenger rows. Modal: draws build for every scheduled game with both teams in the store; skips
are `game_not_in_schedule` (the box schedule lags a day) and nothing else. No score is read below its judged n.
