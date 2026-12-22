# W169.2 gate-1 audit (2026-12-21)

Gate 1 (II.10): a mechanism, positive paired net after costs, surviving false-discovery control across its own round.

## DESK-WHEN round (7 of 115 cells survive BH q=0.10) — all 7 pass
Source: `research_desk/rounds/20261222_DESK-WHEN.md`, commit be7620a (not on main when this was written).

| Cell, wait | Result | Pre-registration |
|---|---|---|
| NFL_TEAM_TOTAL/RIDE, 0-2 h | pass | H-DESK-LATE-1 |
| NBA_TEAM_TOTAL/FADE, 0-2 h | pass (candidate net still negative) | H-DESK-LATE-1 |
| NBA_TEAM_TOTAL/RIDE, 0-2 h | pass | H-DESK-LATE-1 |
| NFL_TEAM_TOTAL/RIDE, 6-24 h | pass (candidate net still negative) | H-DESK-MID-1 |
| NFL_GAME_TOTAL/RIDE, 6-24 h | pass (candidate net still negative) | H-DESK-MID-1 |
| MLB_TEAM_TOTAL/RIDE, 0-2 h | pass | H-DESK-LATE-MLB-1 (April 2027) |
| MLB_RUN_LINE/RIDE, 0-2 h | pass | H-DESK-LATE-MLB-1 (April 2027) |

"Net after fee and spread" is read as the PAIRED net (II.10 gate 1), not the candidate's own net.

## 12-22 backfill net read (box result 20261222T042642Z_exec_backfill_net_read) — no cell passes
The backfill has no paired baseline; the test is net as taker above zero. p is two-sided, normal approximation from the cell's 95% interval. Sealed rows are not in it.

| Cells checked | BH q=0.10 survivors |
|---|---|
| 4 by arm | 0 (smallest p 0.174) |
| 36 by family and arm, as taker and as taker plus sure-rest | 0 |
| 79 leaf cells readable in the box log | 0 (smallest p 0.089) |

**NHL_PUCK_LINE / RIDE: fail.** Net +0.0575 [+0.0056, +0.1048], 166 games, 286 fills: p 0.023, but the first of 36 cells needs p 0.0028. It is one cell of many. Hypothesis parked for R&D; the cell keeps logging.

**Not verified: the leaf cells past the box log's 55,000-character cut.** Box key `desk_confirm_gate1_read` runs the same control over every cell. A leaf that survives there gets its own pre-registration then.
