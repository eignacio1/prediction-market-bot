# Methods library: the best each domain offers, per block

**Last reviewed:** 2026-12-23 (SW-12: toolbox and lessons added). **Lessons harvested through: Wave 172.** Operator 12-21 21:50 PT: "it needs to deploy THE BEST that domain has to offer ... you're the most
influential and knowledgeable [expert] the world has ever known, oh and by the way your brain is a supercomputer and your canvas is the world
wide web." This file borrows one idea from PDTP's Category 02, Knowledge Loading (`00_ADMIN/Princeton Protocol.txt`): know which methods a
domain offers, and use the best of them. **It is not a PDTP run.** PDTP is a heavy tool, used only when a question warrants it (operator
12-21 21:53 PT: "PDTP - and all it's structure -- is supposed to be a tool, not a mandate"); the operator or the window calls it, in its own
session. A block's METHODS line is a few names and a short search. For each
domain it gives the primary discipline, the methods to reach for, the evidence standard, the reference class and the classic failure modes.
PDTP names the anti-pattern this file exists to stop: "'Domain expertise' written as generic ('statistics') with no method choice."

**How a block uses it.** Every block carries a `METHODS:` line that names one or more sections below (the wave checker refuses a block
without one). The terminal:
1. **Loads those sections before building.** It works as the leading expert in that exact problem.
2. **Searches the web for current best practice on its specific question**, 10 minutes at most, for a method newer or better suited than
   the ones listed.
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
- **Learned here:** a normal curve fits prop counts badly at the ends (NFL receptions), and interpolating across wide strike gaps
  invents value (NBA assists) (W171.4). A leaf where every favourite happened to win needs a floor on its standard error (W173.1).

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
  A series missing from the fee table is counted, never charged zero (W172.6).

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

## M5 Off-policy evaluation (Program DESK)
- **Discipline:** causal inference and contextual bandits. **Evidence standard:** paired comparison on the same logged opportunities,
  with the logging policy's selection accounted for.
- **Methods:**
  - **direct method:** replay the candidate policy on logged opportunities;
  - **inverse propensity weighting, doubly robust estimators** (Dudík, Langford & Li 2011) where the logged policy chose which bets were
    placed;
  - **self-normalized IPW** for stability;
  - **clipping**, with the bias it adds reported.
- **Reference class:** the baseline policy on the same rows. Never a different period.
- **Failure modes:**
  - **selection bias:** evaluating a policy only on opportunities the old policy chose to bet;
  - **ignored support:** the candidate acts where the logs never did;
  - **frozen rows leaking in:** sealed populations replayed (SEALS).
- **Learned here:** never choose markets by lifetime volume (`volume_fp`): it includes in-game trading and leaks the result. Choose from
  pre-game information (W173.1-3). Games quoted 24 h out are a selected set (W172.4). A route replay with the mid as the model price
  cannot test the engine's own arm (W172.5).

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
- **Learned here:** a check for inconsistent prices fires falsely when the quotes come from different moments; use one snapshot (W170.2).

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
- **Learned here:** to ask who pays, score both sides of every print: gross must sum to zero, then fees decide (W172.1). Price a reaction
  test at a quote taken AFTER the jump (W172.3). Always reread the result without its best three games (W172.1).

## M8 Sizing and risk (research only; Kelly 0 until G6)
- **Discipline:** decision theory and risk. **Evidence standard:** ruin probability by bootstrap (ADR-0048).
- **Methods:**
  - fractional Kelly (Kelly 1956; Thorp) with parameter uncertainty;
  - Kelly for correlated simultaneous bets (portfolio Kelly);
  - drawdown-constrained sizing;
  - empirical bootstrap of the realized P&L path.
- **Failure modes:** sizing on point estimates; ignoring correlation across same-slate bets; any positive Kelly before G6.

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
