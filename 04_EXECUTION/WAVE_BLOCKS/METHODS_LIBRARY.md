# Methods library: the best each domain offers, per block

**Last reviewed:** 2026-12-23 (SW-12: toolbox and lessons added). **Lessons harvested through: Wave 189.** Operator 12-21 21:50 PT: "it needs to deploy THE BEST that domain has to offer ... you're the most
influential and knowledgeable [expert] the world has ever known, oh and by the way your brain is a supercomputer and your canvas is the world
wide web." This file borrows one idea from PDTP's Category 02, Knowledge Loading (`00_ADMIN/Princeton Protocol.txt`): know which methods a
domain offers, and use the best of them. **It is not a PDTP run.** PDTP is a heavy tool, used only when a question warrants it (operator
12-21 21:53 PT: "PDTP - and all it's structure -- is supposed to be a tool, not a mandate"); the operator or the window calls it, in its own
session. A block's METHODS line is a few names and a short search. For each
domain it gives the primary discipline, the methods to reach for, the evidence standard, the reference class and the classic failure modes.
PDTP names the anti-pattern this file exists to stop: "'Domain expertise' written as generic ('statistics') with no method choice."

**Nothing is built until the expert is loaded** (operator 12-22 22:04 PT: "I don't want anything being done on terminals until we load the best
expert for whatever it is that terminal is executing on").

**How a block uses it.** Every block carries an `EXPERT:` line naming the exact specialist and what that person would reject on sight. Every block carries a `METHODS:` line that names one or more sections below (the wave checker refuses a block
without one). The terminal:
1. **Loads those sections and commits an expert sheet before any code, pull or score.** The sheet is a `## Expert sheet` section at the top
   of the block's SPEC.md (or a new EXPERT.md), ten lines at most: discipline; terms that must be defined; the method chosen and one
   rejected, with why; evidence standard; reference class; the three failure modes most likely HERE; data we have, lack, or proxy.
2. **Searches the web for current best practice on its specific question**, 10 minutes at most, for a method newer or better suited than
   the ones listed. The sheet names what it found, with links, or says nothing better was found.
3. **Uses the toolbox below** before writing its own statistics, fee or replay code.
4. **States in its handoff which method it used and why**, and which failure modes it checked, and ends that section with one line,
   `LIBRARY: <section> - <what the next terminal should know>`, or `LIBRARY: nothing new`. The window copies it here at landing.

A method named here is a floor, not a ceiling.

## Toolbox: already built and tested, use before writing your own

Paths are under `src/prediction_market_bot/` unless they start with another folder.

| You need | Use |
|---|---|
| Interval on rows clustered by game | `quant/inference.py` `cluster_bootstrap`, or `quant/variance.py` `clustered_mean` (no resampling) |
| Smallest effect a sample can see, games needed | `quant/variance.py` `mde_clustered`, `games_needed` (in games, with within-game correlation) |
| Many cells at once | `quant/inference.py` `benjamini_hochberg`; `quant/multiplicity.py` `holm`, look-spending |
| Shrink leaves toward their family | `quant/variance.py` `partial_pool` |
| One pooled test over families | `quant/inference.py` `pooled_cluster_test` |
| Compare two policies on the same rows | `quant/variance.py` `paired_within_cluster` |
| Fee, taker or maker, by date | `quant/money.py` `fee`, `fee_rate` (never the `_w92` table) |
| Rows to routes under the serving map | `12_EXPLORATORY/engine_split/replay_w169_4.py` |
| Would a resting order have filled | `12_EXPLORATORY/posted_price/score.py` (best and worst queue place) |
| Is this row part of a frozen test | `12_EXPLORATORY/market_calibration/seal.py` `sealed` |
| How strong must the evidence be to arm a leaf | `12_EXPLORATORY/bet_selectivity/bet_rules.py` |
| How much do tonight's bets lose together | `c4_risk_engine/slate_exposure.py` `report` |
| Read the archive or a ledger | `io_jsonl.py` `iter_lines`, `iter_ledger_rows` |

---

## M1 Probability calibration and forecast scoring
- **Discipline:** statistical forecasting. **Evidence standard:** proper scoring rules on held-out data, with intervals.
- **Methods:**
  - log loss and Brier (Gneiting & Raftery 2007 on proper scoring);
  - Murphy's decomposition of Brier into reliability, resolution and uncertainty;
  - reliability diagrams by price bucket;
  - recalibration by isotonic, Platt or beta calibration (Kull et al. 2017), with beta preferred near 0 and 1;
  - for a level bias, fit on earlier dates only, then test later.
- **Reference class:** the market's own mid at the same horizon is the benchmark to beat; a generic model is the floor.
- **Failure modes:**
  - scoring on the dates the fit saw;
  - pooling rungs of one player or game as independent (cluster by game);
  - Brier differences that look small but don't net after costs;
  - calibrating to a closing price that the bet could never get.
- **Learned here:** when a game holds many offsetting strikes, the floor sqrt(q(1-q)/games) halves the power: report the clustered error beside it (W174.1).
- **Learned here:** a normal curve fits prop counts badly at the ends (NFL receptions), and interpolating across wide strike gaps
  invents value (NBA assists) (W171.4). A leaf where every favourite happened to win needs a floor on its standard error (W173.1).
  An engine run on as-played lineups looks clever before lineups post: read it at 2 h, not 6 h (W173.3).
- **Learned here (W177):** report in-sample beside held-out: one reason score read +4.7c in sample and -4.0c held out.
- **Learned here (W179):** a distribution can pass a width test and still miss single integers badly (NFL margin 3); score key values beside the width. Grade the simulated output as well as the model feeding it: here the model passed and the draws did not.

## M2 Sports modelling (engines, player layers, availability)
- **Discipline:** sports analytics and statistics. **Evidence standard:** out-of-sample log loss against the market, game-clustered.
- **Methods by sport:**
  - **NFL:** play-level EPA / success rate; drive simulation; player usage shares (targets, carries, snaps) with hierarchical shrinkage
    to position priors.
  - **NBA:** possession-based pace × efficiency; minutes as a distribution, not a point; usage redistribution conditioned on who sits,
    using on/off data where free.
  - **NHL:** goals as Poisson / negative binomial with team and goalie effects (Dixon–Coles-style dependence for low scores); a confirmed
    starting goalie is first-order.
  - **MLB:** run expectancy by base-out state (Markov chain); batter–pitcher via log5 or regression to league means.
  - **Props:** zero-inflated or hurdle families where zeros are structural; negative binomial for overdispersed counts.
- **Reference class:** published sharp-market efficiency (closing lines are hard to beat); Syndicate32-level granularity is the bar.
- **Failure modes:**
  - **look-ahead:** a feature stamped after the price time; check every point-in-time join;
  - **double counting:** a factor counted in both the minutes and the rate;
  - **unregularized player means** on small samples;
  - **redistribution** to teammates in equal shares instead of measured shares.
- **Learned here:** use only games that started 4 hours or more before the quote, or last night's unfinished game leaks in (W171.5).
  NBA line moves are mostly over by 6 h before tip (W170.3).
- **Learned here:** with one rung per player, tilting to the contract's own mid only hands the market's price back: score against the mid unanchored (W175.1). "Dressed in
  the team's latest game" lists who plays far better than "3 of the last 10"; a stale list dilutes every player's price (W175.2).
- **Learned here (W177):** who is playing closed 40% of the NBA engine's gap to Kalshi; the five on the floor in-game did not (the difference from the usual rotation is gone within 5 minutes). Cut the gap by month and by team before choosing what to build next.
- **Learned here (W178):** pieces aimed at the same leftover error are fitted together and the sum judged; alone, two of three missed. A moving team rating did not beat the last 25 games until three-point luck was trusted less. Price an absence net of what the ratings hold; in low-scoring sports read the goals likelihood beside the winner.
- **Learned here (W180):** shrink a player's rate to his position, not the league: most of the hockey points lean was that. Fix trips or minutes before rates. Always run a plain level shift as a comparator: baseball's better hitter model only tied it. Test player worth against the same fit on team names.
- **Learned here (W181):** naming who plays and moving the margin are separate measures: the starter was right twice as often and the margin moved .05. When who plays is unknown, price across the likely lineups and report the loss.
- (183.1) Push one team, not both, when measuring how much players follow the game, or blowout minutes contaminate the size.
- (184.4) Run a level shift beside every recent-form term, and compare on the reader's own path (following the game, held to the team's points), not on the bare mean.
- (185.4, window) A form weight fitted on every player misprices the settled ones: the pilot said a cold star lands near his season average, and 186.3 disproved it on 710 rows: the recent-games price beats the season average, and the real fault was the blowout trim. Check a mean by group and by stretch, and look at one named star before shipping.
- (186.1) Score a fitted availability size against the dated fact alone before keeping it: for quarterbacks the date did all the work.
- (186.2) "Missed the last game" sorts availability by state, not by player value: test calibration inside value groups, and check that the base drops men who left the team.
- (187.1) Before correcting a bias, check that the judge that measured it carries only terms the live price has.
- (187.2) An empty availability input must be checked for age and fill, or it reads as a healthy team.
- (188, window) A draw that shares out a fixed team total cuts its star when the players' prices nearly fill that total: check drawn mean against price for every man.
- (188.4) Widening a skewed count draw at a fixed mean does not move the 25+ rate: fix the mean. Before sharing out a team total, check the production roster's expected minutes add to 240.
- (188.1) Running a new price and letting it lead are two switches; score both on one quote and pair by (ticker, ts).
- (188.3) Compare a second price only on draws reweighted to the market.
- (189.1) A lean can move while every pick stays fixed: count the two apart. (189.5) A passed push shows a cell is connected, never that it moves the right way; plant one dead and one live wire.
- (189.2) A push on margin and total moves assists and rebounds by 2c on 0% of rows: a game-script view does not reach them yet. (189.3) Solve an in-game start once a saved game and keep it on disk: each pass is a new process.
- (189.4) Hold a team's parts to its total only after removing men who will not play, and reserve what unlisted men take.
- (188.5) A block that depends on a source's terms reads them before it is written into a wave.
- (189, window) A cell is joined only when moving the game moves its decision: push it and count.

