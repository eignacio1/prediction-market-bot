# SESSION HANDOFF — W161.4 — 2026-12-17

<!-- session-meta
task_id: W161.4
tier: STANDARD
timestamp: 2026-12-17T09:00:00Z
commit: 01bc0a8
one_line_summary: W161.4: correlation atlas (NBA, NHL, NFL) realised vs draws, ranked by parlay price impact; versioned corrections w161_4_nba_a (copula, marginals identical) and w161_4_nfl_a (shared passing factor, unwired); NHL and NBA latent-scale routes closed
gg_touched: GG-2155, GG-2091, GG-2092, GG-2093
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b) cross-reference / cluster components applied; D6 parlay structure
gap_delta: NBA same-player reb x ast parlay-lift error -2.16c [-2.85,-1.49] -> +0.30c [-0.39,+0.97]; pts x ast -1.49c -> -0.03c [-0.70,+0.61] (428 held-out games, source 12_EXPLORATORY/joint_structure/result_heldout_nba_w161_4_nba_a.json, 2026-12-17). NFL QB att x WR1 rec -4.90c [-6.53,-3.31] -> +0.26c [-1.24,+1.86] on a proxy board (2024-25). No pillar number moves until a producer passes the id and the NFL combo pricer sums over the factor nodes.
pattern_sweep: mid-rank vs randomised PIT on discrete stats (found here: it alone moved an NHL gap from +0.03 to +0.10); swept src/ scripts/ 12_EXPLORATORY/: no other consumer compares realised PITs with draw ranks (quant/sgp.phi is a 0/1 leg phi, not a normal-score corr). NOT swept: W110.4 / W113.3 / W114.4 covariance numbers (Pearson, top 3), which are not comparable to these.
surface_delta: 0 (no cron, service, runner, install; versions are selectable ids, default unchanged)
-->

**Strategic Decisions This Session:** none for the operator. Window-level calls made and why: (1) dependence is compared in the Gaussian-copula metric with a randomised PIT on BOTH sides (mid-rank on one side manufactured gaps); (2) a correction must leave every marginal untouched or it is not published: the NBA latent-scale refit and the NHL `s_share` knob both broke marginal Brier on held-out and are closed (H-W161.4-NBA-LATENT, H-W161.4-NHL-SHARE, parked for R&D); (3) the NBA fix is a reordering (copula), which cannot move a marginal.

**Built (my files only):** `nba_engine/joint.py` (`cop` field, `_cross_stat_copula`, `VERSIONS`, `params_for`), `nba_engine/board_draws_nba.py` (`joint_version` on `build_game_draws` and `BoardDrawsCache`; the stamp names a non-base version), `nhl_engine/player_layer_v1.py` (`s_share` knob + `LAYER_VERSIONS` with base only), `nfl_engine/player_layer.py` (`PASS_FACTOR_VERSIONS`, `factor_nodes`, `player_leg_prob(..., z=)`), `tests/test_w161_4_joint_versions.py` (11 tests), `12_EXPLORATORY/joint_structure/` (atlas_lib, atlas_nba / nhl / nfl, nba_inputs, nhl_inputs, fit_nba / fit_cop / fit_nhl, report_nba / report_nhl, stretch_crossgame, `RESULT_W161_4.md`, `result_*.json`), GG-2155..GG-2093.

**Headline (full tables in `RESULT_W161_4.md`):** ranked by parlay price impact the gaps are NFL QB x receiver (4-5c, layer is conditionally independent; yardage legs disabled), NBA rebounds x assists (2.2c) and points x rebounds (1.8c); the NHL skater layer is within 0.03 of realised and the NHL gaps that matter are in the team / period layer (GG-2155, not my files). `w161_4_nba_a`: team scores byte-identical, marginal Brier difference exactly 0 on 41,928 legs; rebound x assist and points x assist lift errors spans 0; points x rebounds overshoots (+1.10c). Not fixed: player points x team points (+1.88c) and teammates' points (-1.48c) (GG-2091). Stretch: same-night cross-game dependence ~0 except NBA totals +0.045 [+0.015, +0.077] (GG-2093).

**Parlay families priced from corrected structure now:** none in service. NBA same-player pairs of rebounds / assists / points are priced from corrected structure for any board built with `joint_version="w161_4_nba_a"`; no producer passes it. NFL needs the combo pricer to integrate over `factor_nodes`.

**TO RUN (window):**
1. After 161.2 pushes `board_draws/anchor.py` + `quotes.py`: wire the ticker list in `atlas_nba.anchor_weights`, then `PYTHONPATH=src python3 12_EXPLORATORY/joint_structure/report_nba.py <nba cache> w161_4_nba_a <out> --anchor`. Needs `nba_all.pkl` rebuilt by `atlas_nba.py <NBA_EVENTS raw> --cache`: ~4 min, reads `~/PredictionMarketEvidence/data/exp_output/NBA_EVENTS/raw`. The anchored repeat was NOT run.
2. 161.3: pass `joint_version` through the producers when the window decides to log a corrected board beside the base one (default stays `base`).
3. NFL: re-run `atlas_nfl.py` on the real `board_v2` draws and add a paired interval to the QB marginal Brier before `w161_4_nfl_a` is enabled anywhere.

**Not verified:** (a) full test suite: not run (this env: Python 3.9 lacks `tomllib`; 3.11 has a pyarrow / NumPy mismatch). Ran the 123 test files that import nba / nhl / nfl engines, board_draws, player_layer or joint: **1,073 passed, 1 error** (`test_silent_arms_coverage.py`, `tomllib` import, unrelated to this change); CI must be green before merge. (b) The NFL atlas uses a proxy board and a trailing-8 rate; the real `board_v2` and the layer's shrunk rate were not run. (c) The NFL factor is not integrated in any pricer, so no NFL price has moved; its QB marginal cost (+0.0019 Brier) has no interval. (d) NHL lineups are the last-10-game box lines, not tonight's; the assist split p0 = 0.10 is an assumption (events carry no assisters); `pp_share` is a toi^2 heuristic. (e) NBA means for TRAIN games are in-sample for the means model; the held-out 428 are not. (f) 161.1's `_break_ties` hunk in `board_draws_nba.py` is not in this branch (it is theirs; merge will touch the same file near `build_game_draws`). (g) GG ids 2090-2093 were taken above the highest seen (2084) to avoid a clash with 161.1 / 161.3; the uniqueness check passes here, re-check after merge. (h) The claim script tried `git pull --rebase` then `push origin HEAD:main` and stopped on my unstaged files: nothing reached `main`; the claim row is a local commit on this branch.
