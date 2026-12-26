# Wave 183: concepts for Earl's review (not a wave, nothing here is sent)

**What changed since the plan of 17:43 PT.** The plan said: log a second choice, made on the shared game, beside each cell's own. That already exists (`board_draws/challenger.py`) and changes almost nothing.
- 345 of 365 choices in the serving tree look only at the market: price, move, spread, time. 20 read our price.
- 28 of 91 logging cells have no choices in that tree at all: every player prop, the NBA parlay, the hockey team total.
- W169.4 gave the tree the gap between our price and Kalshi's. 13,203 rows replayed, 0 routes changed: each cell learned alone and had too few games.

So joining a better game to these trees would move nothing. The trees have to ask the game, and learn together.

| # | Concept | What the bot does differently | What we own that goes in |
|---|---|---|---|
| 1 | **Finish the foundation.** Football's catches and yards follow the game; one test nudges all four sports | a better team price reaches every player and parlay | `follow_game`, the NFL player layer |
| 2 | **One tree that asks the game.** Same questions at every cell: how far are we from Kalshi, how sure are we, why (injury, pace, quarterback), do the other lines on this game agree | ride, fade, momentum, pot of gold or no bet is chosen with the game in view | engine-gap split (W169.4), reasons (W177), ladder coherence, spread of results |
| 3 | **Cells learn together.** What a cell learns is shared with its neighbours: same sport, same market, next strike, next band | a thin cell stops being "no bet" just because it is thin | `partial_pool`, `bayes_skill`, `variance`, `tails` |
| 4 | **The 28 empty cells get a tree.** Props, parlays, hockey team totals; NBA player price on the same minutes as the game | props and parlays stop being fixed at no bet or on their own model | NBA player price (180.1), the simulated game, `nba_props_v2` map |
| 5 | **One line, many structures.** For each view of a game: the side, another strike, a prop, a parlay, or nothing, picked together, knowing they win and lose together | one view of MIN v OKC becomes the best few structures, not 40 copies of one bet | parlay pairs (181.6), `sgp`, conviction, pot of gold runner |
| 6 | **Fills teach the tree.** Every night's fills, misses and costs update what each choice is worth | a choice that never fills or fills badly loses its place by itself | `fills`, `fill_decomposition`, `costs`, the order ledgers |

**How we will know:** nudge one game and count the choices that change, by sport and market. Today 20 of 365 could. The close shows Earl one real game.

**How it is likely cut.** 2 and 3 are one job (one terminal). 1, 4, 5 and 6 stand alone. The window does its own part first: the unread modules (S-15).

**Risks**
- A tree that asks more questions needs more games per answer. 3 is what makes 2 possible; without it this repeats W169.4.
- Learning on games we already used flatters us. Choices are fitted on old games and read on new ones, as before.
- Blocks 4, 5 and 6 must not wait on 2. They plug into the tree through one agreed format, which the window writes first.

**For Earl**
1. Who leads. Proposed: the new tree runs beside the old one for one full slate in each sport, then leads the demo orders. The old one keeps logging untouched for the frozen tests.
2. Anything here that isn't what he meant by fitting the pieces together.
