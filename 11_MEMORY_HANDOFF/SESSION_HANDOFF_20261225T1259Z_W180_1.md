# Session Handoff — 2026-12-25T12:59Z (W180.1 NBA: tonight's team and tonight's players)

<!-- session-meta
task_id: W180.1
tier: STANDARD
timestamp: 2026-12-25T12:59:00Z
commit: 8e49a39
one_line_summary: W180.1: NBA v2 prop price passes 3 of 4 stats (switch OFF); player worth on the team side not proven (weight 0).
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D4 (NBA)
gap_delta: offline prop RMS to Kalshi .1240 -> .1003 (PROPS.json); team 3.784 -> 3.471 at weight 0, not shipped (TEAM.json); nothing running changed
pattern_sweep: exploratory-isolation violations in my seven scripts; test_exploratory_isolation scans all of 12_EXPLORATORY, 549 passed
surface_delta: 0 crons/services/workflows; one new section and ledger in the existing NBA props runner, switch OFF
-->

## RESULT
Source: `12_EXPLORATORY/nba_180/RESULT_W180_1.md`. The halves split.

**Player price passes** (2025-26, 18,409 player-games, log loss against S): points -.01319, rebounds -.00593, assists -.00551 pass; threes -.00093 fails.

RMS to Kalshi, S -> v2 (1,464 quotes): all .1240 -> .1003; points .1419 -> .1004; rebounds .1112 -> .0885; assists .1156 -> .1054; threes .1156 -> .1102.

**Team side not proven:** -0.539 squared error [-1.127, +0.040], Holm p .14. Distance to Kalshi 3.784 -> 3.471 points. Players against team names: -0.628 [-1.061, -0.195], outside the declared rule.

Five biggest misses (v2 / Kalshi / happened): Ayton points 10+ .69/.32/yes; Holmgren threes 1+ .76/.41/yes; James assists 8+ .36/.69/no; DeRozan assists 4+ .58/.25/yes; DiVincenzo points 10+ .67/.34/yes.

## METHODS
Ridge credit to players, walk-forward, team-name control; one minutes function for both sides; negative binomial props. One declared version (SPEC e9ae5e5); it is the best of six the lead tried on these games, so the team interval flatters it.
LIBRARY: M2 player worth - test it against team names on the same rows; here players moved toward Kalshi and names did not.

## TO RUN
Nothing. No box key, no install.

## OPEN FOR THE WINDOW
- Turning `PM_NBA_PROPS_V2` on is a separate call (box memory is not green).
- `credit` is computed on the box each morning (season shifts ON) at weight 0; the late pass does not recompute it.
- Edited outside my list: `logging_switches.py`, `test_w142_2`, `test_w178_4`.

## NOT VERIFIED
Live player side matches offline only approximately (50 games: median gap 0, max .084). A traded player is missing from the new team until a box or lineup names them. ESPN name spellings, a game-day box run, box memory. `test_silent_arms_coverage` cannot load on this Mac's Python.
