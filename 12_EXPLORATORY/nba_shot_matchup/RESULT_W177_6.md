# W177.6 — shot matchup: the player's line against tonight's defence

Scored 2026-12-24. Fit 2022-23 to 2024-25, judged 2025-26. SPEC.md has the frozen design and three amendments. Numbers: `FIT.json`,
`question.json`, `judge.json`. Code: `src/prediction_market_bot/nba_engine/shot_matchup.py`, `run.py`.

## Plain answer
- The machine answers the question and says what it borrowed. It does not move points or threes: fitted on three earlier seasons, the
  best weight for both matchup moves is **zero**. It moves **rebounds** only, by a very small amount.
- **Primary (points squared error, box version): not supported.** The move is zero by construction at the fitted weight. Hypothesis
  closed on this look (H-DEPTH-SHOT-1, parked for R&D).

## The question
Mid-range make rate on the road, 2-4 minutes left, margin 5 or less, primary guard out, against a zone-like defence.
The whole league took **71** such shots in four seasons; 57 of the 82 ranked players took none. Ranked: mid-range-diet players with 100+
mid-range attempts in 2025-26. Value is the estimated make rate, range is 80%, last four columns are where the value comes from.

| Player | Make rate | Range | Exact | All mid-range | Own mid-range | Same type and position | League | Own situation |
|---|---|---|---|---|---|---|---|---|
| Kevin Durant | 0.568 | 0.557 to 0.579 | 0 of 0 | 2503 | 65% | 5% | 0% | 30% |
| Shai Gilgeous-Alexander | 0.552 | 0.541 to 0.564 | 0 of 0 | 2684 | 64% | 5% | 0% | 32% |
| Devin Booker | 0.552 | 0.541 to 0.563 | 0 of 0 | 2146 | 66% | 6% | 0% | 28% |
| T.J. McConnell | 0.543 | 0.532 to 0.554 | 0 of 0 | 1001 | 72% | 14% | 0% | 14% |
| Luke Kennard | 0.542 | 0.531 to 0.553 | 0 of 1 | 346 | 60% | 34% | 1% | 6% |
| Khris Middleton | 0.536 | 0.525 to 0.548 | 0 of 0 | 851 | 70% | 16% | 1% | 13% |
| Naji Marshall | 0.535 | 0.524 to 0.547 | 0 of 0 | 454 | 64% | 27% | 1% | 8% |
| Kawhi Leonard | 0.532 | 0.521 to 0.543 | 0 of 3 | 1625 | 70% | 8% | 0% | 22% |
| Jalen Brunson | 0.525 | 0.514 to 0.536 | 0 of 0 | 2366 | 64% | 5% | 0% | 31% |
| Joel Embiid | 0.523 | 0.511 to 0.534 | 0 of 1 | 1551 | 71% | 8% | 1% | 20% |

Bottom: Anthony Edwards 0.448, Jalen Green 0.447, Amen Thompson 0.446, Victor Wembanyama 0.437, Giannis Antetokounmpo 0.429.

- **The ranking is a ranking of mid-range shooting, not of this situation.** With 0 exact shots, "own situation" is weight on the
  player's shots under only some of the conditions, and the situation prior (3200 shots, likelihood flat above 800) says a player's own
  situational split carries almost nothing.
- **The ranges are narrower than the truth.** Their width comes mostly from that prior strength, not from what we know about a player in
  this spot. Read the order, not the decimals.
- League effect as conditions are added: road -0.4 points of make rate, late -0.3, close +1.8, guard out -0.9, zone-like +4.4. "Zone-like"
  is a proxy (defence allows few rim shots); the store has no coverage labels.

## Projection, 2025-26 (16,762 player-games, 1,265 games, 15+ minutes)
Squared error against today's mean. Negative change is better. Intervals are 95%, clustered by game.

