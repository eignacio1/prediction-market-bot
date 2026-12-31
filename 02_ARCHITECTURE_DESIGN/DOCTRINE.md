# DOCTRINE — the binding strategy, in one place

**Last reviewed:** 2026-12-26 (SW-12: §1c one machine, how everything compounds, operator 12-25 23:26 PT) · 2026-12-25 (SW-12: §7 building frozen until what we own is joined, operator 17:49 PT) · 2026-12-25 (SW-12: §6 no market class goes first, operator 02:36 PT) · 2026-12-24 (SW-12: §7 engine pause withdrawn) · 2026-12-23 (SW-12: §7 auditor back on, a test must change what the bot does, operator 09:41 PT) · 2026-12-22 (SW-12: §7 main-line engine pause, operator 14:25 PT) · 2026-12-21 (SW-11 rules cleanup: §7 auditor retired 12-16, results first, few rules) · 2026-12-09 (SW-11: §1 unit of testing, operator 12-08 19:44 PT; §1a three phases, operator 12-08 16:13 / 16:16 PT; audited) · earlier 2026-12-04 (SW-10 doctrine review, operator 12-04 15:03 PT "Update the doctrine files for me - run the auditor on your update": §7 wave cadence, audit, drift cap, root cause, sources before "no source", D6 as built; §8 data sources, disk ceiling; stack table re-dated from each file; audited, DECISION_LOG SW-10 12-04 doctrine review) · **Owner:** the strategic window · **Review rule:** every wave close; a file in the
Doctrine stack below whose "Last reviewed" is older than 14 days is RED in the session-start scan (`scripts/doctrine_freshness.py`).

*Operator 2026-11-10 21:45 PT: "This CANNOT keep fucking happening. I don't want to keep building blocks that I'll need to fix eventually
bc of some shit you/another window reads thats 20 waves stale." This file is the answer: one short, dated statement of what is binding,
with sources. Where any other document disagrees with this file, THIS FILE WINS and the other document is stale - fix it or register it.
State (numbers, what is running) never lives here: it is the RUNNING SITREP at the top of `04_EXECUTION/ACTIVE_QUEUE.md`.*