## M3 Market microstructure and execution
- **Discipline:** market microstructure. **Evidence standard:** net per filled contract after fee and spread, plus markouts.
- **Methods:**
  - adverse selection: Glosten–Milgrom, Kyle 1985 (informed flow);
  - fill probability as a function of queue position and time resting;
  - markouts (price move 1, 5 and 30 minutes after a fill) to detect being picked off;
  - fills vs non-fills win-rate comparison (E3);
  - the taker vs maker decision as expected edge minus spread minus the adverse-selection cost.
- **Reference class:** thin, retail-dominated books, where resting orders fill mainly when they're wrong.
- **Failure modes:**
  - counting paper rows as execution evidence (GG-527);
  - deciding resting fills without trade prints;
  - production-tape conclusions applied to demo (GG-2073);
  - ignoring that fill and outcome are correlated.
- **Learned here:** posting beats taking by about 2c but gets picked off from the back of the line, so always report best and worst queue
  place (W172.2). Waiting saves about 4c in NBA from 6 h to start and 0.3c in MLB: it is the spread narrowing, not the price (W172.4).
  A series missing from the fee table is counted, never charged zero (W172.6). Any post-then-take result needs a plain "wait and take" control:
  in W173.4 waiting alone saved 0.21c and posting added 0.28c on top (worst queue place). Re-run the route before the late take: by the last
  minute only 30 to 43% of 6 h picks are still the same bet.