| Stat | Version | Today | New | Change |
|---|---|---|---|---|
| Points (primary) | box | 50.259 | 50.259 | 0 (weight 0) |
| Points | full locations | 50.259 | 50.259 | 0 (weight 0) |
| Threes | box and full | 1.983 | 1.983 | 0 (weight 0) |
| Rebounds | box | 7.227 | 7.214 | -0.013 [-0.021, -0.005] |
| Rebounds | full locations | 7.227 | 7.202 | -0.025 [-0.033, -0.016] |
| Rebounds, primary guard out (3,845) | box | 7.570 | 7.549 | -0.021 [-0.038, -0.004] |
| Rebounds, primary guard out | full locations | 7.570 | 7.539 | -0.031 [-0.049, -0.013] |

- **Forced on at full strength (diagnostic):** points 50.259 to 50.263 (+0.004 [-0.014, +0.022]); threes 1.983 to 1.985 (+0.001
  [+0.0002, +0.0027], worse). Full locations do not change that (+0.009 and +0.001). Zone-by-position detail adds nothing to points
  here; it starts hurting threes.
- **Rebounds are real but small:** 0.2% less squared error, mean move 0.06 rebounds, log loss at 4/6/8/10 better by 0.0004. This is the
  defence's missed-shot effect, not the shot-zone model.
- **Calibration of today's means** (negative binomial, not the engine's draws): points 10+ predicted 0.633, happened 0.667; 15+ 0.395
  vs 0.423; 20+ 0.232 vs 0.237; 25+ 0.132 vs 0.120. Rebounds are within 0.012 at every line. The matchup does not change points calibration.

## The first score was void
The first 2025-26 judge counted every rotation player who did not play, traded players included, as Out (today's mean 18.5 points, actual
14.1). Fixed to the box rule (Out on the last injury report 4 hours or more before tip). While fixing it, the points baseline was also
corrected: the box's points "means" are shares of the engine's team points, so the judge now prices them that way (amendment 3, made
after diagnostic means were looked at and before the valid score). Weights refit on the fit seasons both times.

## Switch
`PM_NBA_SHOT_MATCHUP`, default OFF. Table `data/reference/nba_shot_matchup_2025_26.json`: 153 KB on disk, 0.86 MB loaded, 582 players,
30 defences, built from 2025-26.
- On: rebounds means move (every player on the team, by the opponent's factor, 0.92 to 1.08 across teams, times 0.53). Points and threes
  are unchanged. New model id `..._shotm_w177_6`; the row carries the reason in words.
- Reaches: the props shadow stream, the combo pricer and the board engine's rosters (all call `team_means`).
- Does not reach: the demo order stream (`run_props_arm_orders.py`, EXP-NBAPROPS-001), which prices from a different forecaster.
- Off: rows byte-identical (tested).
- **Recommendation:** leave it off. The gain is too small to be worth a second model version mid-test.

## What the same machine needs elsewhere
- **NHL shots.** The event store has shot coordinates, shot type, strength and score state. Zones become danger areas; the player levels
  are skater, archetype x position (PAM NHL), league; the defence side is expected goals and shot share allowed by area, plus the starting
  goalie, which needs its own shrinkage. Goals are far rarer than baskets, so expect the borrowed share to be larger. Missing free:
  rush vs cycle and defensive-zone starts.
- **NFL plays.** A "shot zone" becomes a route depth or run gap; levels are player, archetype x position, league; the defence side is
  yards and success allowed by that cell and coverage rate. About 1,100 plays a team a season against NBA's 7,000 shots, and no free
  per-play coverage label past the weekly aggregates, so fewer cuts survive.

## Not verified
- Nothing run on the box: the switch has not been turned on there, and 2026-27 rows do not exist.
- No market prices: this is projection error only, no net after costs on any line.
- The injury-report parser cuts some surnames (GG-2176); the judge matches a cut name only when unique on the roster.
- Rest and expected-close situations are not built. "Zone-like" and player type are proxies defined here.
- The table maps players by name; a player without 2025-26 shots keeps today's points and threes.
