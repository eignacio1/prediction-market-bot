# Session Handoff — 2026-12-17T04:25Z

<!-- session-meta
task_id: W161.2
tier: STANDARD
timestamp: 2026-12-17T04:25:00Z
commit: 3911c19
one_line_summary: W161.2: market-anchored draws (exp-tilt anchor, point-in-time quotes, weighted pricer) built; engine acceptance still to run on box
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b) applied / D6 (market state + simulation joined)
gap_delta: none (core built and tested, no cell wired; held-out acceptance 8,688 legs / 99 games on stand-in draws @ result_w161_2_standin.json 2026-12-17)
pattern_sweep: weights threaded through every pricer in board_draws/price.py (leg, joint, combo); consumers enumerated by grep in src/ scripts/ 12_EXPLORATORY/ and their 244 tests pass; legacy pricers untouched (161.1's)
surface_delta: 0
-->

**Strategic decisions:** DECISION_LOG 2026-12-17 W161.2 (smooth-surrogate tilt, main-lines-only anchor, ESS floor, depth proxy).

**Built (library, nothing switched on):** `board_draws/quotes.py`, `anchor.py`, weights through `price.py` and `quant/sgp.py`; frozen interfaces unchanged. Result and tables: `12_EXPLORATORY/board_anchor/RESULT_W161_2.md`. surface_delta 0.

**Rates (99 games, stand-in draws):** infeasible 2 (stand-in shape artifacts), fallback_raw 0%, ESS median ~0.73n.

**161.3 anchor_fn:** `anchor(g, quotes_at(game_tickers, ts, max_age_s=5400, root=PRICE_ARCHIVE), decision_ts=ts, ess_floor=default_ess_floor(g.n), max_age_s=5400)`; use `r.w` only when `status == "ok"`, else price raw and flag. Fill ledger v2 from `ess`, `anchored_on`, `quotes_stamp`.

**Not verified / TO RUN:**
- Engine acceptance (NBA v4_pam, NFL): stores are on the box. Run `acceptance.py --draws module:fn` there (command in RESULT).
- Full suite not completed locally (py3.9 no `tomllib`; two tests hang); 244 consumer tests pass. CI must run the full suite.
- NHL counted by tip proxy only; no props archived; no combo quotes exist (stretch = 0).
- No SESSION_CLAIMS row was filed at session start.

**One thing pending:** run the engine acceptance on the box, then open the PR.
**Resume:** `git checkout session/20261217T013425Z-w161-2-anchor`
