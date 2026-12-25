# W180.1 RESULT: tonight's team and tonight's players

**Last reviewed:** 2026-12-25. Declaration: `SPEC.md` (e9ae5e5, before any new score). Numbers: `TEAM.json`, `PROPS.json`,
`PARITY.json`, `MINUTES_CHECKS.md`, `SLATE.md`. Measure: DEPTH D4 (NBA). Ships: weight 0 (team), switch OFF (props). Kelly 0, no orders.

**The two halves split.** The player price passes. The team side is closer to Kalshi but not proven.

## Team side: NOT PROVEN, closer to Kalshi

Squared margin error against the same fit without player worth, leave one season out, 2022-23 to 2024-25, 4,855 games,
95% bootstrap by date, Holm over 2. Detectable size printed first: 0.834 (players), 0.642 (team names).

| version | change | 95% | p / Holm | by season 23, 24, 25 | ruler to Kalshi (2025-26, 896 games) | result RMSE 2025-26 |
|---|---|---|---|---|---|---|
| without worth (179.1) | | | | | 3.784 | 14.298 |
| **players** | -0.539 | -1.127, +0.040 | .07 / .14 | -.20, -.54, -.88 | **3.471** | 14.256 |
| team names | +0.089 | -0.353, +0.540 | .70 / .70 | | 3.674 | 14.283 |

Players against team names directly: -0.628 [-1.061, -0.195], outside the declared pass rule (not corrected, not a pass).
The shipped weight is 0. A later switch-on is a joint refit (form .573, stakes .767, home back-to-back -2.299, away 2.497,
credit .502), not .502 added to the shipped weights. The setting is the best of six the lead tried on these games
(SPEC lists all six), so the interval flatters it. Largest worth: Brandon Miller 1.89, Trey Murphy 1.55, RJ Barrett 1.45,
VJ Edgecombe 1.34, Lauri Markkanen 1.29, Kon Knueppel 1.21, Kawhi Leonard 1.20 points.

## Player price: PASSES, three of four stats

2025-26 once: 18,409 player-games, 1,265 games, 2,235 rows with a missing star. Fit 36,540 rows. Log loss against S (the best
comparator on every stat), 90% interval by game, Holm over 4.

| stat | plain | C2 | S | v2 | v2 - S (90%) | |
|---|---|---|---|---|---|---|
| points | .42918 | .40959 | .40782 | .39463 | -.01319 [-.01567, -.01072] | pass |
| rebounds | .40108 | .40173 | .40027 | .39434 | -.00593 [-.00715, -.00471] | pass |
| assists | .36171 | .36113 | .35937 | .35387 | -.00551 [-.00652, -.00450] | pass |
| threes | .44721 | .44756 | .44475 | .44382 | -.00093 [-.00208, +.00023], Holm p .19 | **fail** |

Minutes miss (mean absolute): season average 4.91, v2 4.62. With no missing star the minutes are identical to the shared
function (max difference 0.0). The plain price rebuilt here equals the stored one (max difference 0.0, all four stats).

**Distance to Kalshi** (RMS probability to the mid, 1,464 quotes, 0 unmatched). Beside the verdict, not part of it.

| stat | plain | C2 | S | v2 |
|---|---|---|---|---|
| all | .1400 | .1242 | .1240 | **.1003** |
| points | .1910 | .1421 | .1419 | .1004 |
| rebounds | .0994 | .1116 | .1112 | .0885 |
| assists | .1099 | .1157 | .1156 | .1054 |
| threes | .1075 | .1152 | .1156 | .1102 |

The live code gives no price before a report or lineup exists. Split that way: games with a report at tip-240 (n=1,226) S .1204,
v2 .0980; games without (n=238, priced offline, live would not) S .1413, v2 .1115.

**Five biggest misses** (v2 against Kalshi, what happened; minutes expected / played):

