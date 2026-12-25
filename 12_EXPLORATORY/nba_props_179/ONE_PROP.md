# W179.2 step 2: one prop, end to end

Slate: 2026-01-14 games replayed one year later (the live filters refuse a row from the season their profile was built on), by
`scripts/nba_prop_slate.py`, through the box's own forecaster, shadow runner and filter supply. 220 rows. Player: Scottie Barnes, points,
`KXNBAPTS-27JAN14TORIND-TORSBARNES7-19`, row written 23:20Z, 40 minutes before tip. Quotes are made up (bid .48, ask .50).

| Step | Value | Where | State |
|---|---|---|---|
| Who plays | ten-man trailing roster; no injury report read | `pregame_shadow/nba_engine_props_forecaster.py` `roster` L131 | **LOST**: a listed-Out player stays on, his minutes are not shared out |
| Minutes | 34.3 (40-game average; last five 32.4, 36.8, 29.1, 43.2, 35.2) | same, L131-139 | **LOST**: used only to rank the ten, never as tonight's minutes |
| Mean | points 19.25 (plain trailing average) | `_mu` L141 | **LOST**: does not move with minutes or opponent |
| Distribution | team score from 4,000 game draws, split over the ten | `forecast` L172-177 | OK |
| Price | p_yes .427 at 19 | `forecast` L178 | OK as built |
| Label | `sport=NBAENG` | runner row | every step below that compares with `"NBA"` fails on it |
| Candidate | `nba_props`, leaf `NBA\|NBA_PLAYER_POINTS\|T3\|2\|na` (no earlier row, so no move) | `decision_trees/shadow_route.py` `candidate_fields` | OK (label fixed 12-24) |
| Prop filters | minutes flat · zone defence soft · pace mid · rest normal | `filters/nba_props.py` `prop_filters` | OK for this row (see counts below) |
| Matchup / archive filters | `no_filter_adapter:nbaeng`, 0 filters | `filter_supply.py` `for_row` L583 | **LOST** |
| Depth (lineup, referee) | nothing | `filter_supply.py` `depth_for_row` L508 | **LOST** (label); no runtime referee or lineup source either |
| PAM (player type) | routed to the NHL reader | `filter_supply.py` `_default_pam_inputs`; `nba_pam_inputs._context` L163 | **LOST** |
| Tree, v1 router | `NBAENG\|...` leaf, `leaf_not_in_map`, NO_BET | `shadow_route.py` `route_row` | logged only; this stream orders from the candidate, not v1 |
| Tree, candidate | RIDE, side no (`prop_arm:RIDE;leaf_arm:RIDE`, split `minutes_trend=flat`) | `nba_props_v2.json` | OK |
| Order | T3 takes 0.25-1.0 h; at 23:40 row h=0.33: passes. Cron runs :47, so a tip on the hour is 13 min out and a 0.25 h floor refuses it | `props_arm_orders.py` L233-241; `deploy/cron.props_arm_orders` | **LOST**: moved to :42 (18 min out) |

Across the 220 rows: minutes trend flat 160 / up 24 / down 36 (unknown 0); zone defence answered on 110, unknown on 110, all of
them rebounds and assists props where the filter is not defined; pace **mid on all 220** (a constant here, it cannot split);
rest normal 184 / rested 36 (unknown 0). Candidate: NO_BET 162, RIDE 43, FADE 15.

One silent failure found on the way: `make_props_supply` returns None on any exception, so a whole slate can lose its prop
leaves with no reason on the row (a 2025-26-dated slate did: `PITViolation`, profile season 2025).
