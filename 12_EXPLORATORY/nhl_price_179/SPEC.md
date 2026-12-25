# W179.3 NHL price: why it faded, form, one joint version (EXPLORATORY challenger)

Committed before any new score is computed. PURPOSE: DEPTH D4 (NHL). No orders, Kelly 0, switch OFF. No result of a game on or
after 2026-11-01 fits, chooses or judges anything.

Seen before writing (from committed files, not new scores): W178.5 `MONTHS.md` and RESULT (gain over flat by season .0326 / .0235 /
.0185 / .0088; the `l25` slope; the absence result), and the last-25 lead. So the slide itself and both leads are not fresh evidence.

## Expert sheet
1. Discipline: hockey game modelling. Terms: gain = flat home-rate log loss minus model log loss; luck = goals minus expected goals; game = unit, date = cluster.
2. Method: split the slide into an exact sum (league ceiling, coefficient fit, inputs) with a sampling interval. Rejected: comparing feature spread alone, which cannot say how much of the loss it explains.
3. Evidence: paired squared error / log loss, leave one season out, 95% date-clustered interval below zero and 3 of 4 seasons.
4. Reference class: team goals models with regressed shot quality; current practice regresses shooting and save luck hard (about 30 games of league average). Search (2026-12-24) found media only, nothing better: https://www.covers.com/sport/hockey/nhl/statistics/2025-2026
5. Likely failures: one season's slide is mostly chance; a season-fitted ceiling flatters itself; a broken input looks like a harder league.
6. Data: have four seasons of events, one of Kalshi winner prices. Lack Kalshi spread/total quotes, earlier market seasons, historic injury lists. Proxy: sportsbook close; dressed/not dressed.

## Step 2: the slide, S = gain(2022-23) - gain(2025-26)
`Y` = the W178.5 yardstick (coefficients from the other three seasons). `O` = the same GLM, `k`, overtime and tie terms fitted on that
season itself. `C` = ceiling: a team attack/defence goals model (ridge, strength by grid {0.5,1,2,4,8}) scored on dates it did not see
(10 date folds inside the season), its gain over that season's flat rate; the in-sample ceiling is printed beside it.

Exact identity: `S = A + B + I`.
- **A, league more even** = C22 - C25.
- **B, frozen coefficients do not fit the season** = (LL_Y25 - LL_O25) - (LL_Y22 - LL_O22). Also reported: coefficients from the two
  earlier seasons only, for 2024-25 and 2025-26 (earlier years do not have two).
