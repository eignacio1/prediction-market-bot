# Handoff — W161.2 market-anchored draws (2026-12-17)

**Built (library, nothing switched on):** `board_draws/quotes.py` (Quote, `quotes_at` over PRICE_ARCHIVE, `quotes_from_candles`, `project_consistent`), `board_draws/anchor.py` (`anchor`, `select_main`, `default_ess_floor`), weights through `board_draws/price.py` and `quant/sgp.py` (weighted helpers only added). Frozen interfaces unchanged. Result: `12_EXPLORATORY/board_anchor/RESULT_W161_2.md`.

- vision_pillar: DEPTH D5(b) / D6 (market state + simulation joined) — core exists and is tested; not yet wired into any cell, so D6 count is unchanged (0 new cells wired).
- gap_measure: held-out legs scored 8,688 on 99 admissible games (NBA 65, NFL 34), source `result_w161_2_standin.json`, 2026-12-17. gap_delta: acceptance on ENGINE draws not yet run.
- pattern_sweep: weights threaded through every pricer in `price.py` (leg / joint / combo); legacy pricers (`nba_engine/sgp_price`, `combo_price`) untouched (161.1's).
- surface_delta: 0 (no cron, service, workflow; scripts are exploratory). No RUNTIME_REGISTRY entry needed.

## What the 161.3 runner should pass as anchor_fn
`lambda g, decision_ts: anchor(g, quotes_at(tickers_of_game, decision_ts, max_age_s=5400, root=PRICE_ARCHIVE_DIR), decision_ts=decision_ts, ess_floor=default_ess_floor(g.n), max_age_s=5400)`; read `status`: use `r.w` only when `ok`, else price raw and flag `anchor_status`. Fill ledger v2 fields from `AnchoredDraws`: `anchor_ess=ess`, `anchor_on=anchored_on`, `quote_ts=quotes_stamp`. Price anchored with `price_leg(g, leg, r.w)` (output then carries `ess`).

## Residual / fallback rates (99 games, generic-shape draws)
infeasible 2/99 (1 NBA, 1 NFL; both stand-in shape artifacts), fallback_raw 0% at ESS floors 5/10/25%, projection adjustments recorded as `proj:<ticker>` residuals. ESS median 0.72–0.75 of n.

## Decisions I made that the window should know
1. The tilt exponent is a sum of smooth normal-CDF surrogates of MARGIN and TOTAL (never a step indicator), with a fixed-point correction so the TRUE leg p lands in the band. Pure linear-in-(margin,total) tilts cannot meet 3-4 band constraints. Team totals are not anchored (held out).
2. NFL ties: `residuals["info:tie_mass"]` is reported when an ML leg anchors; GG-2084 (OT settlement) untouched.
3. Archive `Quote.depth` = traded volume (proxy; documented), not book depth.

## Not verified / TO RUN
- **Engine acceptance not run** (2026-27 NBA/NFL feature stores are on the box). TO RUN (box, outside 16Z–04Z): `PYTHONPATH=src python3 12_EXPLORATORY/board_anchor/acceptance.py <PRICE_ARCHIVE> <coverage.json> --draws <module:fn> --out ...` where fn(game dict: sport, suffix, tip, decision) -> GameDraws (NBA via `BoardDrawsCache`, v4_pam as_of = decision). Regenerate coverage.json with `coverage.py`.
- NHL counted with a tip PROXY (61 admissible-shaped events), not scored; props not scored (none archived); stretch: 0 combo quotes exist in PRICE_ARCHIVE.
- The 2 infeasible games are diagnosed: stand-in shape artifacts (see RESULT). Kalshi settlement taken from `result`, not contract text.
- Full suite NOT completed locally: Python 3.9 lacks `tomllib` (pre-existing collection error in test_silent_arms_coverage / test_w143_5_disk_rate), and test_generate_project_state and test_mc_forward_projection hang or crawl on this machine (unrelated). Incident rule instead: every consumer of the changed modules was enumerated (anchor/quotes/price/sgp callers: nba sgp_price, combo_price, board_draws_nba, mlb joint_board, nfl draws_adapter, challenger, arm_sizing, run_board_challenger, calibrate_w160_2a, sgp_correlation) and all 244 tests that import them pass. CI must still run the full suite on the PR.
