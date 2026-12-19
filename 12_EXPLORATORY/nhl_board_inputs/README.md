# W163.5: NHL board inputs (GG-2090)

Code: `src/prediction_market_bot/nhl_engine/frozen.py` (fit, artifact, `UpcomingRows`), `board_draws/box_sources.NhlBoxSource`. Artifact: `models/nhl_engine_board_v1.json` (+ `.sha256`).

| File | What |
|---|---|
| `fit_frozen.py` | the one-time fit, off the box: `python3 fit_frozen.py <exp_output/NHL_EVENTS>` (70 s locally) |
| `parity.py` | row_for vs the one-shot frame (exact) and the cost of a two-season history |
| `slate_report.py` | one slate through the real producer: rates, snapshot used per game, whether the named starter moved the rate |
| `PREREG_DRAFT_NHL_FIT_WINDOW_1.md` | the fit window, for Earl |

## Evidence (local; the box number is the close line)
- Fit: 5,248 regular-season games, 2022-2025; sha256 `49d949c64b88...`; p_home_ot 0.523, tie_odds 1.474, k = inf (Poisson).
- Exact parity: 47 finished 2026-27 games, max abs diff 1.3e-18 over 25 feature columns.
- History cost: lam diff sd 0.066 / max 0.18 per side, mean about 0 (early-season, the worst case).
- Named-starter GSAx == the previous-starter proxy's quantity to 1e-9 (tested).
- Slate (11 games, 20,000 draws, dry run, **local macOS**): 11 built, `skipped {}`, 8.7-9.8 s, peak RSS 154-156 MB, 61 KB per game. The box measures its own.
- Muse 2026-12-15 slate: every game used the `2026-12-15T22:00:00Z` snapshot; confirmed starters with a GSAx value moved the rate (`snapshot_confirmed`); likely-but-unconfirmed starters are
  labelled `snapshot_expected_unconfirmed`.
