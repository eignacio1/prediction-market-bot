# W184.5 spec: one parlay ticket priced both ways (written before any code or score)

## Expert sheet
- Discipline: same-game parlay pricing. Terms: leg (marginal), link (dependence), joint, hold/markup, correlation lift.
- Method: Gaussian copula with one link per pair type on the market's leg mids. Rejected: our simulated game as the price (older engine, its own legs; W113.3 teammate link wrong).
- Evidence: log loss on the same tickets against results, night-clustered 95%; fitted earlier, judged later; fees in money results.
- Reference class: all NBA 2025-26 quoted legs (60 min props, 1 h game lines), tickets drawn by rule, not the tickets people chose.
- Failure modes here: one night's blowout counted as many tickets; a link that is really who-buys-what; legs' quotes older than the lineup news.
- Data have: 2025-26 quotes and results, W114 engine pair joints, public tickets. Lack: injury reports Jan-Apr (GG-2174), football/hockey prop quotes. Proxy: W181.6 history links for them.
- Search: copula dependence matters where all legs are high-threshold, [arXiv 2611.10152](https://arxiv.org/pdf/2611.10152); books reprice legs with their own link model, [Caesars guide](https://www.caesars.com/sportsbook-and-casino/in/betting-guide/same-game-parlay); no published copula-v-book calibration for teammate legs found.

## Fair price, overpay, and the three ways ours can be wrong
- Fair price of a ticket = chance every leg hits. A buyer's overpay = price paid + fee - fair. A seller's edge is the overpay less what the sale costs.
- Wrong leg: a marginal is off. Wrong link: marginals right, joint of a pair off. Wrong combination: pairs right, three legs off.

## Tickets (fixed rule, no result used)
- Legs: NBA 2025-26. Player points/rebounds/assists/threes at 60 min before (`nba_props_tree_182/quotes.json.gz`, bid>0, ask<1, spread <= 10c, player played: a sit-out voids the leg). Game lines from `line_choices_183/rows.csv.gz` band T3 (1 h before), same width rule.
- Two sets, both drawn per game (seed = 1845 + the game code), each leg's side YES or NO by coin, kept at a mid product of 0.15 to 0.60, 40 of each size per game. **Priceable** (primary for the bar): every pair has an accepted link, so `pairs.price` would not refuse it (in NBA that is points, rebounds, assists only). **Wide** (beside): any legs; a pair with no accepted link is multiplied. Never on one ticket: two strikes of one player's stat, two of moneyline and spread, two totals, two totals of one team. Per night: 40 cross-game tickets of each size, one leg per game.
- Outcomes checked: prop settle against `actual > strike`; mismatches counted and dropped.

## Three prices, plus one that splits leg from link
- A: product of market mids. B: market mids with `pairs.LINKS` (accepted only; fitted on 2022-25, so all of 2025-26 is held out). C: our simulated game: engine leg chances (`v2`, `p`) with engine links (mean tetrachoric link per pair type from `w114_joint_rows`; other pairs independent). A replay of each night's draws was not run. D: market mids with engine links (splits C's leg miss from its link miss).
- Declared price = B. Bar: B's log loss beats A and C, 95% upper bound below 0 by night, 2-leg; 3-leg beside it. Brier, mean price v hit rate, same-game and cross-game, and each pair type reported.
- Power: from prices alone (no results), the smallest difference 2 and 3 legs can see is computed and committed before scoring (`power.py`).

## Step 3: why teammates' points are linked on tickets and not in our table
Tests, all reported: (1) every last-season teammate points pair, both-hit minus mid product, on market mids; (2) the same at 4 h quotes (news arriving after the quote moves both teammates together); (3) by leg price and by stars out; (4) public pairs by side chosen; (5) public pairs counted once per player pair and once per game.
Refit only if (1) differs from the table's link with a 95% interval excluding it. Then one version: links fitted by likelihood on market mids, games to 2026-01-31, partial pooling; judged on 2026-02-01 on; accepted only if it beats the current table there. It lives apart from `LINKS`, behind `PM_PARLAY_LINKS_V2` (OFF). Nothing is fitted on public tickets or on any game from 2026-11-01 on. Football and hockey: not refitted (no season of quotes).

## Step 4: buy, sell, pass
- Rule: buy when B minus (price + fee) >= 1c; sell the other side when (price - B) - fee >= 1c; else pass. Fee 0.07 p (1-p) (`run_parlay_log.py`'s own; NOT verified for combos). Longshots (price under 10c) reported apart.
- 2-3 legs: last season's tickets at product plus the markup real 2-4 leg tickets paid (W181.6 `overpay.json`; no result read). That price is modelled, not traded. Real traded returns for 2-4 legs: W169.1's published table, cited, not re-read.
- 8+ legs, real prices and results: the tickets 183.3 already read, read again here and said so.

Amended before any code or score: the first draft kept only tickets `pairs.price` does not refuse, which would have dropped every game line without saying so.

## Power, from prices alone (`power.json`, committed before any score)

If our market links are the truth: **2 legs, priceable** (26,995 tickets, 173 nights): against multiplying the expected log-loss gap is 0.00044 and the smallest gap seen 0.00055, so this comparison is **under-powered** (prices differ 0.66c on average); against the simulated game 0.0101 expected, 0.0040 seen, powered. **3 legs, priceable** (18,280, 168 nights): against multiplying 0.00001 expected, 0.00017 seen, **cannot be told apart**; against the game 0.0110 / 0.0058. Wide set 2 legs against multiplying: 0.00004 / 0.00013, cannot be told apart.
