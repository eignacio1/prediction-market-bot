# W179.2 — NBA player props: one prop from tonight's news to a placed demo order, and four filters proved first

## Expert sheet
- Discipline: player-prop pricing (the desk rule: minutes first, then rate per minute, then everything else).
- Terms: tonight's minutes = expected minutes given who the last injury report (4 h or more before tip) lists Out; rate = stat per minute, shrunk; engine price = the props forecaster's ladder (team draws split by trailing-average shares), which reads no injury report; log score = mean Bernoulli log loss over a fixed line ladder.
- Method: one multiplicative term per filter on the engine mean, `log mu = log mu_engine + b * x`, `b` fit per stat on 2023-24 and 2024-25, frozen to disk, then 2025-26 scored once. Rejected: a tree or boosted model over all filters at once (cannot say which filter earned it, and the block asks per filter); refitting the engine (frozen EXP-047 constants).
- Evidence: one primary per filter, game-clustered, Holm across the four.
- Reference class (this repo): who-is-playing closed 40% of the NBA engine's gap to Kalshi (W177.1); shot matchup moved rebounds -.013 and points/threes nothing (W177.6); PAM means added nothing on winners.
- Likely failures: look-ahead (actual minutes, later injury news, season-to-date including tonight); a population picked on what happened (W177.6 used 15+ minutes actual: not repeated here); traded players read as Out (voided W177.6's first score); the matchup counted twice (it is already in the team total); a filter that only answers "unknown".
- Have: NBA event store 2022-23..2025-26 (player box, shots, officials, schedule), injury reports 2023-2026. Lack: 2026-27 free throws and shot locations on the box; any runtime source for referee assignments; PAM point-in-time before 2025-11-01.

## Filters and the term each one gets
- (a) minutes: expected minutes = least squares on fit seasons of (season mean minutes, last-5 mean minutes, vacated minutes of Out teammates split by the player's share, vacated minutes at the same position). Rate = prior stat per minute, shrunk to role with a prior strength fit on fit seasons. x = log(rate x expected minutes / engine mean).
- (b) opponent profile: x = log(what the opponent allows / league), previous season plus this season's earlier days, shrunk: points = expected points per shot by zone and its attempt mix; threes = 3PA allowed; rebounds = missed shots available against it; assists = assists allowed per made basket.
- (c) player type: shot-diet type (midrange / spacer / rim / balanced) from earlier shots only, with position G/F/C; x = type dummy. PAM archetype cannot be fit (no past-season records).
- (d) crew: x = mean over tonight's three officials of each one's earlier-game residual (game total for points and threes, rebounds, assists), shrunk. No runtime source exists: even a pass stays OFF.

## Judge (frozen before 2025-26 is scored)
- Population: 2025-26 player-games in the forecaster's top-10 rotation (4+ prior games on the team), not listed Out at the 4 h report, who played. Same rows for every arm.
- Arms: B0 = engine mean. B1 = B0 + (a). (a) is judged B1 against B0. (b), (c), (d) are each judged B1+filter against B1 (minutes first, so a filter is not paid for proxying minutes); each against B0 is reported, not a verdict.
- Price of a line: negative binomial around the mean, dispersion per stat fit on 2023-25, identical for every arm. Lines: points 10/15/20/25, rebounds 4/6/8/10, assists 2/4/6/8, threes 1/2/3/4. This stands in for the engine's draws.
- Primary (one per filter): per player-game log loss averaged over the four stats and their lines, arm minus its baseline, game-clustered. Earned = mean below zero and Holm-adjusted p < .05 over the four. Per stat: reported with intervals.
- Money (only for an earned filter): smallest detectable net per bet stated first; then public Kalshi 2025-26 quotes before tip, side = the arm's preference, net after the fee, game-clustered. Strike read from the market's floor_strike, never the ticker suffix.
- Expected result: (a) earns it clearly; (b) rebounds only, too small to carry the four-stat primary; (c) and (d) nothing.
- If nothing earns: the values stay on the row as reasons; no arm reads them.

## Plumbing rules
- One label map (`props_move.sport_of`) wherever a row's sport picks an adapter.
- EXP-NBAPROPS-002 is frozen: the `nba_props` candidate gets `filters=None`; its picks are identical before and after (test). New values ride the row beside it, OFF.
- Frozen forecaster constants are not touched. No final score or settled market of a game on or after 2026-11-01 fits, picks or judges anything.
