# W184.2 spec: every proven gain on together, one bundle a sport (written before any code or score, 2026-12-28)

## Expert sheet
**Seat:** release lead at a pricing desk. Rejects ten changes at once with no way to see which moved the price, and a release with no way back.
- **One declared bundle a sport**, listed below before scoring. No searching over subsets; a sport that misses the bar drops the switch that hurt and says so.
- **Old beside new, never in place:** a second pass at the same `as_of` (so the same seeds) into its own draws root and ledger. Differences are the switches only.
- **One way back:** one switch, `PM_BOARD_SECOND_PRICE` (default OFF). The second pass is the only reader of the bundle file.
- **Don't re-prove** a filed held-out result. Measure only a combination nobody has measured. A line a switch can't move is "unchanged", not a pass.
- **A number is scored on the server's usual case**, not the research case: the box prices NBA with no injury report.
- **Failure modes checked:** double counting (two terms on one total), a switch that is inert without another, a second pass writing into the first pass's files, clashes hidden by "on" being measured one at a time.

**Bar (from the block):** in each sport the bundle beats none-on on at least one thing it moves and is worse on none. "Worse" means a 95% interval clustered by date entirely on the wrong side.

## Switch table (off today, with a passed result)
| Switch | Changes | Needs on first | Could double-count with | Memory (Mac unless said) | In? |
|---|---|---|---|---|---|
| `PM_NBA_TOTAL_V2` | NBA game total | `PM_NBA_WHO_PLAYS` | season shifts' form (both move the total) | +25 MB | **IN** |
| `PM_NBA_PACE_FOLLOW` | NBA players' points, rebounds | `TOTAL_V2`, `WHO_PLAYS` | the team-points follow (it replaces it, never on top) | two numbers a game | **IN** |
| `PM_NBA_NO_REPORT_PRICE` | NBA price before the report | `WHO_PLAYS` | `TOTAL_V2` on the total | not measured | **IN** |
| `PM_NFL_TEAM_FOLLOW` | NFL rush yds, pass yds, pass TD | none | usage shares (on) | games table read once | **IN** |
| `PM_NFL_OWN_CENTRE` | a second price column, NFL | none | nothing (never the price or a choice) | challenger only | **IN as a logged second price** (not proven) |
| `PM_NHL_ENDGAME` | NHL goal spreads, totals | none | `SHAPE_V2` (period tilt already inside) | about +0 (281 v 290 MB) | **IN** |
| `PM_NHL_PLAYER_DRAWS` | NHL player prices (none today) | none | end-game pairs (refused by code) | 147 MB with low mem | **IN** (approved, was waiting for room) |
| `PM_NHL_PLAYER_USAGE` | NHL player rates by position, role | `PLAYER_DRAWS` | none | 290.5 of 300 MB on the box 12-25 | **IN** (approved, was waiting for room) |
| `PM_NHL_SHAPE_V2` | periods linked | none | inside `ENDGAME`; its goal link is not used when `ENDGAME` is on | | OUT: no-op in this bundle |
| `PM_NBA_PROPS_V2` | player prices | | | | OUT: another runner reads it |
| `PM_NFL_SEASON_STAKES` | Week 18 | | | | OUT: its table is being rebuilt |
| `PM_SAME_GAME_DRAWS` | order stakes | | | | OUT: cuts stakes |
| `AVAILABILITY` (NBA, NFL), `PERIODS`, `ROSTER_MOVED`, `NFL_STARTER_FIX`, `NFL_ENGINE_V3`, `NBA_V4`/`_PAM`, `NHL_SCRATCHES`, `PROPS_CONTEXT` | | | | | OUT: no filed held-out pass for the board price |
| `SHOT_MATCHUP`, `NHL_WHO_PLAYS` | | | | | OUT: failed |
`PM_BOARD_LOW_MEM` is on in the second pass (it changes memory, not numbers; checked by the same-draws test).

## The three pairs
1. **Season form × `TOTAL_V2`: no double count.** `nba_total_182/judge.py` judged the blend against `ship` = engine total + 1.005 × form, and the code moves
   today's total (form included) .659 of the way. The pair is what passed (-6.12 [-8.96, -3.25] squared points). About a third of form's total shift survives; that is the fit.
2. **`NO_REPORT` × `TOTAL_V2`: not measured, and it is the server's case.** With no report and `NO_REPORT` off, who-plays returns nothing, so `TOTAL_V2` and
   `PACE_FOLLOW` do nothing. With it on, they act on a game where nobody is ruled out. **Measured here.**
3. **`NHL_ENDGAME` × player pairs:** the code refuses them until measured on these draws. Single player lines are priced. Player draws must leave the game arrays unchanged (tested).

## What is scored
| Sport | Moves | None v all |
|---|---|---|
| NBA, report in | margin unchanged; total; points, rebounds | filed: `nba_total_182`, `one_game_183` |
| NBA, no report | margin; total; player points, rebounds | margin filed (`nba_181` MORNING); **total and players measured here**, 2022-23 to 2024-25, 2025-26 beside |
| NFL | rush yds, pass yds, pass TD; game lines unchanged | filed: `one_game_183` |
| NHL | goal spreads, totals | filed: `nhl_182` endgame; hockey outcomes checked against box scores first |

No-report total: none = the fallback total (ratings + matchup shifts, no season pieces); all = the who-plays blind total + season pieces, moved .659 toward the new
total model with nobody ruled out (its `level` column, the nearest saved proxy). Player stats follow each side's expected points (`follow_game`), so the proxy leaves
out minute shifts from the lineup factors; said in the result.

No judged season is opened for a new choice: nothing is fitted here. No game from 2026-11-01 on is used.
