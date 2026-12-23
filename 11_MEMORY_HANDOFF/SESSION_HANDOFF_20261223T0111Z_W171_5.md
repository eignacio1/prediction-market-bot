# Session Handoff — 2026-12-23T01:11:24Z

<!-- session-meta
task_id: W171.5
tier: MICRO
timestamp: 2026-12-23T01:11:24Z
commit: 6513f74
one_line_summary: W171.5 pooled PAM+rest routing did not beat market-state routing, NBA 2025-26: -0.57c/game [-1.32,+0.21]; parked.
gg_touched: none
adr_touched: none
plan_deliverable_moved: no
vision_pillar: DEPTH
gap_measure: D5(b)
gap_delta: none (no factor shown to change a route for the better; 12_EXPLORATORY/nba_depth_pool/result_w171_5.json)
pattern_sweep: n/a (no defect fixed)
surface_delta: 0
-->

## RESULT
Source: `12_EXPLORATORY/nba_depth_pool/result_w171_5.json`, rules in SPEC.md (d38d816, before any outcome join).
- Known-leaf share: 100% (PAM side and total, rest side and total; 519 games, 294 judge).
- Depth minus base, net per game: **-0.57c [-1.32, +0.21]**, detectable 1.10c. Depth net +0.34c [-0.77, +1.44]; base +0.92c [-0.01, +1.85].
- Arms changed: 29 of 182 cells; 25 to a real bet, 4 to no bet.
- PAM alone -0.52c [-1.25, +0.23]; rest alone -0.11c [-0.42, +0.18].
- Gains above +0.21c ruled out on this look; a forward test for half of that needs about 33,400 games. No prereg drafted.
- H-DEPTH-NBAPOOL-1: hypothesis closed, parked for R&D.

## METHODS
M2 point-in-time rotation and PAM effective dates; M4 `partial_pool` per (family, tier), one primary test, game bootstrap; M5 same rows.
Checked: look-ahead (rotation games start at least 4 h before the quote; arms fitted to 03-17 only), rungs of one game clustered, family
count (one primary, two labelled secondary), moneyline outcomes against the 397-game file (0 mismatches).

## TO RUN
None.

## OPEN FOR THE WINDOW
None.

## NOT VERIFIED
- No independent recompute of the headline number.
- PAM x rest interaction not tested (deviations add); shot zone left out.
- `recorded_at` ignored (records written November 2026): EXPLORATORY.
- Judge games are not fresh: W153.6 and earlier depth blocks read 2025-26.
- Box scores from sportsdataverse (ESPN refused); 7 of 2,462 team-games differ from the other store.
- Theoretical taker fills; no size or book depth.