- **I, our inputs capture less of what is there** = (C25 - g25) - (C22 - g22), g = own-season-fit gain.
- **E, chance**: 95% interval of S, A, B, I by resampling dates within season (4,000 draws, seed 20261224). Always reported.
- Arithmetic check: flat_22 - flat_25, its own line.
- **Inputs (c):** per season, spread and mean of each feature, goalie source, expected goals against actual goals, share of games
  decided after regulation, team-id changes (a changed id resets a team's rating). Each input group (xG matchup, goalie, rest) is
  dropped and the own-season fit redone; its share of I is the fall in what it contributed.
- **Market (d), corroboration, not in the sum:** 2025-26 gain over flat for Kalshi and the sportsbook close against ours, and the spread
  (sd) of home probabilities for each.
A share is "named" only when its own test points to it; a term whose interval covers zero is stated as such. Bar: named causes >= 3/4 of
S, chance included only as far as the interval shows it. If the bar is not met the result says so.

## Step 3: form (margin)
Margin residual = final margin (with the overtime goal) minus the yardstick's expected margin. Feature = home minus away, each
`sum(last 25) / (n + 25)`, reset each season, read before the date. Margin' = margin + beta * feature, no intercept.
- **v1:** the raw residual.
- **v2 (judged):** residual minus `(1 - w)` times that game's luck margin `(GF - xGF) - (GA - xGA)`, regulation; `w` in
  {0, .25, .5, .75, 1} chosen in the training folds, so w=1 is v1.
Pass: paired margin squared error, leave one season out over four seasons, pooled 95% interval below zero (dates resampled together,
4,000 draws, seed 20261224) and at least 3 of 4 seasons better. v1 is listed, not judged.

## Step 4: the join, judged once
Features: form (v2); absences as W178.5 builds them, except each skater's effect is capped at the goalie's p95 move (0.19 goals a game,
i.e. value capped at 0.19 / 1.8, offence and defence scaled together) and the side cap stays 0.35. Margin' = margin + beta_f * form +
beta_a * absence_margin. Total' = total + gamma_a * absence_total. All weights from the three training seasons, no intercept. Goals:
`lh' = lh + (dm + dt) / 2`, `la' = la + (dt - dm) / 2`, floor 0.3, priced by the same `price()`.
The step-2 fix joins only if it is point-in-time and named; it is written into an amendment of this file, committed before step 4 runs.
Pass: the step-3 rule on margin squared error, and the same rule on total log loss. Reported, not judged: winner log loss, goals
likelihood, each part alone, absences uncapped, detectable size (`mde_clustered`). If form v2 fails held out, no other form is searched
and the time goes to step 2's largest cause.

## Step 5: against Kalshi (2025-26)
Winner: log loss on the priced games, ours (before, after) and Kalshi's mid at start, by month. Totals and puck line: no Kalshi quotes
are saved, so the sportsbook closing line stands in and is labelled as such. "Closest" = smallest gap with its interval. No profit claim.

## Step 6
`team_form_nhl.py` with the NBA live signature `shift(home, away, game_date, as_of, inputs)`, the absence hook in the NHL part of
`box_sources.py`, one switch `PM_NHL_TEAM_FORM` (OFF, byte-identical when off), a test that the live numbers match the study, and a box
task that reads what the server must hold.

## Amendment 1 (operator add-in, 2026-12-24; written before any distance to Kalshi was computed)
No betting test: nothing here asks whether a bet or arm pays (step 5 compares prices only; no cost, no side, no return).
**Second ruler, beside the pass rule, never instead of it:** distance from our price to Kalshi's, in goals of margin. Kalshi's margin
for a game = the expected margin of our own score model after moving `lh + d/2, la - d/2` until P(home) equals Kalshi's mid at start.
Gap = Kalshi margin - ours. Every version is graded on the rms gap and on the slope (t, clustered by date) of the gap on what it added.
2025-26 only (all before 2026-11-01). Weights used on a 2025-26 game come from earlier seasons' results. Kalshi's price never enters
our model or any fit of its weights. Total: no Kalshi quotes, so the sportsbook close stands in, labelled.
**What is still missed:** after the joined version, the gap is split across: same team missed again (that team's mean gap over its last
5 games), who is out, starter or goalie (tonight's starter against the previous-starter proxy), rest, time of season, size of
favourite. Each gets its size (goals per 1 sd of the factor), the share of gap variance and t. Ranked by share. Then the largest one
that can be built from our own data is built, weights from 2022-23..2024-25 results, and graded both ways on 2025-26 (and by the pass
rule over four seasons, reported as a second declared version, not a replacement for the first).

## Amendment 2 (after step 2, before step 4 ran)
Step 2 put the slide on suspect (a), a more even league: ceiling fall +0.0314 [+0.0138, +0.0490] against a slide of +0.0239.
Coefficient aging (-0.0033), inputs (-0.0042) and the flat yardstick (-0.0001) do not add to it (SLIDE.md). No model change
follows from a more even league, so **no step-2 fix joins**: the joined version is form v2 and the capped absences only.

## Amendment 3 (before any gap was ranked): step 5, the gap ranking and the one build from it

**Step 5.** 2025-26 priced games, today's engine and the judged version. Winner: log loss against Kalshi's mid, by month, and margin rms
gap to Kalshi by month. Totals and puck line have no Kalshi price in the file, so the sportsbook close stands in and is labelled so.
"Closest family" = smallest (our log loss minus the market's) after the judged version. No profit claim.

**Gap ranking.** Gap = Kalshi's margin minus the judged version's margin, goals. Candidates, each home minus away: the team's mean gap over
its last 5 priced games (diagnosis only: it is Kalshi's price and can never go into the model); the absence margin left over; tonight's
starter's goalie rating minus the previous starter's (the engine uses the previous one); days of rest; last season's goal margin per game;
this season's goal margin per game so far; the size of our favourite (our own expected margin); that margin times the share of the season
played. Each gets its size (goals per one sd), share of the gap's variance, and t clustered by date, one at a time.

**The one build.** The biggest candidate that our own data can produce before a game (not the Kalshi-gap one). One weight, on top of the
judged version's margin, fitted to results of the other three seasons. Judged on margin squared error against the judged version by the
same pass rule, and graded on Kalshi's distance. Choosing it by the 2025-26 gap makes that season's Kalshi grade optimistic; the four-season
results test is what it has to pass.
