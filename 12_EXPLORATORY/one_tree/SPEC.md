# W174.1 SPEC: is any game-line price wrong in a way that repeats? (EXPLORATORY, written before any code or score)

## Expert sheet
1. Discipline: econometrics of betting-market efficiency. Terms: favoured price = max(mid, 1-mid); touch = ask (YES) or 1-bid (NO); mid bias = payoff - side mid; leaf = price band x time.
2. Method: 12 fixed leaves, game-clustered means, BH 10% on fit, sign check on judge. Rejected: a fitted price-outcome regression (Mincer-Zarnowitz slope) as the decider: a curve can fit while no tradable band pays, and it hides which price is wrong.
3. Evidence standard: a leaf passes only with BH q 0.10 on fit AND net > 0 on judge. A survivor is a candidate for a forward test, never a finding (these rows were scored once in Wave 173).
4. Reference class: Kalshi takers lose on average and longshots most ([Burgi, Deng, Whelan](https://www2.gwu.edu/~forcpgm/2026-001.pdf)); calibration shifts with time to close ([Moshrefi](https://arxiv.org/abs/2607.14430); [Le](https://arxiv.org/abs/2602.19520)). Nothing found that pools game lines across sports under FDR control.
5. Failure mode A: correlated strikes and winner/spread/total of one game counted as independent games. Guard: cluster by game.
6. Failure mode B: four files define times, quotes and filters differently and the difference reads as a bias. Guard: one filter for all, sport agreement tested before pooling.
7. Failure mode C: a leaf where every favourite won has SE near 0 and passes by itself. Guard: SE floor sqrt(q(1-q)/games), unfloored shown beside it.
8. Have: NBA, MLB, NFL quotes and results. Lack: NHL rows (raw files were in a removed worktree), depth, queue position. Proxy: W173.4's average saving for a resting order.

## Data (repo only; no pull)
- NBA `tree_refit_nba/rows_w173_1.csv.gz`, MLB `tree_refit_mlb/quotes.csv.gz`, NFL `tree_refit_nfl/nfl_rows.csv.gz`. Factor columns are not read.
- NHL is left out and said so. All games are before 2026-11-01, so no frozen forward population is touched.
- One row = contract x time. 24h = NBA T1, MLB hrs 24, NFL T1. 6h = NBA T2, MLB hrs 6, NFL T2 (7.75 h). Last hour = NBA T3 (1 h), MLB hrs 0 (last quote before start), NFL T3 (55 min). NBA H2 and MLB hrs 2 are dropped and counted.
- One filter for all three: 0 < bid <= ask < 1, ask - bid <= 0.10, favoured price <= 0.98.

## Leaves and arms (named now; nothing is added after seeing results)
- Favoured price [.50,.65), [.65,.80), [.80,.92), [.92,.98] x time 24h, 6h, last hour = 12 leaves. mid = .50 counts YES as favoured.
- ride = buy the favoured side. fade = buy the other side. follow = buy the side the mid moved toward since the previous of these three times on the same ticker, |move| >= 0.005; no previous quote = no follow bet (so 24h has none).

## Prices paid (per contract, side bought)
- touch: payoff - (ask or 1-bid) - taker fee (`money.fee`, today's table, 100 contracts).
- resting: touch + 0.50c (W173.4 pooled post-then-take against take at 6h, worst queue bound [0.35, 0.64]; generous here: part of it is waiting, resting alone was about 0.28c).
- mid: payoff - side mid, no fee. Says whether there is a bias at all.

## Split and test
- Games of each sport in date order are paired; a coin seeded 1741 sends one of each pair to fit, the other to judge.
- touch and resting: `bet_rules` BH10 unchanged (leaf's best arm, p x arms tried, BH 10% across the leaves; 20 games and 60 rows minimum), SE floored. Pass = BH on fit and mean > 0 on judge.
- mid: ride and follow, two-sided, BH 10% across leaf-arms on fit, judge must keep the sign (fade is ride's mirror).
- Sports: per leaf-arm, Cochran's Q on the three sport means (game-clustered SE), fit games, BH 10% across leaf-arms. A rejected leaf-arm is not passed as pooled: the sport that stands apart is named and the rest shown without it.
- Yardstick: one arm on every row, per sport and pooled.
- If no leaf passes at the touch: hypothesis "a state-only rule on game lines pays a taker" is closed and parked for R&D, with the smallest effect it could have missed: (z(1 - 0.10/12) + 0.84) x SE per leaf-arm, 80% power.

## Gate
`decision_trees/evidence_gate.py`: pure, wired to nothing. In: the leaf's games, mean, spread (game-level SD), the family's other leaves, tonight's games with an open bet. Out: allow or no bet, with the reason. BH 10%, 20 games minimum, one bet a game, fails closed on bad input.

## Not claimed
No forward result, no fill evidence, nothing about props, parlays, in-play or NHL.
