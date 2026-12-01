<!-- session-meta
task_id: W136.3
tier: STANDARD
timestamp: 2026-12-01T06:00:00Z
commit: see PR
one_line_summary: W136.3: NFL engine v3, a play-by-play simulation conditioned on forecast weather and matchup inside the draws; flag OFF; EXP-NFLD1-001 pre-registered
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D1 NFL (weather, matchup), D3 NFL
gap_delta: none today (flag OFF); weather 0 -> 1, matchup 0 -> 1 and D3 +1 once the operator turns PM_NFL_ENGINE_V3 on
pattern_sweep: n/a (no defect fixed); swept src/ for other callers of total_shift / apply_to_means: none
surface_delta: +1 module, +1 params file, +1 default-off env flag; no cron, service or workflow
-->

# Handoff W136.3 - NFL board v3 (weather and matchup inside the draws), flag OFF

## What the existing modules did (from code)
- `board_v2`: kernel-weighted library of past (margin, total) plus an exponential tilt that pins the market spread and total as medians. No plays, so nothing for weather or matchup to act on.
- `weather_factor.py` / `weather_forecast.py`: forecast guard and exposures. `total_shift` and `apply_to_means` are **never called**; weather reaches the trees only as categorical leaves (`nfl_splits.py`, `filters.py`).
- `matchup_cross.py`: point-in-time crosses; again only categorical splits. `player_layer.py` does not exist for NFL.

## What v3 changes
`nfl_engine/board_v3.py`: 130 plays per half; weather and matchup move the pass-call, sack, interception, completion, fumble logits and the yardage banks. Neutral and conditioned runs share draws (CRN); the anchor tilt is solved on neutral and applied per draw, so the shift survives anchoring. `price_game` returns board_v2's `price_board` untouched when the flag is off or no conditions are given.

## Inputs and as-of rules
Forecast weather only (12 h lead, realised refused, kappa-scaled 0.756 / 0.887 / 0.368); MatchupBook crosses from earlier games; market spread and total at decision time; dome zeroes weather. Coefficients frozen (`v3_params.json`, fit 2013-2025 by `fit_params.py`). $0.

## PREREG, judged n, first look
`12_EXPLORATORY/nfl_d1_engine/PREREG.md`, HYPOTHESIS_DOCTRINE row EXP-NFLD1-001. Primary: v3-conditioned vs v3-neutral per leaf, net after costs; secondary vs v2; calibration last. Judged n **595 games per leaf** (3c, SD 0.5, 15 rows per game, ICC 0.3). **Not reachable in 2026.** First descriptive look end of 2027 regular season; first judged look when a leaf reaches 595 games.

## Peak memory
**78 MB RSS, 125 s** for 16 games x 20,000 draws, local Mac (`slate_memory.py` under `/usr/bin/time -l`). Not measured on the box.

## D1 NFL before / after
Before: weather 0, matchup 0. After: unchanged while the flag is off; 1 and 1 once on. `distance_to_optimum_d1_manifest.json` not edited.

## Checks
`tests/test_nfl_board_v3.py` (10) and `test_nfl_board_v2.py` pass. Flag-off sha256 equals v2. Simulated wind effect -2.4 per +10 mph vs history -2.1 +/- 0.9.

## NOT verified
- Nothing is wired into `shadow_route.CANDIDATES` or the live pricing path: v3 has no caller yet. Turning it on needs the caller and the operator.
- No box run; no box memory figure; the box CPU cost (about 8 s per game) is untested there.
- Cold effect is about 2 se too strong against history; overtime is a coin; no two-minute logic.
- Remaining 2026 NFL schedule not re-read; row count after flag-on is an estimate.
- CI not yet seen at the time of writing.