- **Learned here:** score a resting bid on filled and unfilled rows side by side: in W175.4 the whole all-bids gain sat in the unfilled ones. A later mid is a sharper judge
  than settlement, but it deletes any gap between the mid and the truth: report both parts (Wave 176 audit). Take the gap and the move from different quotes.
- **Learned here (W176):** size the detectable effect from the fit half's per-game sd before the look (0.6c here, not the 2c guessed); score a pull rule per bid PLACED, not per fill: both rules that improved the fills lost value through the fills they removed.
- **Learned here (W179):** grade a model change on its distance to the market's price beside results: about a tenth of the games are needed. A gain measured against a flat guess moves with league evenness; check it against a per-season ceiling before blaming the model.
- (182.1) Cut any weight on a mid by the width of the book before reading it.
- (184.3) Score a resting order per order sent, unfilled = 0: a per-fill number can be five times the per-order one. Hold the setting out by date, not by market.
- (185.3) State power from games that have a two-sided book at the decision minute, not from games listed: in hockey props that is about a third.
- (186.4) In baseball about one prop market in five has a two-sided book four hours out; count those before stating power.
- (187.4) A pooled or shrunk standard error is not the noise of one game: check it times root n against the rows before a running test reads it.

## M4 Multiple testing and sequential evidence
- **Discipline:** statistical inference. **Evidence standard:** error control stated before the data.
- **Methods:**
  - **many cells at once:** Benjamini–Hochberg false-discovery control; Romano–Wolf step-down when the cells are correlated;
  - **looks over time:** e-values and e-processes (anytime-valid, Vovk & Wang; Grünwald, Shafer), mixture SPRT;
  - **few clusters:** pooled tests with partial pooling (hierarchical / empirical Bayes) across leaves sharing a mechanism; cluster
    bootstrap by game.
