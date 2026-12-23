# W173.1 SPEC: the NBA tree refit on 2025-26 (EXPLORATORY; committed before any outcome is joined)

## Expert sheet
1. Discipline: econometrics of policy trees on logged prices. Terms: arm, leaf, pooled lower bound, judge game, winner's curse.
2. Chosen: fixed leaf grid with hierarchical shrinkage (M1), held-out later games, one primary (M4), paired replay (M5; every arm's payoff is known, no propensity). Rejected: a searched tree (Athey & Wager, arxiv.org/pdf/1702.02896): at ~700 fit games the search adds winner's curse.
3. Evidence: 90% game-clustered interval, one look; detectable effect stated first. Reference: the serving map on the same rows, and NO BET.
4. Likely failures here: a leaf armed on a handful of games; a factor stamped after the quote; many leaves x 3 arms picked in sample (arxiv.org/abs/2602.08892).
5. Data: hourly and 1-minute touch prices, box scores, schedule, PAM records. Lacking: injury report as of the quote, shot zones, fills. Proxy: missed last game.
6. Search (10 min): nothing better for this question than a held-out, time-ordered score of a shrunk fixed grid.

## Games
2025-26 season, preseason excluded (from 2025-10-21) to the end of the playoffs. **Fit:** games dated before 2026-03-01. **Judge:** 2026-03-01 onward.
Start time: the Kalshi milestone store (`starts.json`), checked against the official tip in the sportsdataverse player box. No start = dropped and counted.

## Rows
One row = (game, market, time). Times: 24 h, 6 h, 2 h, 1 h before start; the quote is the last one at or before that time, at most 3 h older.
Kept when 0 < bid < ask < 1, ask - bid <= 0.10, favoured-side mid <= 0.98.
Markets per game: one winner (home team's ticker), three spread rungs, three totals, two team totals a side.

## Departures from the block, fixed now
1. **Rungs are chosen from pre-game information, not from `volume_fp`.** Lifetime volume includes in-game trading, which piles onto rungs near the final
   margin, so it picks rungs using the outcome. Instead: expected score from each team's last 10 games (points for, opponent's points allowed, +2.5 home
   margin). Spread: the expected favourite's rungs nearest |margin| - 9, |margin|, |margin| + 9. Total: nearest center - 15, center, center + 15.
   Team total: nearest expected points - 9 and + 9, each side.
2. **Last time is 1 h before start, not the last hourly quote.** The saved 1-minute candles stop 55 minutes before start.
3. **Volume is not a state variable** (the saved 1-minute candles carry none). Spread is an eligibility filter, not a leaf.
4. Team totals were first listed 2026-02-09, so the fit set has them for under three weeks.
5. Cached winner candles from the hourly set start about 8 h before start, so 24 h winner rows exist only where the 1-minute set covers the game.

## Arms and price
RIDE (favoured side), FADE (other side), FOLLOW (side the mid moved toward since the previous time, |move| >= 0.005), NO BET.
Taker at the touch, `money.fee(series, price, 100, at=<now>)/100`, held to settlement. In bins 5 and 6 (85-98c) RIDE is selling the longshot and
FADE is the pot of gold.

## Leaf grid and shrinkage
Family (winner, spread, total, team total) x time (24h = T1, 6h = T2, 2h = H2, 1h = T3) x favoured-side price bin
(2: 50-65c, 3: 65-80c, 4: 80-85c, 5: 85-92c, 6: 92-98c; 2 and 3 match the serving map) x move (na, down, flat, up).
Partial pooling down a tree, per arm: root -> family -> family x bin -> + time -> + move. Node statistic is the mean of per-game means; each node is
shrunk toward its parent with weight se^2/(se^2 + tau^2), tau^2 by method of moments per level. A leaf takes the arm with the highest pooled lower 80%
bound (two-sided, mean - 1.2816 sd) if that bound is above zero and the leaf has at least 10 fit games; else NO BET.

## Primary test (one look)
The whole routed tree on judge games: net per contract over all its bets, 90% interval, bootstrap clustered by game. Also reported: net per
opportunity (no bet = 0) and bet share.
**Detectable effect, stated before looking:** assuming a per-game sd of 25c and about 480 judge games, the standard error is about 1.1c and the smallest
effect seen with 80% power is about **+3c per contract**. The figure is recomputed from the fit games' per-game sd before the judge look.

Then, in order: (a) paired difference against the serving `leaf_map.json` on the same rows (T1, T2, T3 times only; H2 has no serving band; serving
MODEL_FADE leaves need an engine probability that does not exist here, so they are NO BET and counted); (b) betting leaves with >= 10 judge games,
one-sided p, BH q = 0.10.

## Candidate factor splits (seven; all from games before this one)
1. `lineup_out`: a top-8-minutes rotation player (last 10 games) did not play the team's previous game. Favoured side; either side for totals.
2. `rest`: `rest_leaves` rest@side; density@total for totals.
3. `venue`: favoured side home or road; for totals, road team on a back-to-back or not.
4. `pace`: both teams' last-10 possessions, tercile cut on fit games.
5. `three`: offence 3-point attempt rate plus the opponent's allowed rate, tercile (the box file has no shot zones beyond 2 vs 3).
6. `rotation`: players at 10+ minutes over the last 5 games, short (<= 9) or deep.
7. `pam`: `lineup_leaf` on the last-10 rotation (records written Nov 2026, dated to their effective date).

**Flip rule.** Within a leaf, for a factor value with >= 20 fit games, the arm may change if another arm's posterior (shrunk toward the leaf's) has a
lower 80% bound above zero and a higher mean than the tree's arm there. Two factors asking for different arms: the tree's arm stands.
Judged once: tree with splits minus tree without, per game, on judge games.

## Data budget
Cap 3,600 calls, one at a time, 1.0 s apart, 5 s wait and double gap for a minute on 429; stop at 60 minutes of pulling. Order: the judge playoffs'
winner and team totals (not cached), then fit spread and total games, round-robin by month, shuffled with seed 1731.

## Amendment 1 (still before any outcome is joined)
- **SE floor.** A node's standard error is at least sqrt(q(1-q)/G), q = mean price paid, G = games. Without it a 95c leaf where every favourite happened
  to win reads as certain.
- **Winner rows are seen from the favourite's side** (price, move), as the serving map does, so keys mean the same thing.
- **Factors at a row use only games that tipped 4 h or more before the row time**, so a 24 h row does not see last night's unfinished game.
- **Team totals:** the "favoured side" factors take the ticker's team.
- The map and the flip rules are written to disk and committed before the judge games are scored.

## Amendment 2 (expert review; before the fit or any judge outcome was run)
- A leaf keeps an arm only with **20 or more fit games** (was 10). The leaf tests on judge games still need 10.
- Factor timing checked: box factors use games tipped 4 h or more before the row; every PAM record's basis ends on or before its effective date.
- Known limit, not fixed (the pull is chosen): rung selection uses games through start minus 4 h, so for a 24 h row it can include a game after that quote.
