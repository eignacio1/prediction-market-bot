# W177.6 — NBA shot matchup: borrow from wider questions, turn it into tonight's points

## Expert sheet
- Discipline: NBA projection (shot-zone models, hierarchical shrinkage).
- Terms: zone = rim (<=4 ft) / paint / midrange / corner 3 / above-break 3; borrowed share = part of an estimate that came from a wider level; box version = no 2026-27 shot locations.
- Method: nested empirical-Bayes shrinkage (player -> type and role -> league), one prior strength per level fit by held-out likelihood. Rejected: one regression with every interaction (cannot say how much each answer borrowed; unstable at 13 attempts).
- Evidence: one primary on unseen 2025-26, game-clustered 95% interval; a split is quoted only with its sample and borrowed share.
- Reference class: zone-level defence effects with shrinkage (arxiv.org/abs/1405.0231, defender effects on shot frequency and make rate by region); team shot-mix matchup already tested here (EXP-NBAMATCHUP-001).
- Likely failures: look-ahead; double counting the opponent already in the team total; a defence rated on one hot month.
- Have: located shots, possessions, player box 2022-23..2025-26. Lack: 2026-27 locations, tracking. Proxy: who did not play stands in for the injury report.

## Levels
- Make rate, player x zone x situation: player-in-situation -> player all situations -> type+role in zone -> league zone. Type = a shot-diet rule on the player's past shots only (`diet_type`: midrange / spacer / rim / balanced); role = listed position G/F/C from earlier starts.
- Zone mix (share of 2PA among rim/paint/mid, of 3PA among corner/above): player -> type+role -> league.
- Defence side: make rate allowed and share of attempts allowed, by zone and shooter position G/F/C, over the previous season plus this season's prior days, shrunk to league. Never a single month.
- Situations allowed in the reader: road, rest, expected close game (pre-game margin estimate from prior scores), late and close, primary guard out (the team's top-minutes guard did not play), defence zone-heavy (opponent forces few rim attempts; the store has no zone-scheme label, so "plays zone" is a proxy and is said so).
- Situations stay in the reader and do not move the projection: a shift common to a team's players cancels in the share split, and player-specific splits are thin (the fitted situation prior strength is the evidence). Reader columns built: road, late, close, primary guard out, zone-like defence. Rest and expected-close are not built.
- Prior strengths are fit on 2022-23..2024-25 (predict a player's next 30 days from before) and frozen in the table file.

## Projection
delta_i = sum over zones of expected attempts x zone value x (make_vs_defence - make_vs_average) plus the mix shift at unchanged 2PA and 3PA. Free throws unchanged. tonight = today's mean + w x delta.
Points: the props stream splits the engine's team points by shares of the means, so only relative changes reach a line. The judged points mean is therefore today's mean + w x delta, rescaled so the team's summed means are unchanged. Threes: the level moves. Rebounds: today's mean + w x (defence's effect on rebounds available: expected misses against it vs average).
w per stat is fit on 2023-24 and 2024-25 (w = 0 allowed), never on 2025-26.

## Judge (frozen before 2025-26 is scored)
- Population: 2025-26 player-games with 15+ minutes, in today's forecaster's top-10 rotation, 4+ prior games on the team.
- Primary (one): points squared error, box version minus today's means, game-clustered; supported if the 95% interval is below zero.
- Reported, not verdicts: threes, rebounds, primary-guard-out games, full-location version, unrescaled points, log loss and reliability at common lines (negative binomial with dispersion fit on 2023-25, same for both arms; not the engine's draws).
- Box version: a season's zone mix and defence-by-zone come from the previous season only; this season adds 2PA, 3PA, FT and position from the box score.

## Switch and scope
PM_NBA_SHOT_MATCHUP, default OFF, inside team_means; new model id when on; off rows byte-identical. Challenger only, logged, Kelly 0. Means only (GG-2091). Not repeated: EXP-NBAMATCHUP-001 (team game means), H-DEPTH-ARCH-2 (team zone tree leaf).

## Amendments (before any 2025-26 score)
- 2026-12-24: type was to be the PAM primary archetype; PAM point-in-time records start 2025-11-01, so they cannot type a player in the fit seasons. Replaced by the shot-diet rule. Situation scope written out as above.

Added after the fit and before the 2025-26 score: the fitted weight on the points and threes moves is 0, so the primary equals today's mean by construction. Diagnostic only (never the primary): the same moves at weight 1.

Amendment 2 (after a void 2025-26 score): the first judge counted every rotation player who did not play, traded players included, as Out. Today's mean averaged 18.5 points against 14.1 actual, so that score and the weights fitted on the same baseline are void. Fixed to the box rule: Out only when the last injury report 4 hours or more before tip says Out (a cut-off surname matches when unique in the rotation). Weights and error spreads refitted on the fit seasons; the borrowing strengths do not use the baseline and are unchanged.

Amendment 3 (before the valid score): the points means are weights, not means. The props stream splits the engine's expected team points by them, so today's points mean for a player is now team points x his share (the engine's shrunk ratings, built from earlier games of the season). Weights and error spreads refitted on the fit seasons on that baseline.
