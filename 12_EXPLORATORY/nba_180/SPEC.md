# W180.1 SPEC: tonight's minutes once, player worth for the team side, rate times minutes for props

**Last reviewed:** 2026-12-25. Written after reproducing `nba_player_credit/LEAD.md` and before any new code, pull or score. Measure: DEPTH D4 (NBA).

## Expert sheet
- Discipline: NBA sides-and-props pricing from one minutes table. Terms: tonight's minutes; player worth (ridge share of the engine's margin leftover per 100% of one of five floor slots); ruler (RMS distance from Kalshi's margin).
- Method: walk-forward ridge to players over expected minutes (M2), minutes then shrunk rate (M2, M1). Rejected: lasso or possession-level RAPM (search below): a new fit on the same games, and the live box has no lineups.
- Evidence: held-out squared error (team) and log loss (props), 95% bootstrap by date / game, Holm over the looks named below; Kalshi distance beside, never the verdict.
- Reference class: who-plays closed 40% of the NBA engine's gap (W177.1); 178.3 box value and W92.3 rotation ratings added nothing; the lead's best was -0.54 [-1.12, +.01].
- Likely failures: tonight's actual minutes or later injury news leaking in; a setting picked on the games it is judged on; one absence counted twice (minutes and shares).
- Have: player box 2017-2026, official injury reports 2023-2026 (Jan-Apr 2026 partly missing, GG-2174), schedule, 1,464 quotes. Lack: dated transaction log, field-goal attempts on the server.

Web search 12-25 (two queries): ridge plus-minus is standard ([Ghimire et al. 2024, lasso variants](https://arxiv.org/html/2406.09895v1)); for props, [build minutes first, then per-minute rate](https://www.oddsshopper.com/articles/betting-101/how-to-make-your-own-nba-projections). Nothing found that is better than what is declared here, and nothing on minutes-weighted spread models.

## Tonight's minutes (one function, both sides read it)
- Rotation: players in the team's last-10 games, blended with last season early (`who_plays.rotation`'s k = n/10); a player is gone from a team once the report, roster or box shows them elsewhere, and joins the new team the same way.
- Minutes if they play: 179.2's rule with its shipped constants (`prop_minutes.COEF`), from season mean, last-5, vacated share, vacated same role.
- Team side: play probability (Out 0; other statuses the `prior_2026.json` rates) times minutes-if-play, turned into shares of the team total.
- Trades: the history has no transaction log, so the backtest learns a trade from the report or the first box under the new team.

## Team version (one, judged once)
- Ridge of (real margin - engine margin) on signed player shares x 5, walking forward by date. **lam 80, decay 1.0, season carry 0.5**, coefficients need 3 recent team games.
- This setting is the best of six tried on the same games by the lead. All six (change in squared error against form+stakes): 10/1/.5 -0.14; 10/.99/.3 +0.04; 30/1/.5 -0.41; 30/.99/.3 -0.12; **80/1/.5 -0.54**; 80/.99/.3 -0.19. So the interval below flatters it.
- What changes from the lead: shares come from tonight's minutes, not the last-5 average.
- Control: the same ridge, same settings, on team names. The better of the two ships; because two are looked at, Holm over 2.
- Judge: leave one season out as `nba_price_179` does (weights for form, stakes, both back-to-backs, worth), squared margin error on 2022-23, 2023-24, 2024-25 against the same fit without worth, 95% bootstrap by date. Detectable size (2.8 x bootstrap SE) is printed before the mean.
- Pass: the whole interval below zero after Holm. Touches zero but ruler improves: weight 0, "not proven, closer to Kalshi", stop.
- Margin only. No total term is fit: the total is unchanged by worth.
- The shipped weight is 0 either way (the switch is already ON and the wave ships everything OFF); a passing weight is written in the result for the window to turn on.

## Props version (one, judged once)
- Mean = shrunk rate x minutes, x 179.2's opponent term (b, `FIT.json` constants), plus the star increment.
- Rate: `shrunk_means` (own prior games shrunk to last season, then league band; its frozen constants).
- Each absence counted once: a missing star (176.4's bar: usage >= 24 and >= 24 min, played one of the last 5) enters ONLY through `SHARE_TABLE` (drift + k x share x missing stat) and is left out of the minutes rule's vacated inputs; every other absence enters ONLY through the minutes rule.
- Width: negative binomial, 1 + 1/r_eff = (1 + 1/r_stat)(1 + (sd_min / min)^2); sd_min is a least-squares fit of the absolute minutes miss on (1, |last5 - season|, vacated minutes, fewer than 10 prior games), times 1.25. r_stat and sd_min are fit on 2022-23 to 2024-25.
- Judge 2025-26 once: log loss at lines points 10/15/20/25, rebounds 4/6/8/10, assists 2/4/6/8, threes 1/2/3/4, rows = 179.2's population, clustered by game. Comparators: plain price, C2, S, each as a mean priced by the same negative binomial with its own r fit on the same seasons. The bar is the comparator with the lowest judge log loss, per stat. Pass: at least three of four stats below zero, Holm over four.
- Then distance to Kalshi's mid on the 1,464 quotes (RMS probability points), old and new. Not a verdict.
- 2025-26 is not fresh to the program (176.4, 179.2, S were all checked on it).
- If time is short, width is cut first (r_stat only), then the opponent term.

## Fences
No game on or after 2026-11-01 fits, picks or judges anything. `player_means.py`, `props.py`, `nba_engine_props_forecaster.py` unedited. New prices log beside old ones behind `PM_NBA_PROPS_V2`, OFF. Ties in `props.py`'s draws (GG-2083) do not touch this price, which is a formula.
