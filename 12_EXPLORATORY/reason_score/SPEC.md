# W177.2 — one score from all the reasons (NBA 2025-26). SPEC, committed before any outcome is joined

## Expert sheet

- **Discipline:** forecast combination, as a systematic portfolio manager does it: many weak signals, one weighted score, judged once.
- **Terms:** offset model (the market price is the starting point), ridge shrinkage, walk-forward folds, game-clustered interval, placebo.
- **Method:** logistic on the result with logit(mid) fixed as offset; side-symmetric signals; one shrunk weight each; expanding monthly folds (M1, M4, M5).
- **Rejected:** counting agreeing reasons by hand (the count weights them all equally); trees or boosting (~1,200 games cannot fill them).
- **Evidence standard:** out-of-fold top third minus bottom third of score in result minus price; 90% game-clustered interval above 0 and placebo p <= 0.05.
- **Reference class:** the market mid at the row's own time. Public reasons are mostly in it; expect 0-3c, and ~6c is the least detectable.
- **Fails by:** (1) one reason wearing eight names; (2) a game's rungs counted as independent bets; (3) information from after the row's time.
- **Data:** have rows, box scores, injury reports by slot, engine price at T-60. Lack playoff engine price, live line-up news. Proxy: recent minutes for "key".
- **Web (1 search, 12-24):** nothing better than the above found; closest is shrunk logit over market odds (horse-racing literature).

## Data

`tree_refit_nba/rows_w173_1.csv.gz` (bid, ask, move, result, strike, time). Reasons are rebuilt from the player box, the official injury
reports (`20261012_nba_points_minutes/inj`, `20261013_nba_games_availability/inj2026`, later wins) and the engine file
`nba_engine_v3/w97/study_v3_lead60_rows.csv.gz` (`v3_all`, family `ml` = P(home wins); joined to teams by NBA game id through
the 2025-26 schedule, saved here as `engine_t3.csv`). Row times: T1 24h, T2 6h, H2 2h, T3 1h before the start.

The row's YES: winner = the team whose quotes the row carries; spread = the ticker's team; total = over; team total = that team over.

## Reasons

Each is a function of the row's facts, oriented to the YES. "Team" axis: + helps the YES team. "Points" axis: + means more points.
Value 0 with `known=False` when unknown. A team total carries both axes; winner and spread the team axis; total the points axis.

| name | value (capped at ±1) | unknown when |
|---|---|---|
| `absence_team` | (opponent's missing minutes − own missing minutes) / 70 | no report line for either team by the row's time |
| `absence_points` | −(missing minutes, both teams for a game total, own team for a team total) / 70 | same |
| `rest_team` | opponent's rest burden − own (b2b 1, plus 0.25 if also on the road; 3 games in 4 days 0.5) | under 3 earlier games |
| `rest_points` | −(sum of the two burdens) / 2 | same |
| `pace_points` | (mean of the two teams' recent possessions − league recent mean) / 4 | under 3 earlier games |
| `three_points` | (both offences' and defences' recent three-point rate − league) / 0.04 | same |
| `three_team` | (own matchup three rate − opponent's matchup three rate) / 0.06 | same |
| `type_wing_big`, `type_wing_creator`, `type_creator_big` | +1 if YES team is the first type and opponent the second, −1 reversed | type unknown |
| `engine_gap` | (logit engine win price − logit winner mid) / 0.5 | not T3, playoffs, total rows |
| `line_move` | last move of this contract's mid / 0.05 | no earlier quote |
| `book_width` | (ask − bid) / 0.05 × sign(mid − 0.5) | never |

"Missing minutes" = sum of average minutes, over the team's last 10 games, of top-8-by-minutes players listed Out or Doubtful at the
latest report slot at or before the row's time. Recent = each team's last 10 games tipped at least 4h before the row time.

## Model, folds, pass rule

- logit P(YES) = logit(mid) + Σ w·x. No intercept (side symmetry). Prior on each w: normal, sd 0.15 logit (a full-size reason ≈ 3.7c at
  50c). Rows weighted 1/(rows in the game), so a game counts once however many rungs it has. No tuning of any number above.
- Folds: test months December 2025 to June 2026; each trained on every earlier game.
- Score of a row = Σ w·x with the weights of its fold. In cents: sigmoid(logit mid + score) − mid.
- **Primary (one):** game-weighted mean of (result − mid) in the top third of score minus the bottom third, out-of-fold rows; interval
  from 2,000 resamples of games, 90%.
- **Placebo:** 200 times, each game is handed another game's reasons (home stays home; move and width are shuffled within family and
  time), the folds are refit, the primary recomputed. p = share of shuffles at or above the real number.
- **Passes** only if the interval is above 0 and p <= 0.05. Otherwise: "this score's hypothesis closed (W177.2, parked for R&D)".
- Also reported, not pass rules: each weight with its range over game resamples; the primary without the reason carrying the most of the
  score's spread; per band and family; the money number: one contract per game, the row with the largest |score|, bought on the score's side
  at the ask after fee, top third of games by |score|.
- **Known limit:** March-June was looked at once by W173.1.

## The layer (switch `PM_REASON_SCORE`, default off)

Runs after every split. A reason "speaks" when |w·x| >= 0.01 logit. It acts only if all hold: at least 2 reason groups speak for the
side (groups: absence, rest, pace and three, player type, engine, move, width); what speaks against is at most half of what speaks for;
the side's price after the score clears the ask plus fee. Otherwise NO_BET, and NO_BET wins. Favourite side = RIDE, underdog side = FADE.
Weights used live are the fit on all games, saved with the code. With the switch off every route is byte-identical.