## 1. What the bot is (operator 2026-11-10 21:35 / 21:41 PT; 10-26; 11-05; ADR-0077)
Layered decision trees that optimize every route. For every market the tree picks the ARM: **ride the market, fade it, momentum, pot of
gold, or no bet.**
- Layer 1 market state: price, move, ladder gap, book, time to start.
- Layer 2 filters built from the depth factors: matchup, lineup / usage, rest / travel, refs, weather, PAM, qualitative.
- Layer 3 a tree per cell that chooses the arm, depth set by horizon (ADR-0068).
- Then risk / sizing (Kelly 0 until G6, ADR-0048 / ADR-0076) and execution (fills that are not picked off, ADR-0072).
- The engine's simulated probability is one input to the tree, never the bet by itself.
- **A test that says "this pattern does not beat the market" is a ROUTING result** ("routes it to the correct path so that loss still
  WINS"), never a stop. Frozen tests judge cells and leaves; they never gate building (operator 11-09 21:29 PT).
- **A factor is APPLIED when it is a tested split in the tree**, scored per leaf: net after costs, held out, per arm. "Model Brier vs
  market" may be reported; it is never the verdict.
- `model_p > market + vig` is the FADE arm's entry rule, nothing more.
- **The unit of testing (operator 2026-12-08 19:44 PT, B-198: "Proceed with recommendations for those decisions").** New forward tests judge a
  split or mechanism pooled across its leaves, with sequential monitoring, and state their detectable effect and decision date this season
  up front; no new leaf-level forward test is judged at an n too small to see its stated effect at 80% power (e.g. 15 games). Fill-based execution tests follow once the demo fill path is restored.
  Leaves still route (that is the architecture); what changed is the unit a verdict is issued on. Why: a leaf judged at ~15 games can only
  see about +-19c a contract, 1 BH pass in 83 leaf looks rests on an sd set by one or two losses (STEPBACK_W150_1), and the one earned leaf did not replicate on independent
  data (W152.2, -0.4c on 196 games). Frozen tests run to their own looks unchanged (HYPOTHESIS_DOCTRINE I.6).
- Worked example (operator 11-10): simulations say the favourite wins 39 of 40; at 90c ride (+7.5c, small fee); at 97c no bet (+0.5c,
  one upset costs ~32 wins). The tree checks the simulation AND the price.

## 1a. Three phases around every decision: preparation, incident, post-incident (operator 2026-12-08 16:13 / 16:16 PT)
> "I'm thinking about the decision tree as preparation, incident, post incident" ... "this structure was always assumed given my rigorous
> back and forth on how I wanted this to be a decision tree router not a "i think the 9ers will win so we bet $200 on the ML" bot but it's
> good to get it documented so we can layer accordingly"

The layers in §1 say WHAT the tree uses; the bands in §5 say WHEN it decides; the phases say WHERE in a decision's life each piece works.
Every component belongs to exactly one phase, and each phase is built, run and measured in its own right.
- **Preparation** (before the decision): everything that turns the world into inputs. Data and its intake (box feeds, Muse's archive),
  the per-sport engines and their simulated probability, PAM, the depth factors and their point-in-time features, market-state tracking
  (price, move, ladder, book, time to start), pre-registrations.
- **Incident** (the decision and its execution): the tree, at its band, reads the prepared inputs and picks the arm per leaf; risk / sizing
  (Kelly 0 until G6); the order is placed and fills or does not. Each (cell, band) decision is its own incident; in-play bands decide repeatedly.
- **Post-incident** (what happened, and what it teaches): settlement; per-order attribution - filled or not and why, price after the fill
  (markout), closing-line value, the model and the market each against the result; scored looks; and the routing change a pre-registered
  look allows, made as a reviewed, versioned change (never an automated refit in production; models stay frozen, Hard Rule 4; changes to
  frozen tests are the operator's). It is the phase that closes the loop.
- **Two clocks.** The bet's clock (prepare -> decide and fill -> settle and learn) and the game's clock. A goal, an injury or a lead change
  starts a new decision on the game's clock: the in-play bands run their own preparation, incident and post-incident. The momentum arm can
  trade on either clock (pre-start and in play).
- **Layer accordingly.** A component is reported with its phase, and the built-vs-running measure (R1 / R2, CLAUDE.md north star) is
  reported per phase, by component kind (n/a until B-203). A thin phase is flagged and gets a block alongside the build, never instead of it
  (the build continues on every lane, operator 11-09; ranking 10-27). As of 2026-12-08
  preparation is the deepest phase and post-incident the thinnest (the forward fill sample stalled for five days: flagged 12-06 but not verified, then confirmed at H-EXEC-4 Look 2 on 2026-12-08).
- This is not a betting bot that backs a pick ("I think the 9ers will win, $200 on the moneyline"). The tree routes; the phases make sure
  what it routes on is prepared, executed and then learned from.

## 1c. One machine: how everything we own compounds (operator 2026-12-25 17:31 to 23:26 PT)
> "OUR GROWTH COMPOUNDS. The information we gather compounds, the assets we build compounds, the calculations we learn compounds."
> "A single bet ... could route into multiple cells at one time, and could result in MULTIPLE DIFFERENT BETTING STRUCTURES at one time"

Every cell stays its own specialist: its market, its band, its trees, its betting structures. None stands alone. All read from the same shared layers (information, the games, quant, execution, results) and
write back to them. **Never reduce this to one price, one number or one bot per sport** (he rejected each on 12-25: "THE SEGMENTED BOTS WOULD LITERALLY DO THE OPPOSITE"). ADR-0073's one engine per sport is a shared layer under the cells, not a replacement for them.
- **Down:** a better fact, game or calculation reaches every cell it touches, then every tree and structure under those cells.
- **Across:** what one cell learns is the starting point for the next line, band, market and sport, which check it on their own games.
- **Back up:** every result, fill and miss corrects the layer that caused it, so every cell gets the correction.
- **A result that could reach thirty cells and reached one is not finished.** A loss is kept with what it was tried with.
- Shared changes are checked at every cell they reach, facts that say the same thing count once, and frozen tests keep their own inputs.
- **What is not joined yet** is the review of 2026-12-26: 19 areas, each with a home, in `04_EXECUTION/ROLLING_BACKLOG.json` (`review`). Its rows are never deleted.
- Enforced: `session_start.py` prints the open rows and what terminals left for the window; the preflight refuses a block with no `TRAVELS:` line; `prepush_check.py` refuses a handoff with no `travelled:` line; CI refuses a lost row or a disconnection.

## 1b. Where we are, and the words we use (operator 2026-11-10 21:56 PT)
> "I literally do not want a single fucking chance of you or any window coming up to me talking about "no edge" bc we can't beat the
> fucking market we are SO FAR AWAY from anything that will be ready to beat the market - for fucks sake we can't even tell which PG's
> shoot better in the mid range with 2 minutes left when their lineup is filled with defensive players against a team ranked #4 in
> defensive rating but #22 in perimeter shooting + #16 in clutch defensive rating. WE ARE SO FAR AWAY."
- The project is at the start of the depth it needs. A cell, pattern or factor that loses to the market today is reported as a ROUTING
  result ("routed to ride / no bet in these leaves"), never as "no edge", "blocked", "ruled out" or a reason to stop.
- In words, RULED_OUT is reserved for a market that cannot be traded at all (no book, no liquidity, no data); it never means "our model
  lost".
- **What a losing look closes (operator 2026-11-11 16:51 PT):** "a cell being closed isn't just closing the "fade arm" - it's closing THAT SPECIFIC HYPOTHESIS, for future research and development that we'll circle back. ... a cell closing shouldn't mean anything is being closed but a test." A pre-registered look that loses closes THAT TEST - this
  hypothesis (this model, this cell, this comparison, this look) - and parks it for future research and development we will circle back
  to. It closes no cell, no market and no arm: the cell keeps logging, and every arm (fade included) stays open to a new hypothesis - a
  different model, filter, leaf or horizon. Human-facing text says "hypothesis closed (<EXP-id>, parked for R&D)", never "ruled out",
  "fade arm closed" or "cell closed". (Supersedes the 11-10 21:59 PT reading "fade arm closed (routed)"; W112.2 moves the code from
  closed arms to closed hypotheses.) The operator: "This isn't a cop out - this is a complete understanding that despite the 8+ months of
  work - we haven't come close to building out the bot in the substantive fashion (regarding wired execution) that I had anticipated."
- Reports lead with what was built and which arm each leaf goes to; a model-vs-market number, if given at all, comes last.

- **The project is judged at optimum, not before** (operator 2026-12-23 17:26 PT): "The question is this: once we HIT OPTIMUM, my north star, running clean green and on auto --- and we STILL lose
  EVERYWHERE (assuming we did the research and tested the quants/quals in the interim) -- then we can have a realistic convo about where to position this project. But until then -- what you (and every
  other window) is doing is essentially like asking a toddler to manage a long/short portfolio sleeve and you get pissed when it can't grab beta correctly, let alone alpha."
  Window's reading: until then a losing number says which piece to wire or fix next, never whether the bot works. Research and testing go on. Built-and-running is reported apart from winning.
  Unchanged: no real capital, Kelly 0, frozen tests, and profit as the score of a leaf.

### 1d. The foundation, and developing from it (operator, 2026-12-30 20:52 to 21:04 PT)

> "if you're ever going to R&D a method, a hypothesis, or test an arm/asset/tool that we're developing - it NEEDS to be partitioned against the ENTIRE basis of the project, otherwise it's almost like we're trying to build 1000s of individual betting bots, instead of 'one'."
>
> "it would tackle every single routing decision, segment those pecularities, and build from root to leaf ... From that one game -- we honestly have 1000s of routing opportunities"

> "'one shared test' is a really bad dilution of my vision. That can't possibly account for 100s of 1000s of different exploratory betting possibilities. It's about building the foundation and developing from there"

The foundation is what every exploration stands on: one game with every betting line available on it, the decision trees and routes that explore each arm on each line, and what each route has already taught us. On it, any number of different ideas are explored, each in its own shape and at its own depth. No single test, tool or score stands for that. What they share is the ground, not the method.

> "'one game that prices everything the same way' is another form of the same dilution. We have one game -- it takes every possible betting line available for that environment, then it explores through our decision trees and routing mechanisms each arm accordingly, meaning it could hit every single applicable arm but with different pricing points in each string. That's also why we have quant trading mechanics built on time horizons -- to assist with the execution and deployment of these arms" (12-30 21:23 PT)

> "Teams get hot, they go on runs, teams get cold and the game slows down - players go on streaks, players get injured. 'one' price throughout would not be able to account for those"

What is shared, and what is not (the window's reading of the two quotes above):
- **Shared: the game itself.** Who is playing, the score, the clock, who is hurt, who is hot. Every line on that game reads the same facts as of the same moment.
- **Not shared: the price, the arm, the tree, the timing.** Each string (a line, an arm, a time horizon) has its own pricing point. One game can hit every arm that applies, at different prices. Bets on one game must not contradict each other about the facts; that is not the same as sharing a price.
- **It moves.** A run, a cold spell, a streak or an injury changes the game, and each string re-prices at its own pace.
- **The horizon sets how much thinking fits.** A very short trade cannot run the full tree live; a longer one can (section 5). His 10 seconds and 5 minutes were examples, not thresholds.
- **Words:** say "one game, every line, every arm that applies, each at its own price and time". Never "one price", "prices everything the same way" or "one shared test".

> "What does it have to be our own price -- stop eliminating options lol that's literally the purpose of having decision trees is just to optimally route options" (12-30 22:09 PT)

- **Options are routed, never removed.** Our price is one view, not an entry ticket. Missing evidence, a weak price or a bad past is something the tree weighs; it does not take the option off the board. An option is absent only when the trade does not exist at that moment. (What may be sent as a real order is another matter: Kelly 0 and G6 are unchanged.)

We build one by one. We explore against everything. A method, hypothesis, arm, asset or tool is placed on that board, not beside it, and what it finds is written as a tree: did it help the game (root); by sport, bet type, band, side
and price (branches); by the situation it is about, such as men out, rest or a wide spread (leaves); at each leaf, did the decision change and was it better after costs. The verdict is where it is used and where it is not, never one average.
What keeps it honest (the window's method): one judged question at the root, declared first; the leaves describe, and a leaf leads only after it holds on new games; the count is games, not bets, because one game's bets win and lose together (462 bets a night acted like 81); a thin leaf leans on the branch above it.
Why it was written: W189.4's minutes rule added nothing measurable on this season's average, while on 2025-26 the whole change was worth -10.2 squared points with five or more men out and -0.4 with two or fewer.

## 2. The scale (ADR-0073, operator 10-13)
One deep engine per sport at Syndicate32-level granularity or deeper, every factor class built once point-in-time, one joint simulation
pricing the whole board (moneyline, spread, totals, team totals, props, parlays). Free data first; a paid-only factor is a registered gap.

## 3. The betting architecture (ADR-0075, operator 10-14 "EDGE")
Aggregation > interpretation > application. The eight components per sport: decision trees, filtering mechanisms, cluster designs,
cross-reference compatibility, momentum looping, temporal evolution, structural tensions, seat interface. The granularity index
(`GRANULARITY_INDEX.md`): the split, its rank vs history at the same point of a season, the matchup cross, the market map, the application.

## 4. Pricing (operator 10-21)
Start from the market's own probability plus out-of-sample-tested factor adjustments; a real bet gate; one pooled test per sport.

## 5. Horizon (ADR-0068)
Tree depth is governed by decision horizon: the longer the horizon the deeper the tree; a shallow tree must be paid for in measured speed.
Pre-game first, then carry the granularity inward.

## 6. Market classes (operator 09-25, 10-16, 11-05)
The pot of gold (big hitters, longshots, parlays) is an ARM of the same tree now, not a phase after the standard board: "we should have
the pot of gold decision trees routed in too" (11-05). It is built alongside the standard board (W110.4 built the same-game correlation
it needs). **No market class goes first. Game lines, props and parlays are all valid; when a price is weak, the model is what gets fixed**
(operator 2026-12-25 02:36 PT: "main game lines are valid betting structures we just have dog shit models trying to work with them").
"Beating buddy off his phone placing parlays, that's the first step" (10-16) is where the pot of gold hunt starts, not an order for the board. Accumulation across every arm, "every damn cent", with the pot of gold one of the arms.
*(Superseded 2026-11-11: "Standard board first" / pot of gold "after the standard board is built", operator 09-25 - stale since 11-05.)*

## 7. How work is chosen
- **Everything we own works together, or the work is not finished** (operator 2026-12-25 17:46 PT: "how are we going to actually improve, if everything that we built isn't being used ... in a fashion that allows our
  assets/research/work to build on each other?"; 17:49 PT: "Yes I approve BC THAT SHOULD'VE BEEN HAPPENING"). From Wave 183 nothing new is built until what we own is joined, in all four sports: the shared game, the quant, the
  trees, the fills. A block is finished only when the bot decides differently because of it; "passed, off" is not finished. A piece that cannot go live yet is not built yet. At each close the window shows the operator one real game: what
  improved and which decisions changed. None changed = the wave failed. Only he lifts this. This stands above the ranking below and the lanes. Shadow and demo only; the frozen tests and real capital keep their own rules (§8).
  Enforced: `wave_preflight_check.py` (refuses new subjects), `rolling_backlog.py --check` (refuses DONE the code does not show), `tests/test_connection_map.py` (refuses a disconnection).
- Four pillars and the distance table (CLAUDE.md § "What winning looks like"); every block names the measure it moves.
- Ranking (operator 10-27): 1 market-anchored, 2 one engine per sport, 3 granularity, 4 quant, 5 architecture, 6 PAM, 7 Muse, 8 expansion.
  PAM's place in the ranking is not its weight (operator 11-24 22:55 PT): "it's so valuable like unbelievably valuable that's the literal
  inception of my "granularity index" idea" and "it's not even 1/4 built out yet".
- **Engine work is chosen by what reads the price, not by the calendar.** An engine is an input to every tree, prop, parlay and in-game price (§1), so making it right is building, not chasing the mid. A block names the
  tree, line or prop that will read the change; error against results judges it; the gap to Kalshi is reported, never the verdict (ADR-0077 items 3 and 4). (Replaces a pause for Waves 171-180 that the window proposed on
  12-22 and wrote up as the operator's ruling. Withdrawn 2026-12-24 after review; operator 17:05 PT: "When the fuck did I "pause engine work"?"; 17:09 PT: "GOOD STRATEGIC DESIGN TAKES CARE OF TACTICAL ISSUES ALONG THE WAY".)
- Wave size is the operator's ask each wave (WINDOW_RULES 5); which blocks fill it is the window's call (11-05); the build continues on
  every lane (11-09). Nothing time-dependent goes in a block (operator 11-28: "no point of having anything in the wave block if its time
  dependent"): the window does timed steps itself.
- Build blocks, not administrative ones: "Unless there's something red alert - no need to send an administrative block ... Let's build
  out the bot" (11-20). An operator side-project note goes to the backlog, not into a wave, unless he pulls it in (11-23 16:22 PT).
- Doctrine check at every wave close (W48): the premise and its strongest counter-evidence; something said but not built.

- **Progress is counted by profit, never by activity** (operator 2026-12-04 08:39 PT: "Always count by profit (theoretic at this point since
  we're shadow logging)"). A cell passes D6 layer 5 (per-leaf held-out net per arm) only on measured net after costs per leaf, not on
  games logged. While a leaf is shadow-only, that net is theoretical: scored from its logged rows at the price it would have paid. It is
  labelled theoretical until fills replace it. As built (W143.1, `coverage.py`): a non-NO_BET leaf of the frozen v1 map with >= 10
  held-out games and a held-out mean net > 0; the 90% lower bound is reported beside it. That is **interim**: the operator rejected the
  point-estimate-vs-lower-bound choice (12-04 15:35 PT: "Profit needs to be regression backed against quant mechanics based on the type of
  bet that's being made, market, size etc etc. I'm not going to give  abasic answer for that"). Profit is a regression-backed estimate of
  net after costs per bet, conditioned on its mechanics (arm, market family, band, price, size, placement, fees, spread), game-clustered,
  held out (SW-10 D8, backlog B-179). **Acceptance is banded** (operator 12-04 15:39 PT: "our ACCEPTANCE for "profitability" can be
  banded. We don't have enough here yet to definitively base it on one metric - so we can proceed with a range"): a leaf is reported in
  the band its evidence reaches, from a positive estimate (loose) to a held-out lower bound above zero at judged n (strict), and D6 is a
  range, not one number (SW-10 D10). Each band edge is pre-registered with its derivation, never picked by hand. Interim, before B-179:
  14 cells at the loose end, 1 at the strict end (12-04).
- **Waves are drafted when the operator says, after the current wave finishes** (operator 2026-12-04, SW-10 chat: "you'll draft and audit
  the next wave when I say - not before the current wave finishes"). **The wave auditor is back on since 2026-12-23** (operator 09:41 PT: "Yes I'd PREFER to let you guys fly but I CAN'T BECAUSE YOU CAN'T BE TRUSTED TO DO IT YET ... So turn it back on"): one read-only
  agent audits every wave draft before it is sent (`04_EXECUTION/AUDITOR_BRIEF.md`), while the window lands the previous one. The 12-16
  retirement was a misreading of "I'd prefer to let you fly". The window still checks every fact itself while writing.
- **A test must change what the bot does** (operator 2026-12-23 09:41 PT: "you just keep spinning deployment into terminals so everybody could
  dick around with dog shit models and say "not beating the market no edge" a million times - as if you're actually doing something about
  it"). Every block states what the bot does differently if it works and if it fails; a block that can only add another losing verdict is not sent. The 11-30 / 12-04 auditor text is archived verbatim in `00_ADMIN/RULES_ARCHIVE_2026-12-21/DOCTRINE_until_2026-12-21.md`.
- **Results first, tactics perfect** (operator, SW-11 chat 12-16 .. 12-18): "small fixes that end up needing to be 'fixed' or 'reworked'
  again later because we lacked vision or strategy is useless"; "the better aligned you are with strategic design - the tactical fixes get
  worked inside those blocks ANYWAY"; 12-18 13:28 PT: "if you're not going to do the strategic design well you have to at least be perfect
  with tactical design"; 12-18 20:54 PT, on a wave of four fix blocks: "lol you're using an entire wave for 4 separate fucking fixes and only
  1 for something actually directed at movie shit smfh cmon". Rule: `WINDOW_RULES.md` 3 and 4.
- **Every block deploys the best its domain offers** (operator 12-21 21:50 PT: "it needs to deploy THE BEST that domain has to offer for
  resources --- the concept of: you're the most influential and knowleadgable Marine Biologist the world has ever known, oh and by the way
  your brain is a supercomputer and your canvas is the world wide web"; 21:52 PT: "We built quick but we need the quality to match our
  agility"). The methods per domain live in `04_EXECUTION/WAVE_BLOCKS/METHODS_LIBRARY.md` (one idea from PDTP's Knowledge Loading). Full PDTP
  stays a tool, never a per-block mandate (21:53 PT: "PDTP - and all it's structure -- is supposed to be a tool, not a mandate"). Every block carries a
  `METHODS:` line, and the wave checker refuses one without it.
- **No terminal builds until its expert is loaded** (operator 12-22 22:04 PT: "We're at a stage where I don't want anything being done on
  terminals until we load the best expert for whatever it is that terminal is executing on"). Each block has an `EXPERT:` line; the terminal
  commits a ten-line expert sheet before any code, pull or score; the library covers every scaffolding folder (M1-M14), not only the quant
  ones. Enforced by `wave_preflight_check.py` and `prepush_check.py`. It is a sheet, not a PDTP run.
- **A gap is OPEN only while it is consequential now** (operator 12-21 21:35 PT: "are you really telling me we have 189 gaps that are so
  consequential at this current stage ..."; yes 21:37 PT). A concrete defect on main today that affects something live or a test stays OPEN
  with a one-line reason. Superseded work, notes with no concrete defect, and duplicates close with that reason as the evidence (supersedes
  D15's "close only with evidence of a fix", 12-06). Ideas that still matter go to the backlog, not the gap log.
- **Few rules, the rest mechanized** (operator 12-18 22:46 PT: "The biggest issue is the more the rules list grows -- the higher likelihood
  you guys just don't apply any of them. It's the same as almost having no rules"; 12-21 15:58 PT: "proceed with rules cleanup. Don't fuck it
  up"). The window keeps at most ten judgment rules; every checkable rule lives in a script (`WINDOW_RULES.md`, table at the bottom).
- **Drift** (operator 2026-12-03: "Too much drift again - realign yourself pls"): the window's rule after error W81 is at most one
  PLUMBING block per wave unless a live arm is down (WINDOW_RULES 3; `wave_preflight_check.py` counts them). Two consecutive waves that move no pillar is drift, flagged
  unprompted (CLAUDE.md).
- **The backlog is the conceptual roadmap** (operator 2026-12-05 00:18 PT: "I fear I'd be disappointed if they weren't already positioned in
  some fashion within our backlog. I mean --- the backlog is our conceptual roadmap"). What a mature desk runs that the bot does not
  (portfolio risk, capacity, edge decay, closing-line value, research throughput) is held there as tickets, not only in chat.
- **Root cause, not symptoms** (operator 2026-12-02: "Why the fuck wasn't fix 1 implemented already? How many fucking blocks have we sent
  trying to fix the box"; error W79): a recurring box problem gets its root-cause fix into NOW with a burn-down measure, not another
  incident patch.
- **Search before saying "no source"** (operator 2026-12-03 23:00 PT: "What is ESPN the only source for NBA box scores? Be fucking real";
  error W82): the window checks free alternatives itself before telling him something has no source.

## 8. Guardrails
No real capital; Kelly 0; pre-registration before a cell's first row; no score read below judged n; installs only on the operator's
named approval; demo / paper actions are plumbing.

**Every closed cell is provisional (operator 2026-11-10 22:03 PT):** "every single "closed" cell will get reopened once I feel the project
is at a suitable state. We're clearly not even close to that yet lol". A cell whose test lost keeps logging, is never
deleted or treated as final, and its closed hypothesis is revisited when the operator says the project is ready - his call, not a
window's. No window or block applies a new RULED_OUT to the registry for a model that lost (operator 2026-11-10 22:10 PT; 11-11 16:51 PT:
only the test closes).

**Money follows proof (operator, 2026-11-28 17:23 PT):** "No I'm not buying a bigger fucking server you know how much money I
spent into this project AND WE AREN'T EVEN CLOSE TO WHAT I'D LIKE YET???? When I see multiple cells green I'll give the project
as much money as it fucking likes - right now absolutely not." $0 on infrastructure until multiple cells are green; capacity
problems (the 1 GB box, GG-2014) are solved in code. The 80% disk ceiling on installs is not raised (operator 11-24 18:33 PT, "Approved on
rec for both"; GG-2049).

**Data sources (SW-10 D1, D5; operator 2026-12-03, 12-04):** free first. A source that blocks the box is **never routed around**: no other
host of the same site and no way around the block (D1: "do NOT switch to another ESPN host or route around the block"). It is replaced by
a different, permitted source on its free plan (API-Sports, nflverse, Kalshi's own `result`), or registered as a gap. Terms are recorded
in DATA_SOURCES.toml, not a gate (operator 12-04: "Who fucking cares about the fucking terms"). Whether the vendored NBA schedule
(sportsdataverse, which republishes ESPN's) fits D1 is the operator's open W139.1 confirm. Every external feed, and the arms that would go blind without it, is
registered in `02_ARCHITECTURE_DESIGN/DATA_SOURCES.toml`. Keys live on the box env only, never in chat or git (NFR-05).

**Retired: the day-1 throughput target (operator, 2026-11-30 16:44 PT):** "that was a doctrine that was made on day 1 lol it's clearly stale". "Design for hundreds to ~1,000 evaluations per
game, routed per bet" is no longer doctrine and nothing is built or judged against it. It was removed from CLAUDE.md, ARCHITECTURE_OVERVIEW.md,
EXECUTION_BANDS.md and code comments the same turn. ADRs 0022 / 0023 / 0025 / 0026 / 0034 cite it in their June rationale; they are immutable
history, and their capital-sizing rules are inert under kelly 0. They are re-derived at G6 without it.

## Doctrine stack — every file below carries a "Last reviewed" line and defers to this file
| File | What it holds | Last reviewed |
|---|---|---|
| `CLAUDE.md` | read first by every session: Right now (generated block checked against code, `scripts/claude_md_now.py`), architecture, north star, rules | 2026-11-26 |
| `02_ARCHITECTURE_DESIGN/DOCTRINE.md` | this file | 2026-12-04 |
| `03_DECISIONS/ADR-0077_multi-arm-routing-doctrine.md` | the multi-arm routing rule | 2026-11-24 (decision text unchanged) |
| `02_ARCHITECTURE_DESIGN/STRATEGY_OVERVIEW.md` | strategy history and the strategies A-J | 2026-12-04 (body rewritten 2026-11-18, W120.4) |
| `02_ARCHITECTURE_DESIGN/ARCHITECTURE_OVERVIEW.md` | system components | 2026-12-04 (body rewritten 2026-11-18, W120.4) |
| `02_ARCHITECTURE_DESIGN/HYPOTHESIS_DOCTRINE.md` | how hypotheses are stated, tested, judged, parked and revisited; the registry of every hypothesis | 2026-12-04 (new 2026-11-20, operator 10:10 PT) |
| `02_ARCHITECTURE_DESIGN/DECISION_ROUTING.md` | the router | 2026-12-04 (body rewritten to the router as built) |
| `02_ARCHITECTURE_DESIGN/COVERAGE_TARGET_MATRIX.md` | the coverage target | 2026-11-24 |
| `02_ARCHITECTURE_DESIGN/EXECUTION_BANDS.md` | bands, live registry | 2026-12-04 (Live Registry points at the code) |
| `02_ARCHITECTURE_DESIGN/GRANULARITY_INDEX.md` | the granularity index | 2026-11-24 |
| `01_SPEC/PREGAME_FEATURE_ARCHITECTURE.md` | pre-game feature classes | 2026-11-24 |
| `00_ADMIN/README.md` | navigation hub | 2026-12-04 |
| `.claude/commands/strategic-handoff.md` | the window's protocol | 2026-11-24 |
| `.claude/commands/status.md` | the status command | 2026-11-24 |