- **Reference class:** HYPOTHESIS_DOCTRINE I.4-I.6 parameters; frozen tests never change.
- **Failure modes:**
  - choosing the cell after seeing the results;
  - repeated peeking with a fixed-n test;
  - treating rungs or legs of one game as independent;
  - one survivor among many cells reported without its family's count.
- **Learned here:** size the sample against the effect you expect BEFORE the pull; more games with fewer contracts each beat more contracts
  per game (W133). Fix the fit, freeze it on disk, then look at the judge games once (W171.5, W172.3).
  Simulate the map builder on a fair market before trusting a count of armed leaves: "mean above zero" arms about 124 of 365 by luck. A leaf
  tested alone needs about 1,100 games to show a true 2c, 4,700 inside a big tree (W173.7).
- **Learned here (W181):** shuffling facts within a night is not a null when some facts are the same all night and the price drifts over the season: level by night first and check the shuffled median is near zero. Plant a pattern the method must FIND, not one whose shape it is told.
- (183 pilot) A cell learning alone from half its games predicted the other half worse than zero did (4.28c, 3.96c); starting from its neighbours, 3.24c, better in 40 of 40 halves. Never judge a thin cell alone.
- (183.2) Score shared estimates against assuming nothing as well as against learning alone: sharing always beat alone and mostly lost to nothing.
- (183.3) A game-clustered error on a handful of games that all won is near zero; floor it at sqrt(p(1-p)/quotes).
- (184 prep) Two misses in cents are comparable only on the same tickets: .26c on 2.6% hitters is not better than 11c on 37% hitters.
- (185.5) An arm needs its own running count of losses to be switched off; a capped, blended worth can stay above zero while the arm is losing.


## M5 Off-policy evaluation (Program DESK)
- **Discipline:** causal inference and contextual bandits. **Evidence standard:** paired comparison on the same logged opportunities,
  with the logging policy's selection accounted for.
- **Methods:**
  - **direct method:** replay the candidate policy on logged opportunities;
  - **inverse propensity weighting, doubly robust estimators** (Dudík, Langford & Li 2011) where the logged policy chose which bets were
    placed;
  - **self-normalized IPW** for stability;
  - **clipping**, with the bias it adds reported.
  - **policy trees:** learn a shallow tree of actions directly from per-arm rewards (Athey & Wager 2021; the policytree package). On logged prices
    every arm's payoff is known, so no propensity model is needed; the sample size and the tree's size set the error.
- **Reference class:** the baseline policy on the same rows. Never a different period.
- **Failure modes:**
  - **selection bias:** evaluating a policy only on opportunities the old policy chose to bet;
  - **ignored support:** the candidate acts where the logs never did;
  - **frozen rows leaking in:** sealed populations replayed (SEALS).
- **Learned here:** never choose markets by lifetime volume (`volume_fp`): it includes in-game trading and leaks the result. Choose from
  pre-game information (W173.1-3). Games quoted 24 h out are a selected set (W172.4). A route replay with the mid as the model price
  cannot test the engine's own arm (W172.5). A tree that bets nowhere has no detectable effect: also pre-state one arm on
  every row as the yardstick (W173.1).
- (183.6) A resting order only scales value by its fill chance, so a poor fill rate never removes a positive take; report cents added, not picks changed.

## M6 Correlated outcomes, parlays and the pot of gold
- **Discipline:** probability (dependence modelling) and betting-market economics. **Evidence standard:** combo calibration on settled
  outcomes by leg count, game-clustered.
