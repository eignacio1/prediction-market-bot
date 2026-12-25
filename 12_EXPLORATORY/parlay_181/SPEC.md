# W181.6 SPEC: parlay price, two to four legs (EXPLORATORY; written 2026-12-25 before any count, pull or score)

## Expert sheet
- Discipline: same-game parlay pricing (dependence between binary legs). Would reject: multiplying legs that share a game; a link on top of wrong singles.
- Terms: link = Gaussian-copula (tetrachoric) correlation between two legs' YES events; cents = joint probability minus the product, per $1 contract.
- Method: one rho per (sport, stat pair, same player / teammates / opponents), maximum likelihood on history with each leg's own frequency. Rejected: constant lift over the product (breaks at Frechet bounds, moves with line height); t copula (nothing to set its tail).
- Evidence: leave one season out, game-clustered 90% interval against multiplying. Reference class: retail SGPs, priced with margin and weak correlation.
- Failure modes here: (1) lines in history unlike lines bought; (2) who is picked (only players known before the game, zeros kept); (3) a wrong single hiding in the joint.
- Web (2 searches, under 10 min): nothing better for this question. arXiv 2611.10152 (Gaussian copula on one NBA player's box stats, log loss against independence) supports the form; the rest was consumer guides.
- Data: nflverse 2021-25 and NBA event store (have); historic Kalshi leg prices for history (lack; proxy: pre-game trailing frequency).

## Population
Lead number re-measured first: 2-4 leg parlays in `w169_1_public_combos.jsonl.gz` (field `y` never read), those in one game, and pair instances by (sport, stat pair). PROT counted apart.
The twenty pairs = the twenty (sport, stat pair, relation) with most instances in non-PROT same-game parlays, hockey left out (GG-2155: refused).

## Links in life
- Seasons: NFL REG 2021-2025, NBA regular season 2022-23..2024-25. All before the 2026-11-01 seal.
- A leg's history rows: player-games with at least 4 prior games, player known from prior games, zero-stat games kept when the player played. Line = the lines people bought for that series, weighted by how often bought.
- A leg's pre-game p = its trailing frequency at that line, shrunk; used only to bucket. The marginal in the likelihood and in judging = the realised frequency of its (series, line, p-bucket) in the seasons being scored (the "real frequency").
- Team legs (ml, spread, total): p bucket from closing lines (NFL `games.csv`); NBA from trailing team margin and points.
- Shrink: `quant/variance.partial_pool` toward the family (stat-type pair x relation). Error: game bootstrap, shown in cents at the median bought (pA, pB).

## Draws against life
NFL: frozen player layer, base and `w166_2_nfl_a`, on the same player-games; 2021-24 (inside its 2019-24 fit) and 2025 shown apart; W166.2 chose that correction on 2025.
NBA: saved W161.4 2025-26 results only, no rebuild; unmeasured pairs read "draws not measured".

## Judge, once
- Ours = the link table rho fitted on the other seasons. Against multiplying. Same marginals for both.
- Two legs: log loss of the four-cell outcome, mean per parlay, paired difference ours minus product, `cluster_bootstrap` by game, 90%.
- A pair is ACCEPTED iff at least 200 games and the upper bound of the difference is below 0. Otherwise REFUSED, however small its link.
- Three and four legs: built only from accepted pairs (pairwise rho, nearest valid matrix), scored on log loss of "all legs hit", same interval.
- BAR: pooled over accepted pairs the difference's 90% interval is wholly below 0; each of the twenty pairs has a status and a number.
- Acceptance picks pairs on the same held-out scores that are then pooled, so the pooled figure is optimistic; it is also shown over all twenty pairs.

## What the buyer pays (description only, no result read)
Kalshi leg mids at the trade minute (`w171_2_pull.candles`, 0.33 s apart) for same-game, fully parsed, non-hockey 2-4 leg parlays.
Price paid + taker fee against ours and against the product, by legs, sport and type; game-clustered. PROT apart, approximate, only if time remains.