| quote | v2 | Kalshi | happened | minutes |
|---|---|---|---|---|
| Deandre Ayton points 10+, 02-20 | .686 | .320 | yes | 27.4 / 27.5 |
| Chet Holmgren threes 1+, 01-11 | .755 | .405 | yes | 29.9 / 31.7 |
| LeBron James assists 8+, 04-21 | .356 | .690 | no | 32.1 / 39.2 |
| DeMar DeRozan assists 4+, 01-18 | .575 | .245 | yes | 35.8 / 34.9 |
| Donte DiVincenzo points 10+, 03-01 | .668 | .340 | yes | 30.1 / 35.7 |

## One table of minutes: the checks

Ten trades and ten long absences are in `MINUTES_CHECKS.md`. Of 59 long absences, 1,130 of 1,243 missed games had play
probability under 0.1. A traded player is off the old team's table from its next report or box, and is **not listed for the new
team until a box or lineup names them** (the history has no transaction log). So "the rating moves the day a star is traded" is
met live only when the lineup feed names the player; offline it is not met for the first game.

## Live against offline, 50 games of 2025-26

| | compared | median gap | 95th | max | within .01 |
|---|---|---|---|---|---|
| team credit term (points) | 50 games | 0 | .013 | .029 | 90% |
| prop probability | 403 quotes | 0 | .021 | .084 | 91.3% |
| prop minutes | 403 quotes | 0 | .62 | 2.25 | 93.3% |

**The team side matches; the player side does not match exactly.** Likely causes, not isolated: live roles come from last season
only, departures and arrivals are learned from the current box, opponent counts come from the box and not play-by-play.
176 quotes were unpriced live: 120 no report or lineup (or no tip), 33 old-format tickers, 20 name not matched to one rotation
player (diacritics suspected in the test's synthetic names, not verified), 3 listed out.

## Built and where

| | |
|---|---|
| `nba_engine/player_credit.py` | tonight's minutes (one function, both sides), player worth, the `credit` season piece, weight 0 |
| `nba_engine/props_v2.py`, `pregame_shadow/nba_engine_props_v2_forecaster.py` | the v2 price; runner section `_run_v2`, ledger `PREGAME_SHADOW_EXP047_V2`, `PM_NBA_PROPS_V2` OFF |
| `data/reference/nba_player_worth_2025_26.npz`, `nba_player_credit_2025_26.json`, `nba_props_v2_2025_26.json` | season-end state |

`PM_NBA_SEASON_SHIFTS` is ON on the box since 12-25, so after merge the credit term is computed there at each morning build and
written into the season "why" line; at weight 0 no price moves. The late pass does not recompute it: a late scratch moves the
who-plays factors but not the credit term. Old prop prices are unchanged (their three files are not edited).

## Not verified

- ESPN's live name spellings and whole-number minutes against these files.
- The v2 price on a game day on the box: the 12-25 dry run here wrote nothing because no report existed yet (expected).
- Box memory and run time with the switch ON.
- 2025-26 is not fresh to the program (176.4, 179.2 and S were all checked on it).
- 111 offline rows did not match a name in the minutes table and fell back to the season mean.
- Fit seasons for width: no 2022-23 rows are built by `score.py`, so r and the minutes spread use 2023-24 and 2024-25 only
  (the SPEC said three seasons). PAM families are "unknown" for the fit rows of 2023-24.
- Timing differs: team side reads the report at tip-60, props at tip-240. Play rates in `prior_2026.json` come from 2025-26.
- All seven scripts write inside `nba_180/` only (caches in the untracked `cache/`); the export files are copied by hand to
  `data/reference/`. A full rerun after that change reproduced the three reference files byte for byte.
- No test of a bet: the block asked for none.

## Edits outside the listed files

`decision_trees/logging_switches.py` (the new switch must be in `LOGGING_KEYS` or the runner never sees it);
`tests/test_w142_2_nba_pam_inputs.py` (key list; five challenger calls became six); `tests/test_w178_4_season_shifts.py`
(the `credit` weight).
