# W181.8 — MLB price before the lineup is posted (SPEC, committed before any code or score)
**Last reviewed:** 2026-12-25. Challenger only. Nothing is installed, ordered or switched on.

## Expert sheet

**Role.** Head of baseball projection at a professional betting group. Would reject: last night's lineup used as tomorrow's; a
left-handed platoon bat priced as a full-time player; a strikeout rate that ignores the pitcher.

**Discipline and terms.** Projected lineup (start probability, batting spot), probable starter (rotation turn, days of rest), platoon,
times through the order (TTO), log5 / odds-ratio matchup, regression to the mean (shrinkage), run environment (league rate),
point-in-time, level shift.

**Chosen (toolbox: M2 volume before rate and shrinkage; M1 calibration by line; M6 hitters add up to the team; M10 nothing from the day).**
- Volume first: who starts and who bats, each with a chance. Then the rate per trip.
- Starter and lineup: a small logistic model per candidate, probabilities made to add to the job (one starter, nine hitters), from earlier
  days only. Chosen over a tree ensemble because it has few rows per player, ships as a few numbers and runs with numpy.
- Rates: odds-ratio (log5) kept; three changes only (declared below).
- Price as unsure: draw lineups and starters from their chances and simulate across them; a hitter is priced given that they start.
- Judge with `quant/inference.cluster_bootstrap` by game and `quant/multiplicity.holm`.

**Rejected.** Same nine as last time as the projection (it is the comparator). A Markov lineup optimiser (predicts what a manager should
do, not what is written). A large learned matchup model (no held-out room on two seasons of history). Recency decay of player rates
(a fourth change; not declared). Refitting park, home field or trips (done in 180.4).

**Evidence (search 2026-12-25).**
- TTO: results worsen each time through (MLB glossary); Brill, Deshpande and Wyner (arXiv 2210.06724) find a gradual rise through the game
  with little sign of a sharp jump from batters learning, so the factor is expected to move little.
- Strikeout rate settles first, at roughly 60 to 130 PA by source (FanGraphs, Baseball Prospectus, RotoWire): the shrinkage constant is
  refit here, not copied, and may differ by outcome.
- Recent PA should count more than old (same sources): not tested here (listed under Rejected).
- Nothing usable was found that measures projected-lineup accuracy or day-after-night rest, so both are measured here.

**Links.** https://www.mlb.com/glossary/miscellaneous/third-time-through-the-order-penalty · https://arxiv.org/abs/2210.06724 ·
https://blogs.fangraphs.com/one-last-refresher-on-strikeouts-and-walks · https://www.baseballprospectus.com/?p=14293

**Failure modes checked.** Same-day or later information in a feature (handedness, stand, league rate, rosters): a cut-off test reprices a
slate with every later row deleted and must match exactly. Early season (thin history): reported for the first two weeks apart. Trades,
injuries, call-ups: a starter outside the candidate list is counted, never dropped silently. Doubleheaders: both games are priced from the
previous day. Grading only the players the projection liked: rates are graded on every real starter; the morning price reports how many
real starters it could not price. Third look at 2026: said beside every 2026 number.

**Data.** `~/mlb_store/tables` (pitches, PA, games, lineups; 2024 to 2026-09-27). 180.4 simulations in `~/mlb_store/w180_4_sim`
(read only). Schedule file in `mlb_180/`, plus one pull of the public schedule route from this Mac for `dayNight` (2024-2026, one call a
month). No injury or transaction list. No score or market outcome on or after 2026-11-01.

## Re-measured lead number (path: `mlb_180/score.py` on `w180_4_sim`, 43,718 starter rows of 2026)
Hit 1+ +.011 too high (level shift +.007); strikeout 1+ +.016 too high (level shift +.006). Reproduces 180.4.

## Declared version (one; fit on 2024 and 2025, judged once on 2026, third look)

**Tomorrow's starter.** Candidates: everyone who started for the team in the last 45 days. Inputs: days since last start (capped, and a
short-rest flag), place in the rotation queue, starts in the last 30 days, pitched in relief in the last 3 days. Plus an "someone else"
row for a pitcher not on the list. Fit on 2024-25. Graded: top pick right, chance given to the real starter; comparator "the pitcher who
started five team games ago". Length: the engine's shrunk batters faced against a version weighting the last 3 starts, the better on 2025.

**Tomorrow's lineup.** Candidates: everyone who batted for the team in its last 15 games. Inputs: started last game; share of starts in the
last 5, 15 and 45 team games; share of starts against the same pitching hand; same-side matchup; games since last seen; consecutive starts;
day game after a night game, and its product with consecutive starts; days since the team's last game. Averaged over the likely starter's
hand. Probabilities scaled to add to 9; the top nine are the likely lineup; spot = mean recent spot against that hand, then ranked.
Comparator (the bar): same nine as last time, same order. Also shown: last nine used against the same hand.

**Rates v2.** (a) Times through the order: a factor per outcome class for the starter's 1st, 2nd and 3rd-plus time, from the fit seasons,
averaging to one over starter PA. (b) The league level of the last 30 days, earlier days only, in place of the previous seasons' level
(shrunk toward the fit seasons with 5,000 PA). (c) Shrinkage constants per outcome class, batter and pitcher, picked from the grid
{50, 100, 150, 250, 400, 700, 1200} by 2025 PA log loss (history strictly earlier). Handedness from earlier days only. Trips, removal,
home factor and base-running are 180.4's, unchanged.

**Judge.** Real lineups and starters, 2,000 draws, seed 1000 + game_pk. Five hitter lines, log loss, rates v2 minus (i) 180.4's
simulation and (ii) the level shift; ten comparisons, Holm, clusters = games. **Bar:** v2 beats the level shift on hit 1+ and strikeout 1+
with the adjusted interval clear. Bias per line beside it. Which of (a) (b) (c) did the work is shown on 2025 only.
**If the bar fails:** the price ships 180.4's probabilities with the fitted level shift per line, stated openly; the lineup part ships.

**Morning price.** 40 lineup-and-starter scenarios of 50 draws each. Morning against final (real lineup), same rates: log loss on winner and
total, and on the five hitter lines for real starters the morning price can price. The likely nine alone is shown beside the average.
