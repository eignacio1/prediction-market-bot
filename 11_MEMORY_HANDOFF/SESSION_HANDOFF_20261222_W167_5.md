<!-- session-meta
task_id: W167.5
tier: MICRO
timestamp: 2026-12-22T01:45:00Z
commit: 57a14bf
one_line_summary: W167.5: NBA props engine lost mostly on the player's mean; correction w167_5_nba_a gains on points and threes, still behind the mid
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b)
gap_delta: none in route (engine+ minus engine log loss: points -0.020 [-0.032,-0.007], threes -0.017 [-0.030,-0.004]; no stat beats the mid; 90 games, 12_EXPLORATORY/nba_props_shape/result_w167_5_nba.json)
pattern_sweep: blowout factor and Binomial(points//3) live only in nba_engine/joint.py; other sports' player layers not audited
surface_delta: 0 (no live component; default joint version unchanged)
-->

# W167.5 handoff (NBA player layer, Sonnet) — 2026-12-21

**Cause, per stat (share of the engine's log-loss miss that is the player's level, later dates):** points 85%, assists 82%, threes 75%, rebounds 41%. The input minutes were unbiased. The level was low because the layer gave absent teammates their share of the points, cut blowout minutes that trailing minutes already contain, and floored points // 3 before drawing threes. Shape is the smaller part (points are too narrow and have too few zeros; not fixed).

**Correction:** `w167_5_nba_a` in `nba_engine/joint.py` (`avail`, `blow_center`, `three_floor`), chosen on tips before 2026-04-02; default output unchanged.

**Re-score (same 3,814 rungs / 90 games):** corrected against uncorrected, pooled −0.011 [−0.018, −0.004]. It removes 39% of the points miss and 29% of the threes miss; assists and rebounds move inside noise. Every stat still routes to ride the market; rebounds keeps the engine shape as the filter / sizing input. Full table: `12_EXPLORATORY/nba_props_shape/RESULT_W167_5.md`.

**Not verified:** one end-of-season fortnight; the diagnosis was first run on both date halves and earlier waves had scored the later games, so this is a development result; no 2026-27 game; no injury report (`avail` uses missed-game streaks, points only); no live input builder sets `p_play`, so the version selected live today would apply only the other two fixes. `prop_shapes.py` not edited. No box step.

**Window:** nothing to run. If the version is wanted live, the input builder has to set `JointRoster.p_play` first.