- **Methods:**
  - **joint simulation from one game engine,** so correlation is structural, not bolted on;
  - **copulas** (Gaussian / t) where only the margins are modelled, with the dependence measured from history;
  - **favourite–longshot bias tests** by price bucket (Thaler & Ziemba 1988; Snowberg & Wolfers 2010);
  - **overround and implied-margin** analysis of RFQ quotes.
- **Reference class:** retail parlays are priced with a large margin and weak correlation handling: "beating buddy off his phone placing
  parlays, that's the first step".
- **Failure modes:**
  - multiplying leg probabilities (independence) for same-game legs;
  - judging calibration on a few hundred skewed outcomes without intervals;
  - mistaking a market maker's margin for a mispricing that can be taken.
- **Learned here:** first-scorer boards are not exclusive in settlement: sum the settlement values, not the yes results (W174.3).
- **Learned here:** a check for inconsistent prices fires falsely when the quotes come from different moments; use one snapshot (W170.2).
- **Learned here (W180):** football's key margins did not come out of fitted play rules; a fitted correction on the winning margin did. Apply it to the draws, so team, player and parlay legs stay on one game.
- **Learned here (W181):** check simulated links against history pair by pair: one shared team factor made two receivers rise together when they do not. Re-weighting games cannot fix period links; the spread of the total does.
- (182.5) A per-sport pass can hide kinds that do not pass alone; report every kind beside it.
- (182.4) Build the late-game state into the simulation (rates by score); re-weighting the final table fixes totals and leaves margins short.
- (182.3) Measure the joint on the layer that ships before building a fix.
- (184.5) On short NBA tickets the legs' market prices beat our simulated game and links add nothing visible; tickets people bought hold legs that were cheap, so never fit links on them.

## M7 Market efficiency and behaviour
- **Discipline:** behavioural finance applied to betting markets. **Evidence standard:** the effect survives costs and held-out time.
- **Methods:**
  - favourite–longshot bias;
  - overreaction and underreaction to news and line moves (momentum vs reversal by horizon);
  - closing-line value as a process measure, not the verdict;
  - the timing of information arrival (injury reports, lineups, goalies).
- **Reference class:** Levitt 2004 (bookmakers price to exploit bettor bias); efficient-market tests on sports lines.
- **Failure modes:**
  - **CLV mistaken for profit:** the verdict is net after costs, per arm;
  - **regime drift:** early-season vs late-season;
  - **narrative patterns with no mechanism:** log them, never promote them.
- **Learned here:** a gap at the mid can vanish at the ask, and early-season books can be one-sided: check both before counting games (W174.2). A zero from Kalshi's older MLB events means unmeasured (W174.5).
- **Learned here:** to ask who pays, score both sides of every print: gross must sum to zero, then fees decide (W172.1). Price a reaction
  test at a quote taken AFTER the jump (W172.3). Always reread the result without its best three games (W172.1).
  A gain makers had on small in-game prints does not carry to a taker before the game (W173.2).
- **Learned here (W176):** at NBA half time the winner mid did not move toward a score-and-clock price, so a gap there needs information the market lacks. Early-season KXNBAPTS lists 1 to 5 players a game: count quoted rows before sizing a props news test (62 of 854).

## M8 Sizing and risk (research only; Kelly 0 until G6)
- **Discipline:** decision theory and risk. **Evidence standard:** ruin probability by bootstrap (ADR-0048).
- **Methods:**
  - fractional Kelly (Kelly 1956; Thorp) with parameter uncertainty;
  - Kelly for correlated simultaneous bets (portfolio Kelly);
  - drawdown-constrained sizing;
  - empirical bootstrap of the realized P&L path.
- **Failure modes:** sizing on point estimates; ignoring correlation across same-slate bets; any positive Kelly before G6.
- **Learned here:** a half with no disaster game gives a tight, happy interval: show the other half and the uncapped loss beside it (W174.4).
- **Learned here:** report the average of the worst 1% beside the 1-in-100 night, and compare any sizing cut with simply betting less by the same
  amount (W173.5).
- **Learned here (W176):** a ticket-count limit misses same-game links; cap the game's simulated worst 1%.
- **Learned here (W177):** judge a risk-cutting rule (stop, exit) against a smaller stake with the same worst night: rules that looked protective lost to it. A $1 floor on unproven picks can swamp a sizing rule; report its cost apart.
- (183.5) Fewer legs that lean the same way raise the bad night per unit staked; the variance cut beat picking structures.

