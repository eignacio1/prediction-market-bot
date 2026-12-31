# W189.2: player cells and hockey team totals ask the shared game

Committed before any code. Shadow only: no order, no install, Kelly 0, $0.

## Expert sheet

**Who I am for this block:** the head of player props at a sportsbook.

- **Would reject:** a player whose points tree and team tree read two different games; a tree that leans on a man who is out.
- **Would ask first:** what minutes is this price standing on, and when were they known?
- **Would expect:** points + rebounds + assists priced on the joint draw, never as a sum of three prices; a scorer market that counts the
  man's own scores only; a teammate ruled out moving the others' prices and the team lines in the same draw of the game.
- **Would distrust:** a gap between our price and Kalshi's read as money. Kalshi has been closer than us on every player test so far.

**Methods:** M2 (engine, availability), M9, M10. Failure modes checked at close: look-ahead, double counting, unregularized player means,
equal-share redistribution, a test that asserts what is always true, two engines giving two numbers with one shown.

## Diagnosis (done before this file)

- W183.3 gave these cells choices that ask only `price`. A better player price changes no decision.
- The shared game is saved per game (`board_draws`), one file, players and team lines on the same draw index. `price_leg` prices any leg.
- "Out" already enters the game: NBA `who_plays.compose` (official report or posted lineup sets the man to 0), NFL `nfl_who_plays` behind
  `PM_NFL_WHO_IS_OUT`. Nothing downstream of the saved game needs to know a man is out: his draws are not there.
- Two writers: the board run (`board_draws/challenger.run`, every sport) and the older shadow runner (`shadow_route.router_fields`, which
  already calls the socket and passes no draws).

## The 23 cells

| cells | n | which draw answers | writers |
|---|---|---|---|
| `nba_player_points`, `_rebounds`, `_assists`, `_threes` at T1, T2, T3 | 12 | the man's stat in the saved NBA game | board run; older runner |
| `nba_player_pra` T1 | 1 | points + rebounds + assists summed on one draw index (joint) | board run; older runner if it writes the row |
| `nfl_player_pass_yds` T1; `nfl_player_rec_yds` T1, T2; `nfl_player_receptions` T1, T2; `nfl_player_rush_yds` T1, T2 | 7 | the man's stat in the saved football game, re-centred on our own margin and total | board run |
| `nfl_player_anytime_td` T1, T2 | 2 | the draw's `TD` stat (to be checked by hand: own scores only) | board run |
| `nhl_team_total` T1 | 1 | the team's goals in the saved hockey game | board run |

**A cell enters `COVERS` only when a real saved row answers through it.** The result names each cell that did not and why.

## When a row does not answer (`pick` NO_BET, `lean` side null)

`no saved game` · `saved game too old` (made more than **36 hours** before the row; a slate's games are built the same day) ·
the pricer's own reason (man not in the game, stat not drawn, too few games decide the line) · football re-centring failed · no two-sided
quote (price of ours kept, no lean).

A band only the older runner writes (NBA T2, T3) answers from whatever saved game is on the box within the age limit.

## The part

`decision_trees/game_path/players.py`: price from the saved game (`ctx["draws"]` when the writer holds it, else `line_answers._game`, one
game at a time), `gap` = our price - mid, `gap_se`, the cell's choice asked with `price` and `gap`, `lean` after the Kalshi fee each side pays.
It never reads the row's own `model_p` or `engine_p`. Ties within 1e-9 are no side (GG-2212).

## The trees

New files under `decision_trees/choices/game_path/` (the loader globs one folder, so today's choices files and today's `choice` fields
are unchanged). Leaves split by gap, then price. Arm numbers from the 2025-26 quotes of `nba_props_tree_182`, fitted before 183's split
date (first 70% of dates), each with its standard error clustered by date and its game count. **Every pick is NO_BET.**

**Stated limit, ahead of the result:** those quotes carry only the old model's price (`v2`). No past season of shared-game player prices
exists. The gap leaves are therefore sized with `v2` standing in for our price, marked `stand_in` in the file. They say what a gap of that
size has been worth, not what this engine's gap is worth. Football and hockey leaves are borrowed and marked borrowed. PRA has no quotes of
its own and borrows too.

## Checks

1. Both writers give the same `game_decision` for one ticker, minute and saved game.
2. A man ruled out, then in (one NBA game, one football game, same seed): teammates' leans and the team lines with them.
3. Today's fields byte-identical with `PM_GAME_PATH` off and on.
4. 20 rows a sport by hand: our price from the raw draws by counting, lean by arithmetic.
5. Rows answered of rows where the saved game holds the man (bar: 95%); reasons for the rest; leans changed when our price moves 3 cents
   and when the game is pushed.
6. Peak memory of the board run with the part on.

No outcome of any 2026-27 NBA player prop is read.
