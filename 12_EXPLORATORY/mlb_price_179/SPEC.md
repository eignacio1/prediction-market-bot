# W179.5 SPEC - what the baseball engine is missing (committed before any code)

## Expert sheet
- Discipline: run-scoring models for baseball (base-out Markov chains, shrunk player and team ratings, forward-only scoring).
- Terms: RE24 / base-out transition; xwOBA (contact quality, BABIP luck removed); availability (who can pitch tonight); vintage; leave-one-season-out.
- Method: transition table measured from our own pitch data inside the draw engine, then one joint least-squares fit on margin and total. Rejected: a logit or runs constant (W173.3's shift) - it moves the mean and fixes no cause, and drifts with the run environment.
- Evidence standard: paired (margin SE + total SE) against the current engine, held-out season, 95% date-clustered interval below zero; the price is the second yardstick (Brier, last quote).
- Reference class: public team-rating totals models run near breakeven against sharp closes; our W126.3 / W173.3 engine loses to the price in every family.
- Three likely failures: look-ahead (same-day or whole-season inputs); double counting (rating and engine see the same hits); a fit that only re-levels the mean and reads as skill.
- Data: have pitches / PA / lineups / starters 2024-26 and Kalshi 2026 quotes; lack weather, injuries, posted lineups at quote time; proxy = as-played nine, pitcher usage for availability.
Sources (10-min search): [BaseRuns](https://en.wikipedia.org/wiki/Base_runs); [BaseRuns in betting](https://www.actionnetwork.com/mlb/what-are-baseruns-baseball-betting); [a leak-tested MLB system](https://github.com/kshreyan/mlb-prediction-system); 2026 ABS raised walks, scoring about flat ([FanGraphs](https://blogs.fangraphs.com/more-walks-more-runs-an-early-look-at-offense-with-the-arrival-of-the-abs/), [Rotowire](https://www.rotowire.com/baseball/article/collette-calls-by-the-numbers-137718)).

## Already tried (not repeated)
| Block | Tried | Number |
|---|---|---|
| W126.3 | PA model + platoon + draw engine | vs Kalshi mid Brier: winner -.0037, total -.0073, run line -.0019, team -.0051 |
| W129.3-C | wiring dry run | 4 of 7 layers; no factor filters |
| W160.3 | park factor | no help (HR worse); OFF |
| W160.3 | bullpen fatigue (load) | nothing; OFF |
| W160.3 | bias | total -.068, F5 total -.063, moneyline -.028 |
| W173.3 | engine vs price, logit shifts | total Brier .2479 vs .2447; winner .2429 vs .2387; take engine side -2.5c |
| W106.4 | team-level lineup-aware Poisson | superseded by W126.3 |

## Design
1. Yardstick `season_table_mlb.csv.gz`: every 2024-26 game with a full lineup and two starters. Check first: W173.3 Brier total .2479 / winner .2429 to .001.
2. Lean: split engine-minus-real runs by innings, starter / relief, extras, PA-outcome mix, and run conversion (same PA odds through the fixed baserunning rules vs measured transitions).
3. Fix in new files only: measured (bases, outs, outcome) -> (bases, outs, runs) transitions, taken from PA start to next PA start so steals, wild pitches and errors are inside. League rates and transitions for season Y come from seasons before Y (2024 is warm-up and in-sample; it is never judged).
4. Gap anatomy: our squared error minus Kalshi's by month, starter's recent K / velocity change, key relievers out, regulars missing, total size.
5. Declared version (the one judged): new engine expected margin and total + moving team rating (offence, defence; xwOBA in place of hit luck) + the step-4 factor ranked first. Least squares, fit 2025 judge 2026 and the reverse. Judged: change in margin SE + total SE against the current engine's expected runs, 95% interval by date below zero. A mean-only refit of the current engine is run beside it, so re-levelling is not counted as skill.
6. 2026 Kalshi quotes: the judge half was used by W173.3, so every read of it here is a SECOND USE, a description and not proof.
Frozen and untouched: EXP-MLBENGINE-SPLIT-2027 and its engine files. Everything ships OFF.
