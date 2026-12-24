# W177.1 SPEC: the engine knows who is playing tonight (NBA)

**Last reviewed:** 2026-12-24. Written before any code, pull or score in this folder. Measure: DEPTH D4 / D5(b), GG-2172.

## Expert sheet
1. Discipline: NBA availability pricing (injury desk). Terms: ruled out, game-time decision, expected minutes, rotation, on-court rating, usage redistribution, re-price.
2. Method: status -> play probability -> expected minutes -> two team factors -> held-out, fitted shifts on margin and total (M2). Rejected: hand-set points per player (star = N points) and hand-set minutes blends; both are rules of thumb with no published validation.
3. Evidence: 2025-26 judged once with coefficients fitted before it, spread and team-total Brier, bootstrap clustered by game.
4. Reference class: W96.1 / W97.1 `v3_all` (2025-26 fold: spread -0.0094, team total -0.0034 against the plain engine; total about 0). W168.4: who-is-out adds 0.0016 pooled for props, interval spans 0.
5. Failure modes: (a) a report or a box stamped after the decision time; (b) the same absent defender counted by both the matchup shifts and the player shifts; (c) minutes shares counted twice between `team_means` and the 176.4 role shares; (d) a live status mix that moves the total's level against the fitted centre.
6. Have: event store 2016-2026, injury reports 2025-26 in git, this season's box scores on the box, Muse lineups. Lack: this season's event store (ratings are last season's), a current official report on every night. Proxy: last rating, shrunk on a team change.

Web search 12-24: no current published standard; practitioner rules only.
https://fivethirtyeight.com/features/how-were-improving-our-nba-forecast-for-2022-23 ·
https://rotogrinders.com/fantasy/lessons/accurately-predicting-minutes-nba-dfs ·
https://www.actionnetwork.com/nba/how-paul-george-and-joel-embiid-injuries-change-76ers-odds

## The two factors, in words
- **Missing minutes:** of the team's usual minutes, the share expected not to be played tonight. Sum over the rotation of (minutes weight x (1 - chance of playing)). Enters as home minus away (margin) and home plus away (total).
- **Lineup strength:** minutes-weighted on-court rating of the rotation. It ignores status (the fitted feature), so an absence moves the margin by minutes only: a star and a role player with equal minutes count the same.

## Rotation rule
- Weight = share of floor time over the team's last 10 completed games of this season, before the as-of time.
- With n < 10 games: (n/10) x this season + (1 - n/10) x the team's last 10 of last season, renormalised. A player whose latest game was for another team is dropped.
- Changed 2026-12-24, after step 2 had been read: the drop applied to last season's part only, and the five-game table showed a traded player still collecting points for the old team. It now applies to both parts and to the player layer's roster. Step 2 was re-run; the pass rule is unchanged. Also 2026-12-24, player layer only (step 2 does not score it): a roster name with no rotation minutes who is on neither feed tonight is dropped and shared with nobody.

## Status -> chance of playing
- Study / official report labels: the rates fitted on 2023-24, including "Unreported" for a listed-nowhere player.
- Live names (Muse, official Out): out 0, confirmed 1, projected 0.99181, day-to-day 0.65241 (`availability.RATES`), named nowhere = the fitted "Unreported" rate, so the total keeps the level the centre was fitted on.
- No readable report for a team: no factors for the game (neutral), reason logged. Stale is not zero.

## Rating rule
Last rating on file (end of the previous season), x0.5 if the player changed team (a choice, not fitted, not tuned), 0 (league value) with no rating. Report the share of minutes covered.

## Reproduce, then port (step 2)
1. Rebuild the study's factors at tip - 60 min and re-run its 2025-26 fold. It must match the saved `v3_all` prices; if not, stop and find out why.
2. Keep the fold's fitted engine; replace only the 2025-26 factors with the port's. Change one input at a time (rotation, rates, rating) so a shortfall has a name.
3. Today's v4 comparison: matchup shifts refitted on seasons before 2025-26 (`engine_v4_pam.v4_params`), scored with and without the port's factors.
4. Overlap check: correlation of the matchup factors with the player factors on training seasons, and the player shifts fitted with and without the matchup factors.

## Pass rule (fixed here)
- **Pass:** port minus the study's plain engine, 2025-26, is at least half the study's gain on both: spread <= -0.0047 and team total <= -0.0017.
- **Switch recommended** only if it also does not hurt today's v4: point estimate of (v4 + factors) - v4 <= 0 on both. Printed with intervals either way.
- **Fail:** the switch stays off, the board logs who is out as a reason only, and the result names the input.
- No variant is chosen on 2025-26 scores. Every ladder rung is reported.

## Addition 2026-12-24, written BEFORE any score of this block

Read from code, not yet sized: the study's `lineup_net` looks ahead. `nba_lineups.player_asof_ratings` returns a row only for a
player who appears in that game's stint table, and `team_lineup_features` fills every other rotation player with 0. So a rotation
player who sat out contributes nothing to a factor labelled "pre-tip". The live path gives every rotation player a rating whatever
happens later, and `who_plays.py` will too. The fold's `d_lineup_net` coefficient was fitted on the factor with the look-ahead.

Added to the rungs, all reported:
- **L1** the study's rotation and statuses, with a rating for every rotation player (look-ahead removed), fold coefficients.
- **L2** beside-diagnostic only: the fold's four player shifts refit on 2023-25 on the honest factors, then scored on 2025-26.

The pass rule above is unchanged. Neither rung can turn a fail into a pass. `v3_avail` alone (no `lineup_net`) is the clean
reference: -0.0050 spread, -0.0019 team total on the 2026 fold.
