# W183.5 - one line, many structures, one budget (SPEC, committed before any code)

## Expert sheet
- Discipline: structured products desk + portfolio risk (M8), joint results (M6), depth (M3), backtest validity (M10).
- Terms: view (the game's results in which today's picks win or lose together), structure (one thing that can be bought to express it),
  kept (correlation of a set's profit with the view's profit across the game's draws), bad night (worst 1% of simulated nights).
- Method: pick the smallest-tail set among sets that keep most of the view. Rejected: Kelly / log-growth over all structures (Decary 2025,
  https://jeffdecary.github.io/files/Decary2025_JMP.pdf, the nearest paper found; also arXiv:2603.26620, independent legs only): our price
  is not good enough to size on. No paper found that does expected shortfall over same-game structures; none better is claimed.
- Evidence standard: simulated 1-in-100 loss per unit staked, every book on the same draws. No result is read. Research only.
- Reference class: a book cut by the same joint it is scored on looks better than it is (M8: compare any cut with betting less).
- Failure modes here: (1) fewer bets mistaken for less risk; (2) choosing and scoring on one set of draws; (3) a missing link read as
  independence.
- Data: have mid and spread per ticker and horizon, measured same-game links for margin, total and many players. Lack: combo quotes, depth,
  past engine draws (the store keeps 3 days), three NBA legs, player legs on the hockey end game. Proxy: the copula in slate_exposure.

## Definitions
- **View** of a game: today's picks on it (ticker, side; from `choices/` through `one_machine.choose` when the files exist, else the old
  leaf map as in W173.5). V(draw) = sum over picks of (win - chance of winning). Direction only: flat stakes, no edge claimed.
- **Structures**: moneyline, main line, another line, team total (both sides of every open line); prop (only with a measured link to every
  game-line leg); two or three legs (priced by `board_draws/pairs.py`; refused with its reason); offsetting pair (two singles, phi <= -0.2);
  nothing. A combo has no venue quote in our data, so version 1 lists it and never chooses it.
- Each structure carries: price, our chance (only when engine draws are supplied, else blank), cost to enter (mid + half spread + taker
  fee), and its wins draw by draw, so its link to every other structure is read, not assumed.

## The declared rule (version 1; the only one judged; anything else run is listed in the RESULT)
1. Candidates: singles with cost in [0.10, 0.90] and positive correlation with V; the 40 highest.
2. Sets of 1 to 3 candidates, $1 each. A set may not hold two legs with |phi| >= 0.8 (same opinion once: at 0.8 the pair already has 90% of
   the variance of the same bet twice, (1 + phi) / 2).
3. kept(set) = corr(set profit, V). best = the highest kept. best < 0.5: choose nothing.
4. Among sets with kept >= 0.8 x best, take the least worst-1% mean loss per dollar (`quant/tails.py` is not fitted per game: three binaries
   give eight outcomes, no tail to fit; it is read on the night distribution as a second number). Ties: fewer legs.
5. Selection uses 4,000 draws on its own seed; scoring uses 20,000 other draws.
No constant above is fitted on results. None is moved after the first run.

Added while writing the code, before the first run (all make the set of choices smaller):
- A set never holds both sides of one market. A near-certain pair (phi <= -0.8, a "middle") is excluded with the same-bet rule: it parks
  stake where it cannot lose and would lower loss per unit staked without lowering the view's risk.
- A set holds at most one player leg (two player legs need a joint draw of the two; singles are drawn one prop at a time).

## One budget (`PM_ONE_BUDGET`, default OFF, log only)
For an order from any of the five streams (resting bids included): the open legs of its game across all streams; refused if phi >= 0.8 with
one of them (same opinion), or if the game's worst-1% loss after it passes `game_limit_usd` ($5, order_permit_tests.toml, unchanged) and
rises. It logs what one budget would have allowed. It never changes what is sent. Stakes only cut, Kelly 0.
Added when coded (nothing had been logged): an order the budget itself refused is not counted as open for the next one. Parlays have no
order stream among the five; a ticker that cannot be priced is logged `not_priced`.

## The bar, and how it is read
W173.5's nights (NBA and NHL game lines; NFL reported apart). Judged number: mean over nights of (1-in-100 loss / staked), night correlation
0.045. It must beat (a) the chosen set's stake spread evenly over all today's bets and (b) the `PM_SAME_GAME_DRAWS` cut. Fewer bets alone
does not count: (a) is per unit staked. Also reported: night correlation 0.15, mean cost paid to the venue, kept, bets a game.
Known limit: the joint that scores the choice is the joint that made it (same model, other draws). It can show the shape of risk, not profit.
