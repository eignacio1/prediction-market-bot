# W178.5 SPEC: the hockey engine knows which skaters are out

**Last reviewed:** 2026-12-24. Written before any code, pull or score in this folder. Measure: DEPTH D4 (NHL availability). Challenger only, default OFF.

## Expert sheet
1. Discipline: hockey player value and availability pricing. Terms: stint, 5v5 / power play (PP), xG, RAPM, replacement level, scratch, clean absence.
2. Method: ridge RAPM on 5v5 and PP stints plus shrunk finishing, in goals per game above replacement; one fitted weight on value missing (M2). Rejected: raw plus-minus or on/off differential (linemates and opponents pollute it) and equal-share redistribution.
3. Evidence: leave-one-season-out, log loss of winner and of total against today's engine, 95% interval by date, 2025-26 shown apart.
4. Reference class: NBA 177.1 (who is playing closed 40% of its gap; hockey's effect is smaller: ~6 goals a game, 18 skaters share the ice). No hockey skater test exists here.
5. Failure modes: (a) look-ahead in "out" or in values; (b) double counting an absence the team ratings already contain; (c) unshrunk role players, or a skater worth more than a goalie.
6. Have: event store 2021-22 to 2025-26 (shifts, box, events). Lack: past injury reports, past lines. Proxy: missed the previous game and this one.

Web search 12-24 (under 10 min): player-value methods exist, nothing published prices an absence forward. https://arxiv.org/pdf/1006.4310 (Macdonald, adjusted plus-minus),
https://arxiv.org/pdf/1201.0317 (ridge APM on goals, shots, Corsi), https://arxiv.org/pdf/1209.5026 (regularized logistic regression).

## Skater value (goals per game above replacement)
- Vintage: a game in season s uses seasons s-2 and s-1 only (s-1 weight 1, s-2 weight 0.5). 2022-23 has 2021-22 alone. xG for 2021-22 is in-sample (no earlier season), later seasons walk-forward.
- Offence = 5v5 RAPM xG-for effect per 60 x minutes + PP RAPM xG-for effect per 60 x PP minutes + finishing (own goals minus own xG per game, shrunk hard).
- Defence = 5v5 RAPM xG-against effect per 60 (negated) x minutes. Penalty kill is not valued (declared gap).
- Minutes: the skater's mean over his last 10 games before the one priced. Ridge strength is fixed once on 2021-23 stints (game-split), never on the pass rule.
- Replacement: per position (F, D), the minutes-weighted value of skaters with 20 or fewer games in the vintage. A skater with no vintage is replacement (value 0).

## Who is out (the clean set)
- A skater is out for game g if he dressed for this team within its previous 40 games this season, not for another team since, and dressed in neither the team's previous game nor g.
- Missing value = sum of max(value, 0) over the out skaters.
- **Net of what the ratings already hold:** x = missing today minus the decayed mean (half-life 40 games, the ratings' own) of the team's missing value in its earlier games this season.
- Limits: the first games of a season have no clean set; a skater out since opening night is not seen; one first game missed is not counted.

## The shift and the judged version
- lam_side' = lam_side - b * x_off(own) + b * x_def(opponent), floored at 0.3; each side's shift capped at 0.35 goals. One coefficient b >= 0, fitted by Poisson likelihood on the other three seasons.
- **Judged (one):** the above. **Listed, not judged:** raw missing value (no ratings netting); offence and defence with separate coefficients. `l25` (the form version, copied from the NBA pilot) is one reported line, not fitted here.
- Today's engine = `model.fit` on `inputs.game_features`, coefficients from the other three seasons (M10: first reproduce the frozen artifact's coefficients from all four).

## Pass rule (fixed here)
2022-23 to 2025-26, regular season. Winner: log loss of P(home wins, OT/SO included). Total: log loss of the realised final total's probability. Date-clustered bootstrap, 4,000 draws, seed 20261224.
**PASS** = winner change below zero with its 95% interval below zero, below zero in at least three of the four seasons, AND pooled total change below zero. Anything else is a fail; the switch ships OFF either way.

## Smallest effect this can show (arithmetic, before any data)
Log-loss gain of a true probability move d (rms) near 50% is about 2d², its per-game sd about 2d. At 80% power: one season (1,300 games) needs d >= 7.8 points of win probability, about 0.45 goals of net shift;
four seasons (5,200) need d >= 3.9 points, about 0.23 goals. A typical absence is expected near 0.1 goals, so **the winner test is likely too weak to see it**; a fail means "too small to see", not "nothing there".
The goals likelihood that fits b is sharper (about 3 standard errors for a 0.1-goal rms shift at b = 1); b and its interval are reported as that second reading and do not change the pass rule.
