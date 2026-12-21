# Muse plan, week of 2026-12-22 (SW-11). Every job maps to what reads it in the bot

**Last week (12-16 to 12-22):** 18 recurring runs, no credit stall, 26% of the weekly limit. Gaps:
- the goalie snapshot ran too early (63-80% confirmed);
- Saturday NFL inactives missed Chicago;
- the NBA lineups in RotoWire format were refused by the bot's intake: no game_id, and statuses it did not know;
- zero queue work.
**This week (revised 15:48 PT, a ramp, not a jump):** 32 runs.
- **Protected:** 26 snapshot runs, the proven cost.
- **Measured:** 6 heavy runs (4 roles, 2 queue), scheduled early in the week.
- **Wednesday:** Earl's usage reading. At 50% or below, add heavy runs; above it, hold.
- **If heavy runs look costly,** they stop first; snapshots never do.
- **Next week:** about 45, priced from the measured costs.

| Job | Runs / week | When (PT) | Read by (bot) | What it serves |
|---|---|---|---|---|
| NHL starting goalies | 7 | daily 3:30 PM | decision_trees/filters/nhl_depth.py; NHL board producer inputs | NHL game lines |
| NBA confirmed lineups, with game_id | 7 | daily 3:45 PM | nba_depth S3; NBA producer availability | NBA props (rebounds earns) |
| NBA referee crews | 7 | daily 10:00 AM | archive_intake/nba_refs.py | NBA ref feature |
| NFL inactives, every game window | 5 | ~90 min before each kickoff window | reader being built (Wave 167) | NFL props (receiving earns) |
| NFL practice / injury reports | 3 | Wed / Thu / Fri 4:00 PM | reader being built (Wave 167) | NFL player availability |
| NFL receiving roles (depth chart / role changes, 8 teams per run) | 4 | Tue / Wed early in the week (2 each) | NFL player layer prior (Wave 167) | NFL receiving props and same-game parlays |
| Queue tickets: only those tagged NFL receiving, NBA rebounding or PAM | 2 | Tue, Wed | archive intake | the stats where the engine earns |
| STATUS / heartbeat housekeeping | 0 | folded into the snapshot runs | the window's daily check | keeps the counter honest |
| **Total** | **32** (7+7+7+5+3+4+2 = 35, minus 3 NBA ref runs on days with no games) | | | |