## M9 Data engineering on a 1 GB box
- **Discipline:** systems engineering. **Evidence standard:** measured peak memory and time, on the box, per step.
- **Methods:**
  - streaming over loading (`io_jsonl.iter_lines`);
  - columnar files (parquet) with column pruning;
  - chunked, resumable jobs with checkpoints;
  - the shared big_lock with a memory-room wait and a MemoryMax per step;
  - schedules placed against the measured evening gate.
- **Failure modes:**
  - a job measured on a Mac, then trusted on the box;
  - two heavy jobs at once;
  - reading the price archive without io_jsonl (breaks on compressed days);
  - a cap borrowed from a real-money constant (GG-1935).
- **Learned here:** no readback means UNKNOWN, never green; alert on missing output rows, not on a heartbeat (W170.7). Label every Mac
  memory figure as not the box (W171.3, W172.7). Start times come from the sport's own store, never expected expiration minus 3 h
  (W130). Kalshi history: one call a market, one request a second.
- **Learned here (W181):** a new job on a shared lock can starve the old one: lay out the start minutes first. Load one game's quotes, not the day's file (211 to 145 MB).
- (182.6) pyarrow's default pool keeps freed memory; set ARROW_DEFAULT_MEMORY_POOL=system before import and filter day files to the slate.
- (186.2) A daily file only counts if a scheduled run starts after it lands: hockey's goalies came at 16:00Z or later and the board ran at 07:05Z and 14:30Z.

## M10 Backtest validity, testing and reproducibility (folders 05, 06, 07)
- **Discipline:** quantitative research validation and software verification. **Evidence standard:** a second person gets the same number from a
  clean checkout, and the result survives a count of everything that was tried.
- **Methods:**
  - probability of backtest overfitting by combinatorially symmetric cross-validation (Bailey, Borwein, López de Prado, Zhu);
  - purging and an embargo between fit and judge when information overlaps; deflated performance for the number of trials;
  - tests that can fail: break the code on purpose and confirm the test goes red (mutation testing);
  - property tests on money code (gross sums to zero, fees never negative); golden files for frozen scorers;
  - pinned inputs: data hash, seed, commit and command beside every result.
- **Reference class:** the repo's own frozen scorers and `07_TEST_VALIDATION_EVIDENCE/VALIDATION_PLAN.md`.
- **Failure modes:**
  - a test asserting what is always true (four found in W172.8);
  - variants tried but not reported;
  - a cached file nobody can rebuild;
  - two engines giving two numbers and only one shown.
- **Learned here:** report a map's claimed net beside what it made on games it never saw: +3.2c claimed, -1.8c made (W173.6).
- **Learned here (W177):** check which players a study's as-of table contained: a missing row filled with zero is look-ahead. Check the baseline's mean against actuals before reading a difference. A test fixture copies a real server row, label included (GG-2175: props orders placed none for three weeks).
- **Learned here (W178):** a summed-minutes term fitted without an intercept soaks up each season's bias; centre it. Commit the files your tests read: `*.jsonl` is ignored by git.
- **Learned here (W179):** a frozen model file and the backtest table can come from different training years: compare coefficient vintage before code. In baseball, check run conversion (same plate appearances, measured base-running) before adding factors.
- **Learned here (W180):** hand a feature builder the game day at noon, not the kickoff time: a night game can leak into its own inputs and flatter the comparator.
- (182.2) A late-season totals flag changes sign between NBA seasons and fails held out; pricing the average of unlisted sitters made the margin worse.
- (182.1) Playoffs fall in one date block, so a playoff-only fix cannot be tested held out.
- (182.7) A parity check between research and live code found that no official "Out" mark ever matched; run it before the judged seasons are opened.
- (183 prep) Kalshi renumbered NBA and NFL lines between seasons (GG-2199): check outcomes against final scores before scoring anything.
- (183.4) `weekly.run()` outputs are pinned by golden files: add readers in `main()`; a job that writes lives in `scripts/`, not `12_EXPLORATORY`.
- (184.2) To compare two prices, seed both from one `as_of` and price both off one saved market list, or the difference is noise and coverage.
- (186.3) Before judging a price, check which price the row routes on: an engine change moved 862 prop rows and no side.

