# Session Handoff — 2026-12-18T23:00Z

<!-- session-meta
task_id: W164.2
tier: STANDARD
timestamp: 2026-12-18T23:00:00Z
commit: 91fb460
one_line_summary: W164.2: anchor(player_rungs=True) puts player-rung tilt in the pricing core; replay equals 163.2 to 1e-8; PR #820
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b) applied / D6
gap_delta: replay max |dp| 1.0e-8 vs engine_rung on 2856 rungs (result_w164_2_replay.json @ 91fb460); joint ESS median .22, 13/30 games fall back at 10% floor
pattern_sweep: grep "anchor(" src scripts tests -> only run_board_challenger.make_anchor_fn (game lines, unchanged) and tests; no defect fixed
surface_delta: 0 (env switch PM_BOARD_PLAYER_RUNGS default OFF; no cron/service)
-->

**Strategic Decisions This Session:** one row logged (joint player anchor not switched on until ESS cost is decided).

**Deliverable:** `anchor(..., player_rungs=False)` in `board_draws/anchor.py`; `challenger.anchor_fn_from` (+ switch `PM_BOARD_PLAYER_RUNGS`, default OFF); `tests/test_w164_2_player_rungs.py` (11); `12_EXPLORATORY/props_anchor/` (replay_nfl.py, RESULT_W164_2.md, result_w164_2_replay.json). Challenger only; no order, Kelly 0, no install.
**Measure moved:** DEPTH D5(b) applied / D6 — the player-rung tilt 163.2 measured is now in the pricing core, one joint draw set for lines, ladders and parlays.
**Interface:** `anchor(g, quotes, *, decision_ts, ess_floor, max_age_s, player_rungs=False)`; False is byte-identical (pinned by a test and the untouched 161.2 / 161.3 / 160.1 suites, 99 pass). True adds a smooth statistic per quoted player main rung (tightest two-sided band) to the same dual; the surrogate is an exact lattice step on integer draws.
**Replay (report only):** vs 163.2's `engine_rung` on its 30 held-out games, max |Δp| 1.0e-8 over 2,856 rungs (RECYDS 1,178 · REC 821 · RSHYDS 486 · PASSYDS 371), 0 above 1e-6; 623/623 ladders ok.
**ESS cost:** one ladder median .91 of draws (p5 .43); all ladders of a game jointly median .22 where it holds, **13/30 games fall back to the raw engine at the 10% floor.** The joint anchor on a full prop board needs more draws, a lower floor, or ladder selection before it is switched on — decision for the next block / operator, not made here.
**Not done / TO RUN:** NBA stretch — no `props_parlays_score_read` engine draws are readable from this machine (box-only). TO RUN on the box after tonight's run: point `replay_nfl.py`'s loop at the NBA draws (same `anchor(..., player_rungs=True)` call, NBA keys are Kalshi codes already) and read the same three tables. Production wiring: `scripts/run_board_challenger.py` `make_anchor_fn` still anchors game lines only; swap it for `challenger.anchor_fn_from(...)` (file not owned here). NFL adapter keys players by nflverse id, the core by Kalshi code (wiring gap, GG to file).
**Needs #819 checkout to rerun the replay** (`--w163 <its 12_EXPLORATORY/nfl_props_shape> [--records <its collected jsonl dir>]`); #819 is unmerged.
pillar: DEPTH. surface_delta: 0 (no cron / service; one env switch default OFF). pattern_sweep: only `anchor(` callers are `run_board_challenger.py` (game-lines, unchanged) and tests.