## M11 Model risk and governance (folders 03, 08)
- **Discipline:** model risk management. **Evidence standard:** effective challenge: someone able to say no has tried to break it, in writing.
- **Methods:**
  - US interagency guidance of 2026-04-17 (SR 26-2 / OCC 2026-13), which replaced SR 11-7: rigor in proportion to what the model can cost.
    It is written for large banks; we borrow the discipline, it does not bind us;
  - inventory by materiality, with an owner, a purpose and limits of use for each model;
  - outcomes analysis against realized results; drift triggers set before launch;
  - one decision, one record; superseded records say so.
- **Reference class:** a small trading desk's go-live file: `08_MODEL_RISK_GOVERNANCE/G6_GATE_CHECKLIST.md`.
- **Failure modes:**
  - a checklist signed from documents, not from the running system;
  - limits inherited from an older system;
  - two documents that disagree and nobody ranks them.
- **Learned here:** a "Last reviewed" date claims a check was done; do not refresh it without one (W174.6).

## M12 Reliability and operations (folder 10, with M9)
- **Discipline:** site reliability engineering. **Evidence standard:** the output row exists and is fresh, not "service active".
- **Methods:**
  - alert on missing or late output; error budgets; blameless write-ups that end in a mechanical fix;
  - a kill switch and a restore drilled end to end on a clock (NFR-03: 60 seconds);
  - staged rollout with a named rollback; capacity planned from measured peaks.
- **Reference class:** one 1 GB server with no on-call person: simple beats clever.
- **Failure modes:** a runbook never executed; an alarm nobody reads; a fix that lives only on the box.
- **Learned here:** a `big_lock` waiter that times out runs anyway, so a shared lock alone does not keep two big jobs apart: count BIG_LOCK_TIMEOUT first (W175.3).
- **Learned here (W178):** squared and absolute error rank usage forecasts differently; name the one the price needs. Kalshi's strike suffix N pays at N+1 in 2025-26 and at N in 2026-27.
- **Learned here (W179):** a row label written by one engine (NBAENG) can silently empty every filter that compares the sport; assert real values on a saved slate.
- **Learned here (W180):** a saved-slate test proves the path, not the cell; a cell is live only with its own row on the server.
- **Learned here (W181):** follow the item into the reader's rows: a reader returned nothing from a full file while its test passed. No test may touch the network: one went red by itself when the real report came out.
- (184.1) An alarm's own source test: make every loader the job uses fail; does the alarm still know what was due?
- (185, landing) Exploratory code writes only through `safe_out`, temporary folders included; a full check run needs a Mac that is not at load 100.


## M13 Security, privacy and compliance (folder 09 security)
- **Discipline:** application and supply-chain security. **Evidence standard:** the control was tested, not only documented.
- **Methods:**
  - threat model first: this repo is public and its box holds a trading key;
  - NIST SSDF (SP 800-218 v1.1; v1.2 is a draft); least-privilege tokens; a `permissions:` block in every workflow;
  - GitHub Actions pinned to a full commit SHA (GitHub's own guidance); ours use version tags today, all GitHub-owned;
  - secret scanning over the full history; key rotation that has been rehearsed; the exchange's rules read at source.
- **Reference class:** public repositories that hold deploy access.
- **Failure modes:** a secret printed in a log or a results file; text from a pull request run as a command; a site's block routed around.

## M14 Data contracts, integration and evidence from text (folders 01, 09 integration, 11, and Muse)
- **Discipline:** data engineering and information extraction. **Evidence standard:** a producer's file passes the consumer's own reader before
  anyone calls it delivered.
- **Methods:**
  - schema and allowed values checked at intake, bad rows counted and kept aside; one id rule written with an example;
  - event time and time-known stored apart, so point-in-time joins are possible;
  - extraction from text scored against a hand-labelled sample (precision and recall); every claim keeps its source and date;
  - each requirement traced from spec to code to test.
- **Reference class:** the five Muse feeds that failed intake in December (W126, W127).
- **Failure modes:** "delivered" with no reader (35 Muse files); an id left open; a summary replacing the record it came from.
- **Learned here (W176):** a venue's finished-game `first_seen` stamps are not event time; test the largest gap, not only span and order.
