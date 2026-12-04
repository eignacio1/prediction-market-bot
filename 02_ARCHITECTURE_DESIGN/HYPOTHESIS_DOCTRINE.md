# Hypothesis Doctrine — how this project asks questions, and every question it has asked

**Last reviewed:** 2026-12-03 (W138.3: EXP-POTEVID-001 row in II.5; earlier W135.1: §II.9 edge map folded in; earlier W129.5: §II.8 historical backfill, registry check; W129.3: EXP-MLBENGINE-SPLIT-2027 registry row; earlier W124.1: Part II Consequence cells carry judgeable dates from the power ledger). **Binding with:** DOCTRINE.md (wins any disagreement), ADR-0077 (multi-arm routing).
**Operator, 2026-11-20 10:10 PT:** "a scaffolding matrix or a dissertation eliciting the protocols and procedures / operations / testing /
parameters etc etc that you'd like to have FOUNDATIONALLY (we can't bottleneck it by being too specific yet - needs to have enough
dynamism to conceptually grow) ... let's get a Hypothesis Doctrine doc where we have all hypotheses (including ones parked for R&D)
listed in comprehensive detail."
**Operator, 2026-11-11 16:51 PT (DOCTRINE §1b):** "a cell being closed isn't just closing the 'fade arm' - it's closing THAT SPECIFIC
HYPOTHESIS, for future research and development that we'll circle back ... a cell closing shouldn't mean anything is being closed but a test."

Part I is the scaffold: what a hypothesis is here, how one is born, tested, judged, routed and revisited. It is written at the level of
principle so it can grow; the numbers in it are defaults, and every one can be changed by a dated entry in §I.6. Part II is the registry:
every hypothesis the project has stated, live or parked. Part III is how both stay current.

---

## Part I — The scaffold

### I.1 What a hypothesis is here
A hypothesis is a falsifiable claim about **where value sits between a price and an outcome**, stated so that data the project can get
for free can say yes, no, or not yet. It always names five things:
1. **Locus** — where it lives: sport, market family, band (horizon), and leaf if it is that fine.
2. **Mechanism** — why it would be true (attention, timing, information, execution, structure). A claim with no mechanism is a pattern,
   not a hypothesis; patterns may be logged, never promoted.
3. **Arm** — what the bot would do if it is true (ride, fade, momentum, pot of gold, no bet, or a new arm such as two-sided quoting).
4. **Measure** — the number that decides it, net of real cost.
5. **Consequence** — what gets built, routed or parked under each answer.

### I.2 The hierarchy (how the tree grows)
Hypotheses nest, and the registry keeps the nesting:
- **Program** — a question big enough to steer waves ("Where does the edge live?"). It names branches, not tests.
- **Branch hypothesis** — one mechanism under a program (H1 attention, H2 timing ...).
- **Test hypothesis** — one pre-registered, falsifiable claim under a branch, on a defined dataset (one EXP).
- **Leaf hypothesis** — a test applied at one router leaf (sport x family x band x split). Leaves are what the router routes; most are
  created and judged by the weekly evidence look, not by hand.

A branch grows by spawning test hypotheses, each pre-registered on its own. A program grows by adding branches (any session may propose
one, with a mechanism; the strategic window registers it). Nothing has to be fully specified on day one: a branch may sit at "stated" with
no test until data or priority reaches it.

### I.3 Lifecycle and statuses
| Status | Meaning | Who moves it |
|---|---|---|
| STATED | Written with locus, mechanism, arm; no test yet | anyone, registered by the window |
| PRE-REGISTERED | Test frozen (commit SHA) before any outcome is read | the block that writes it |
| COLLECTING | Data accruing; no judged look yet | automatic |
| LOOKING | Inside its look schedule (sequential / weekly) | weekly evidence look |
| SUPPORTED | Met its pre-registered rule; earns its consequence (an arm, a build budget) | the test, then the window |
| NOT SUPPORTED → PARKED (R&D) | Failed its rule. The hypothesis is closed and parked; the cell keeps logging and is routed elsewhere | the test, then the window |
| UNDERPOWERED | Cannot be judged at current n; states the n and date needed | the test |
| SUPERSEDED | Replaced by a sharper hypothesis (linked) | the window |
| REVISIT | A parked hypothesis whose reopen trigger fired | the window |

Rules: a status change is a dated line in the registry with its evidence. **Parked never means deleted, and never means the cell, family or
sport is ruled out** (DOCTRINE §1b, §8). Every parked hypothesis carries a reopen trigger (new data, a larger n, a new feature, a new venue,
a season change).

### I.4 Protocols (foundational, apply to every test)
1. **Pre-registration before reading.** The test, its data window, its measure, its decision rule and its consequence are committed
   before any outcome is read. Deviations are dated addenda written before the result they would change.
2. **Held-out judgment.** Fit on earlier data, judge on later data (time split), or judge forward only. Never judge on the fit set.
3. **The game is the unit.** Rows, orders and contracts from one game are not independent; intervals cluster by game (or by event).
4. **Costs are real.** Spread at submit where logged, backfilled otherwise; the Kalshi fee schedule; adverse selection where the arm
   rests orders. A gap smaller than one round cost is not an edge.
5. **Many tests, honest control.** When a test scans many cells or leaves, it states how many and controls for it (BH, or the pooled
   posterior + e-process of router v2). A lone survivor among hundreds is a lead to re-test, not a result.
6. **Sequential looks are scheduled.** Forward hypotheses are looked at on the weekly cut (Tuesday 10:00 UTC) with an always-valid
   e-process carried forward; a skipped look is reported, never filled in.
7. **Three answers, always.** SUPPORTED / NOT SUPPORTED / UNDERPOWERED. UNDERPOWERED states the n needed and the date the current rate
   reaches it.
8. **Step back after repeats.** Three nulls of the same shape are a finding about the method or the plumbing; the next wave fixes the
   method instead of running a fourth test of the same shape (strategic-handoff step 9).
9. **Free data only.** A test that needs paid data is registered as a data limit, not run (operator 2026-11-17).
10. **No capital follows a hypothesis.** SUPPORTED earns an arm in demo (or a build budget). Real capital is decided only under G6
    (ADR-0076) by the operator.

### I.5 Operations (how hypotheses are run day to day)
- **Data plane:** the price archive (~20-min snapshots, props since 11-10), shadow ledgers (every forecast row with v1 and candidate
  arms), the arm-order log (book at submit since 11-18), settlements (Kalshi), event stores per sport, Muse's archive at a pinned SHA,
  free consensus lines. Evidence is copied off the box weekly.
- **Cadence:** pre-game shadow rows every cycle; arm orders per v1; the weekly evidence look every Tuesday; the strategic window reviews
  the registry at every wave close.
- **Where a test lives:** its pre-registration in 05_RESEARCH_EXPERIMENTS/ (EXP-*) or 12_EXPLORATORY/<topic>/PREREG.md; its result
  beside it (RESULT.md); its registry line here.
- **Who decides what:** a block runs a test and writes the result; the window updates the registry and routes the consequence; the
  operator decides frozen-test changes, new trading modes, new data families and real capital.

### I.6 Parameters (defaults; each change is a dated line here)
| Parameter | Default | Where it bites |
|---|---|---|
| Interval level | 90%, game-clustered | every verdict |
| Held-out split | first 2/3 fit, last 1/3 judged, by date | retrospective tests |
| Pooled routing rule | P(net > 0) ≥ 0.90 and a node e-value ≥ 10 (α 0.10) | router v2 leaves |
| Multiple testing | BH at q 0.10 across the cells a test scans | scans |
| Minimum n for a placement cell | as frozen in config/placement_policy.json | placement |
| Round cost | spread + fee per contract, from logged book | every net figure |
| Look cadence | weekly, Tuesday 10:00 UTC | forward hypotheses |
| Power target | 80% at the stated effect, for the "n needed" line | UNDERPOWERED answers |

### I.7 Growth rules (keeping it dynamic)
- New programs and branches are welcome at STATED with only locus, mechanism and arm; they gain tests when data and priority allow.
- A SUPPORTED test spawns its own children (finer leaves, other sports, other bands) as new test hypotheses; it never silently widens.
- A parked hypothesis may be re-tested only through a new pre-registration that names what changed (data, n, feature, venue).
- The scaffold itself changes by a dated edit to Part I, logged in DECISION_LOG.

---

## Part II — The registry

Columns: **ID · Program / branch · Claim (mechanism) · Locus · Arm · Test (where) · Status (date) · Evidence · Consequence / reopen trigger.**
IDs: an existing EXP / HYP id is kept; new ones take `H-<PROGRAM>-<n>`. Compiled by SW-9 from this window's verified results (W104-W122).
**The historical backfill (B-110, W129.5) is §II.8: every pre-registration file under `05_RESEARCH_EXPERIMENTS/` and `12_EXPLORATORY/`
now has a row here, and `scripts/hypothesis_registry_check.py` (alarm-only, in Docs Guard) flags any PREREG that does not. Verdict cells
quote the results file; where this block did not re-read a result, the cell says so rather than guess.** Experiments before EXP-025 left
no PREREG file (their records are in `RESULTS_SUMMARIES/` and DECISION_LOG); they are listed in §II.8 only where a file exists.

### II.1 Program EDGE — where does the edge live? (12_EXPLORATORY/edge_location/, frozen 3cead0f; research program in RESEARCH_PROGRAM.md)
| ID | Claim (mechanism) | Locus | Arm | Test | Status | Evidence | Consequence / reopen |
|---|---|---|---|---|---|---|---|
| H-EDGE-0 | Popular game lines at the close are efficient (the null) | ML / spread / total, ~1 h before start | NO BET / RIDE | all below | WORKING NULL (11-20) | Kalshi vs books NHL ML gap +0.16c, n 1,312 (W117.2); 0 arms at the first weekly look (W121.1) | Rejected only by a SUPPORTED branch |
| H-EDGE-1 | Attention: less-watched markets are mispriced more | props, team totals, alt lines | FADE / RIDE / POT OF GOLD | W123.1 | NOT SUPPORTED (11-20) on 18 judged non-headline families (none net > 0; pooled non-headline -0.0361 [-0.0442, -0.0276]); 18 prop families UNDERPOWERED | 53,262 settled rows, 4 sports | No wiring priority moves; props re-run at 30 held-out games per family; judgeable ~2027-01-28 (NBA props, 234 games at 23.5/wk, proxy sd) and ~2028-02 (NFL props: next season) (power_ledger.json, W124.1) |
| H-EDGE-2 | Timing: far-from-start prices are looser and drift predictably | T1 (12-48 h), 6 h | RIDE / FADE / MOMENTUM at entry | W123.2 | NOT SUPPORTED (11-20) — hypothesis closed (H-EDGE-2, parked for R&D) | 6 h b +0.017 [−0.024, +0.056], 24 h b −0.063 [−0.239, +0.035]; CLV +0.86¢ vs 1.08¢ fee; n 89-107 games; `12_EXPLORATORY/edge_location/h2_timing/RESULT.md` | Depth budget into T1; earlier entries |
| H-EDGE-3 | News latency: Kalshi reprices news over minutes | lineups, scratches, inactives, injuries | MOMENTUM (news arm) | W123.3 | NOT SUPPORTED for NBA injury / starter news, PARKED (R&D) 11-20: +0.3-0.5c still to come at +5 min vs 1.9c cost, median repriced < 1 min, n 45-189; confirmations (n 6) and NFL inactives (n 14) UNDERPOWERED | NHL goalies already fast: 0.2c, n 14 (W118.3); h3_news/RESULT.md | A news-reaction arm per supported event type; judgeable ~2026-12-01 (NFL inactives, 30 games) and ~2027-01-02 (NBA confirmations, 30 events) (power_ledger.json) |
| H-EDGE-4 | Execution: quoting both sides near fair beats predicting | any family x horizon | NEW: two-sided quoting | W123.4 | NOT SUPPORTED (11-20): hypothesis closed, parked for R&D; frozen 15-min rule UNDERPOWERED (0 fills), 35-min run 0 of 18 cells net > 0 | resting orders adversely selected (RIDE 69% vs 83%) | Demo quoting test proposed to the operator; frozen rule has 0 fills, so no judgeable date until it fills (power_ledger.json) |
| H-MEAS-1 | Measurement: the closing price is a calibrated estimate of settlement, so closing-line value can stand in for settled P&L at far lower variance | every family with >= 30 games | all arms (outcome licence) | W124.2 | RESULT (11-23): 1 of 50 family cells LICENSED (MLB F3, thin: slope 0.90 [0.21, 1.67]); 19 NOT LICENSED (10 miscalibrated, 9 noise-limited); 30 UNDERPOWERED; orders slope PASS but uninformative [-1.27, 2.11] | 85,229 settled markets; variance ratio 6 h median ~410x, 24 h ~440x, only usable where LICENSED; `12_EXPLORATORY/edge_location/meas_close/RESULT.md` | LICENSED families score on CLV (settlement confirms); NOT LICENSED stay on settlement |
| H-EDGE-5 | Favourite-longshot bias at the close: favourites settle above their price and longshots below by more than one round cost, per family x price bucket | NHL / NBA moneyline, NBA / NFL team total (2025-26 history; NHL team total has no history) | RIDE favourite / NO longshot; keeps the pot of gold off longshot YES | W125.3 | NOT SUPPORTED (11-24): hypothesis closed (EXP-H-EDGE-5, parked for R&D); 0 of 7 testable cells net > 0, BH q 0.10 rejects none; 1 LEAD (NBA ML [.90,.98), +0.0496 [+0.0237, +0.0755], n 63, below the 100-contract bar, not routed) | NHL ML [.50,.75) -0.0432 [-0.0658, -0.0205], n 1,296 (population previously read by W117.2); NBA ML [.50,.75) -0.0279, [.75,.90) -0.0279; NBA TT four buckets, all net <= 0; NFL TT UNDERPOWERED; `12_EXPLORATORY/edge_location/h5_flb/RESULT.md` | Reopen if the gap shows in 2026-27 rows (finer close than hourly) or Kalshi history lists NHL TT / more TT seasons; NBA ML [.90,.98) judged forward on 2026-27 |

### II.2 Program ROUTER — does the tree route better than a fixed rule?
| ID | Claim | Locus | Arm | Test | Status | Evidence | Consequence / reopen |
|---|---|---|---|---|---|---|---|
| H-ROUTER-1 | v1 per-leaf arms beat no bet held out | all sports | per leaf | W116.1 | NOT SUPPORTED overall (11-17): −0.0064 / row [−0.0138, +0.0009] | 161 held-out games | v1 stays the frozen forward test |
| H-ROUTER-1a | v1 per-leaf arms, NFL | NFL | per leaf | W116.1 | PARKED (R&D) 11-17: −0.0201 [−0.0369, −0.0054] | — | NFL per-leaf demo orders → NO BET (operator 11-17); reopen with new NFL features or a new season |
| H-ROUTER-2 | Router v2 (pooled + e-process) earns arms where per-leaf cannot | all sports | per leaf | W116.1 prereg; weekly look W121.1 | LOOKING (first look 11-17: 0 arms) | e-process false claims 2 / 300; planted +0.10 found 79 / 100 | Arms when a leaf passes the rule; next look 11-24 |
| H-ROUTER-3 | Ride every favourite | all | RIDE | W116.1 | PARKED (R&D) 11-17: −0.0256 / row | — | Reopen per family if H-EDGE-1 finds favourite underpricing |
| H-ROUTER-4 | Coarse leaves earn arms sooner | all | per family | W117.2 | NOT SUPPORTED (11-18): 6-40 weeks later | power calendar | Keep leaf-level; reopen if effects prove homogeneous |
| H-ROUTER-5 | History as a prior shortens the clock | NFL (nflverse), NHL (consensus) | per leaf | W117.2 | SUPPORTED, small (11-18): 1-7 weeks earlier | power calendar | Priors stay on; seek more free history |

### II.3 Program EXEC — does how we trade decide the sign?
| ID | Claim | Locus | Arm | Test | Status | Evidence | Consequence / reopen |
|---|---|---|---|---|---|---|---|
| H-EXEC-1 | Resting orders are adversely selected | all arms | placement | W116.2 / W119.3 | SUPPORTED (11-17): RIDE 69 vs 83%, FADE 33 vs 38%; 11-24 read (W125.1, 3,214 orders): sign mixed by cell, none at 20 games | 486 joined orders | Placement becomes a decision per arm |
| H-EXEC-2 | FADE crossing the spread is net positive | NBA / NHL | FADE (cross) | W117.1 | UNDERPOWERED (11-18): +0.166 [−0.016, +0.348], 20 games; 11-24 W125.1 fill model has no supported cross cell | real spread | Keep collecting; part of H-EDGE-4; judgeable on settlement: not within 2 years (3,128 games); ~2026-12-01 on CLV only if H-MEAS-1 licenses it (power_ledger.json) |
| EXP-W117.1 | Frozen placement policy beats today's rule | all arms | placement | 05_.../EXP-W117.1 | COLLECTING (table 0 cells) | — | Policy on as cells clear minimum n |
| EXP-W119.3 | FADE one tick inside the spread fills more without worse selection | FADE | placement | 05_.../EXP-W119.3 | COLLECTING (touch 22 / 342, inside 2 / 17) | — | Read at its judged n; judgeable ~2027-02-14 (100 resolved orders at 7/wk) (power_ledger.json) |
| H-EXEC-3 | Demo caps sized like a real book starve the experiment | demo path | — | W115.2 / GG-1935 | SUPPORTED (11-17): ~9,000 orders zeroed | — | Caps separated and raised (approved 11-17); 11-24: caps removed 13,237 orders since 11-12, stake pinned at the $50 base cap on 11-14..16; RIDE board 500/150 still borrowed (GG-2008, orders OFF) |
| H-EXEC-4 | Filled orders beat the close net of the fee actually charged | arm x family x hours-to-start (2-6 h named lead) | all arms | W124.3 | COLLECTING; LOOK 1 held 12-03 (12-01 slot not held): continue - lead 2-6 h n 97 / 26 games, t 0.31, net +0.111, lower bound -0.224 at OBF spend; 9 cells judged, none supported, none against, next look 12-08 (LOOK_1.md); (prereg frozen 11-23); W125.1 11-24 descriptive read: best cell 11 settled-filled games, none supported; team totals fill 5 of 538 at the touch | W123.2 CLV all orders RIDE +1.43c, FADE +0.75c; W123.4 fills 2-6 h +10.1c (68 fills, descriptive) | Forward-judged; SUPPORTED cells get placement and size priority |
| H-EXEC-5 | A per-book placement rule (20 s life, cross only on a paid model edge) raises fill rate without costing net per filled contract | arm x family x side | all arms | W133.2 | PRE-REGISTERED (11-28), challenger OFF, switches on only after H-EXEC-4's 12-01 look is recorded + operator approval; cause read: market has no flow at our price (385/400 NBA, 79/80 NHL sampled misses) | 12_EXPLORATORY/exec_placement/PREREG.md; fill_cause_read; W135.3 extension: PREREG_W135_3_EXTENSION.md (placement branch logged on every routed row, `PM_PLACEMENT_BRANCH` OFF, same switch-on gate) | Fill-rate n 2,108 orders/arm (~24 d); net non-inferiority n 15,462 fills/arm (not judgeable pooled in a year) |

### II.4 Program DEPTH — do matchup / personnel / context factors change the arm?
| ID | Claim | Locus | Arm | Test | Status | Evidence | Consequence / reopen |
|---|---|---|---|---|---|---|---|
| H-DEPTH-NBA-S1..S5 | Pace / net rating (S1), shot-zone matchup (S2), lineups (S3), home / road gap (S4), refs (S5) split NBA leaves | NBA game families | per leaf | W118.2 (EXP nba_depth_splits) | COLLECTING: 12 kept leaves, 0 BH; S3 / S5 UNDERPOWERED (snapshots from 11-10) | best S2 SPREAD T3 MOMENTUM +0.155, lower +0.048, 16 games | Behind +nba_depth (logged beside v1); S3 / S5 reopen with Muse's 2024-26 lineup / ref history (Monday); best leaf S2 judgeable ~2027-05-22 (238 games; ~2026-12-04 on CLV if licensed) (power_ledger.json) |
| H-DEPTH-NBA-S6 | Rest (back-to-back) and schedule density (3-in-4) from the vendored 2026-27 schedule, as a tree split, change which arm a leaf earns net after costs (the engine already carries rest as a feature; never tested as a split) | NBA SPREAD / MONEYLINE (`rest@side`), GAME_TOTAL / TEAM_TOTAL (`density@total`), T1-T3 | per leaf | W141.3 (12_EXPLORATORY/nba_rest_density/PREREG.md, EXP-NBADEPTH-002) | PRE-REGISTERED (12-04): logged in `depth_leaves`, in no `nba_depth_v2.json` entry so it cannot change an arm; forward rows tagged after deploy only; no look-back | leaf shares from the schedule only (`leaf_shares.json`): away b2b 14.7%, home b2b 11.8%, both 4.2%; away dense 17.4%, home 16.0%, both 9.1% | Modal: no leaf reaches the held-out bar (about 33 games) in 2026-27; judged alone none earns within 104 weeks at +0.05; pooled +0.10 earns ~2027-05-14, after the season (`calendar_out.txt`); no kept leaf after 2026-27 -> hypothesis closed (EXP-NBADEPTH-002-S6a / S6b, parked for R&D) |
| EXP-NBAMATCHUP-001 | Matchup class (shot mix x opponent allowed mix, perimeter / interior defence split, pace interaction) inside the NBA game means changes which arm a leaf gets, net after costs, versus v3 | NBA game families | per leaf (input licence, v4 vs v3) | W132.4 (12_EXPLORATORY/nba_matchup_engine/PREREG.md) | PRE-REGISTERED (11-28): engine v4 shipped flag OFF (PM_NBA_V4), no forward row yet | — | Judged n 238 games per leaf, forward 2026-27 only (not reachable in-season at 8.62 games / leaf / week if the flag goes on in December); descriptive look 2027-03-01; zone proxies, orthogonality to v3 factors unverified (GG-2016); if no leaf changes arm: hypothesis closed (EXP-NBAMATCHUP-001, parked for R&D) |
| H-DEPTH-NHL-1 | Goalie and special-teams splits change NHL arms | NHL game families | per leaf | W119.1 | COLLECTING: 8 positive of 42 held out, 0 BH | — | nhl_v2 candidate logged; W129.1: nhl_depth shadow candidate ON (split_leaves + expected_starters logged, split_applied False); EXP-NHLDEPTH-001 judged n ~370 games; confirmed-starter leaves need Muse files on the box (NO_TOKEN, operator decision) |
| H-DEPTH-NHL-2 | Goalie confirmation moves the price with a usable lag | NHL | MOMENTUM | W118.3 | PARKED (R&D) 11-18: 0.2c [0.07, 0.43], n 14 | — | Reopen if H-EDGE-3 finds latency elsewhere |
| H-INPLAY-NHL-1 | An NHL in-play price built from the pre-game price and live state (score, time, strength, empty net) beats the Kalshi in-play mid net of costs | NHL ML / PL / total, in play (T4NHL-ARITH) | per leaf (arm by state) | EXP-NHLINPLAY-001 (05_RESEARCH_EXPERIMENTS/EXP-NHLINPLAY-001_PREREGISTRATION_2026-11-25.md) | COLLECTING (11-25, W129.7): replay correctness only — in-play Brier 0.130-0.135 vs pregame-only 0.210-0.240, delta CI excludes 0 in all 3 cells (231 games); no market comparison yet, install awaits approval | feed p50 118 ms, p90 163 ms (880 fetches); 1 goal with Kalshi move 70 s after the feed, 1 with none (n 2) | Forward-judged at >= 40 games and >= 300 priceable rows per cell; Kalshi comparison and market-move lag come from forward capture (event store has game-clock time only) |
| H-INPLAY-NFL-1 | An NFL in-play price built from the pre-game line and live state (score, clock, down, distance, field position) beats the Kalshi in-play mid net of costs | NFL ML / spread / total / team total, in play (T4NFL-ARITH, T4NFL-FLOW) | per leaf (arm by state) | EXP-NFLINPLAY-001 (05_RESEARCH_EXPERIMENTS/EXP048_NFL_INPLAY_ARITH_PREREGISTRATION_2026-11-25.md + W130.1 addendum) | COLLECTING (11-26, W130.1): replay correctness only; runner built, install awaits approval; FLOW is identity, team total unvalidated | replay 120 s to a 3c Kalshi move (W129.6); live feed lag measured in Part B | Forward-judged at >= 40 games and >= 300 priceable rows per cell. Look scheduled Tue 2026-12-15 (est.: ~15 games wk 13, ~15 wk 14, ~16 wk 15 = ~46 by MNF 12-14, if installed before the 11-26 kickoff); the n rule wins over the date, and every day the install slips moves it. Team-total cells need their own replay first |
| EXP-NFLCOMBO-001 | NFL same-game combos priced from the board's exact joint (margin, total) carry a net-after-costs arm per leaf (pot_of_gold / fade / ride / no_bet) | NFL same-game combos (Kalshi MVE), priced legs only: ML, spread, total, team total, win margin | per leaf (8 leaves) | 12_EXPLORATORY/nfl_combos/PREREG.md (judged n 250 scored rows per leaf, >= 40 games, forward rows only) | PRE-REGISTERED (11-29, W133.4); writer NOT installed (task `nfl_combo_shadow_install` awaits operator approval, box GREEN) | 62 of 4,024 live in-schedule combos fully priced; 5 quoted | Not reachable in 2026; first look with judged n possible after Week 10 of 2027 (2027-11-16); this season is a coverage measurement |
| EXP-NFLCOMBO-002 | NFL same-game combos with player legs priced conditionally on the board's joint draw (extension of EXP-NFLCOMBO-001) | NFL same-game combos (Kalshi MVE), player legs PASSATT, PASSCOMP, PASSINT, RSHATT, REC, RRYDS, TD (PASSYDS, PASSTDS, RSHYDS, RECYDS failed the 2025 gate, unpriced) | per leaf (EXP-NFLCOMBO-001 grid) | 12_EXPLORATORY/nfl_combos/PREREG_EXT_PLAYER_LEGS.md (flagged rows excluded from scoring; judged n unchanged) | PRE-REGISTERED (11-30, W134.4); writer NOT installed | priced 174 -> 2,847 of 87,938 live same-game combos (0.2% -> 3.2%), one local replay | Coverage measurement only this season; no scored rows while the four flags stand |
| EXP-NBAPROPS-001 | Player splits (minutes / usage, opponent zones, pace, rest) route NBA props | NBA props T1-T3 | per leaf | W121.2 | COLLECTING (11-20): 1 earned (points), 14 kept of 143 leaves | — | Points now priced (W122.1); nba_props candidate logged |
| H-DEPTH-PAM-3 | Trait stability: per-minute rates shrunk by stat reliability (and shrunk minutes) calibrate NBA props better than EXP-047's raw prior-game mean | NBA props (points / rebounds / assists / threes), pre-game | per leaf (input licence) | 12_EXPLORATORY/pam_stability/PREREG.md (16fcd204) | SUPPORTED (11-23, W124.5) | pooled D +0.00201 log-loss, 90% [+0.00184, +0.00219], 4 of 4 stats positive (BH q 0.10), gain 0.0103 at 4-10 prior games vs 0.0001 at 31+; gross calibration, no costs (12_EXPLORATORY/pam_stability/RESULT.md) | next: licence used by EXP-047-S (W129.2, SUPPORTED 11-25); not applied until the router scores it per leaf on net after costs |
| EXP-047-S | Shrunk per-minute rates x shrunk minutes, carried through C2's usage shift, price NBA props better than C2 as logged | NBA props (points / rebounds / assists / threes), pre-game | per leaf (input licence) | 12_EXPLORATORY/nba_props_shrunk/PREREG.md (8d6b97e6) | SUPPORTED (11-25, W129.2), judged once on 2025-26 (not fresh to the program, disclosed): pooled D +0.00172 log-loss, 90% [+0.00140, +0.00204], 4 of 4 stats positive (BH q 0.10); gain 0.0088 at 4-10 prior games vs 0.00001 at 31+; holds with and without an Out player; gross calibration, no costs | 12_EXPLORATORY/nba_props_shrunk/RESULT.md | logs forward as PM_PROPS_SHRUNK (default on, shadow, own ledger); not applied until the router scores it per leaf on net after costs |
| H-DEPTH-PAM-4 | Role security: a displaced teammate keeps only a fitted fraction γ of his minutes bump when the displacer returns; a γ-by-absence-length minutes forecast beats carrying the full bump | NBA player minutes (props input), pre-game | per leaf (input licence) | 12_EXPLORATORY/pam_state/PREREG_PAM4.md | PRE-REGISTERED (11-25, W129.4), not run | judged only on 2026-27 games after the freeze; first read at n* (frozen from 2016–2022 fits) | SUPPORTED → class 4 interpreted, router challenger next; not SUPPORTED → hypothesis closed (EXP-id, parked for R&D) |
| H-DEPTH-PAM-5 | Player archetype x opposing-anchor (PRF-9) cell factors on EXP-047-S's expected stat price NBA props better than S alone | NBA props (points / rebounds / assists / threes), pre-game | per leaf (input licence) | 12_EXPLORATORY/pam_archetype/PREREG.md | FROZEN (11-28, W131.4): table `12_EXPLORATORY/pam_archetype/factors_frozen.json` sha256 `b7e51d99a53a60ebe2232903b771ad5a5c632fd54bb1cabd81190002117570cc`, trained 2022-23..2025-26 only; forward arm logs PREGAME_SHADOW_EXP047_PAM5. W132.3 (11-28): scorer built `scripts/pam5_score.py` (sha256 checked at load, PREREG s5 rule, refuses below 1,100 games, synthetic-row tests only, not run on 2026-27 rows); PIT archetypes `qualitative_data/pam_pit/nba/records.jsonl` now ship to the box (2025-26 snapshots only) and the arm run line reports classified / unclassified; logging status on the box: pending the first NBA game window after deploy (rows written: none read yet) | judged only on 2026-27 games, first read at judged n 1,100 games (end of 2026-27); no earlier look is a verdict | SUPPORTED -> class 4 interpreted, router challenger next; not SUPPORTED -> hypothesis closed (H-DEPTH-PAM-5, parked for R&D) |
| H-DEPTH-PAM-6 | NFL QB primary PIT archetype x opposing pass-defense tercile changes which arm (RIDE / FADE / NO BET) earns net after costs on KXNFLPASSYDS strikes | NFL QB passing-yards props, pre-game (pre2h slot) | per leaf (input licence) | 12_EXPLORATORY/pam_nfl/PREREG.md | PRE-REGISTERED (11-29, W133.3): 4 archetypes x 3 opp terciles = 12 leaves; PIT archetypes `qualitative_data/pam_pit/nfl/records.jsonl` (fit 2020-2025 only); logged field `pam_nfl` behind `PM_PAM_NFL_LOG` default OFF; frozen model untouched; cuts `opp_dev_cuts.json` | judged n 219 QB-games per leaf at a 3c net lift (2,626 over 12 leaves), derived from price ladders only; about 190 QB-games a season so NOT reachable in 2026; first descriptive checkpoint end of 2027, no verdict before every leaf reaches n | SUPPORTED -> class 4 interpreted, router challenger next; not SUPPORTED -> hypothesis closed (H-DEPTH-PAM-6, parked for R&D) |
| H-DEPTH-PAM-7 | PAM lineup / player archetype leaves (4 role families) change which arm earns net after costs on NBA game and prop cells | NBA spread, game, total, team total, PTS / REB / AST props, pre-game | per leaf (filter-supply split) | 12_EXPLORATORY/pam_splits/PREREG.md | PRE-REGISTERED (12-01, W135.2): adapter `decision_trees/pam_splits.py` behind `PM_PAM_SPLITS` default OFF; leaves untested, logged, cannot change an arm; forward 2026-27 rows only | judged n at 3c: 1,717 games per side leaf, 1,073 per total leaf, 716 player-games per prop leaf (assumed rows/game and ICC; re-derived at first look) | Modal: NOT YET JUDGED through 2026-27 (props may reach a first read); SUPPORTED -> kept rule; NOT SUPPORTED -> hypothesis closed (H-DEPTH-PAM-7, parked for R&D) |
| H-DEPTH-PAM-8 | NHL starting-goalie primary PIT archetype pair x game shot-danger tercile changes which arm (RIDE / FADE / NO BET) earns net after costs on KXNHLTOTAL strikes | NHL game total ladder, pre-game (entry after starters confirmed) | per leaf (input licence) | 12_EXPLORATORY/pam_nhl/PREREG.md | PRE-REGISTERED (11-30, W136.2): 3 goalie-pair classes x 3 danger terciles = 9 leaves; PIT archetypes `qualitative_data/pam_pit/nhl/records.jsonl` fit on 2025-26 only (guard 2026-06-30); forward 2026-27 rows only; BH q 0.10, clustered by game; no router change | 1,073 games per leaf at 3c (9,660 all leaves; about 7.4 seasons; no first look in 2026-27) | NOT YET JUDGED. Modal outcome: no leaf-arm earned; a coarser split is a new pre-registration |
| H-DEPTH-ARCH-1 | Muse defense-dashboard defender tiers (tough / mid / soft, shrunk DIFF%) change which arm earns net after costs on NBA game and prop cells | NBA spread, game, total, team total, PTS / REB / AST props, pre-game | per leaf (filter-supply split) | 12_EXPLORATORY/archive_intake/PREREG.md | PRE-REGISTERED (12-01, W136.1): vendored at archive SHA eb2b3e69, adapter `decision_trees/archive_splits.py` behind `PM_ARCHIVE_SPLITS` default OFF; leaves untested, logged, cannot change an arm; forward 2026-27 rows only; no roster provider yet (leaves `unknown`) | judged n at 3c: 1,717 games per side leaf, 1,073 per total leaf, 716 player-games per prop leaf (assumed rows/game and ICC) | Modal: NOT YET JUDGED through 2026-27; SUPPORTED -> kept rule; NOT SUPPORTED -> hypothesis closed (H-DEPTH-ARCH-1, parked for R&D) |
| EXP-047-C1 | Redistributing an Out player's usage to the active rotation (proportional absorption, shared with NBA-10) prices NBA props better than EXP-047's plain trailing average | NBA props (points / rebounds / assists / threes), pre-game | per leaf (input licence) | 12_EXPLORATORY/nba_props_role (W125.4) | RETRO 11-23: INDETERMINATE (mixed): points improves (-0.027 log-loss [-0.031,-0.024]); rebounds, assists, threes worse; 1,899 games. Uniform rule hypothesis closed (EXP-047-C1, parked for R&D) | 12_EXPLORATORY/nba_props_role/RESULT.md | Points-only variant (C2) needs its own pre-reg; PM_PROPS_C1 default off |
| EXP-047-C2 | Per-stat absorption of an Out player's usage (points full; rebounds / assists / 3PA fitted fraction lambda, fit 2022-23 only) prices NBA props better than EXP-047's plain trailing average | NBA props (points / rebounds / assists / threes), pre-game | per leaf (input licence) | 12_EXPLORATORY/nba_props_role (W126.2) | RETRO 11-24 on unread 2023-24: SUPPORTED; all four stats improve (points -0.026, rebounds -0.001 thin, assists -0.004, threes -0.003); lambda 0.26 / 0.31 / 0.27; 899 games. Forward net per arm pending | 12_EXPLORATORY/nba_props_role/RESULT_C2.md | PM_PROPS_C2 default off; activation is a dated proposal |
| H-DEPTH-NFL-1 | NFL tested splits (13 cells, W112-W113) change arms | NFL | per leaf | W120.1 | COLLECTING on box rows (stumps logged) | — | Recount after 11-22 / 23 |
| EXP-NFLSPLITS-001 | QB / rest / officials / forecast weather / matchup splits route NFL team totals and alternate spread / total ladders | NFL TT, AS, AT | per leaf | W126.5 (12_EXPLORATORY/nfl_splits) | HYPOTHESIS CLOSED (parked for R&D) 11-24 on proxy prices: 94 of 156 rows judged on 2025, 0 fit-routed, 0 earned, 0 intervals above zero | RESULT.md | Reopen on real Kalshi ladder quotes (2026 forward shadow rows; `PM_NFL_SPLITS` default off, tag only) |
| EXP-NFLPLAYLEVEL-001 | Play-level personnel / shell / motion / man crosses route NFL team totals and alternate spread / total ladders | NFL TT, AS, AT | per leaf | W128.3 (12_EXPLORATORY/nfl_playlevel) | HYPOTHESIS CLOSED (parked for R&D) 11-25 on proxy prices: 118 rows, 74 judged on 2025, 0 fit-routed, 0 earned, 0 intervals above zero | RESULT.md | Reopen on real Kalshi ladder quotes and 2026 participation data (2026 coverage carried; `PM_NFL_PLAYLEVEL` default off, tag only) |
| EXP-NFLD1-001 | NFL game simulation conditioned on forecast weather and matchup inside the draws (v3) vs v3-neutral and board_v2, as a tree input | NFL spreads, totals, team totals, ladders | per leaf | W136.3 (12_EXPLORATORY/nfl_d1_engine) | PRE-REGISTERED 12-01, flag OFF (`PM_NFL_ENGINE_V3`); judged n 595 games per leaf at 3c, not reachable in 2026; first descriptive look end of 2027 regular season | PREREG.md | Flag on needs the operator; forward 2026 rows only, real Kalshi quotes |

### II.5 Program ARMS — pot of gold and momentum
| ID | Claim | Locus | Arm | Test | Status | Evidence | Consequence / reopen |
|---|---|---|---|---|---|---|---|
| POT-OF-GOLD (11-05 prereg) | Lottery tickets are overpriced (or underpriced) after cost in specific buckets | 17 cells: 15 MLB + 2 NFL | POT OF GOLD | 12_EXPLORATORY/pot_of_gold | IN_SAMPLE (11-20): 0 earned / 17 | forward 56 contracts | Next look 2026-12-10 |
| POT-OF-GOLD-W125 | Pot-of-gold branches earn per leaf (family x tier x FLB bucket x side) after partial pooling | NBA / NHL / NFL game families + props, 2026-27 shadow rows | POT OF GOLD | W125.3 | IN_SAMPLE (11-24): 0 of 18 judged leaves EARNED; 273 of 288 below judged n; 15 judged leaves routed away (hypothesis closed, EXP-POT-W125, parked for R&D, those leaves only) | 10,430 settled forward rows, 80 pools; `12_EXPLORATORY/pot_of_gold/RESULT_W125.md`; combo / parlay markets exist on Kalshi (KXMVE* collections) and are REGISTERED, NOT BUILT | Re-run `score_w125.py` after each settlement refresh; the 17 pre-registered cells still next look 2026-12-10 |
| EXP-POTEVID-001 | Router v2 can judge a pot-of-gold arm: a betting-martingale e-process (valid for bounded, heavily skewed payoffs) earns the arm per leaf where the Gaussian e-process cannot (mechanism: a lottery contract pays mostly zeros and rarely a large win, so a normal-mean evidence process is valid but near-powerless on it) | NBA / NHL / NFL game families (pot buckets 1-15c / 85-99c); same-game combos registered, not wired | POT OF GOLD | W138.3 (12_EXPLORATORY/pot_of_gold_evidence) | PRE-REGISTERED 12-03, flag OFF (`PM_POT_OF_GOLD_ARM`); forward games only; modal outcome: 0 families earn in 2026-27 (every family net is negative: -0.7c to -5.4c) | `PREREG.md`, `CALENDAR.md`, `validity_sim_out.txt` (Type I 0.9% vs bound 10%; power at true net +0.02: 41% vs 4% for the Gaussian process) | Flag on is the operator's (Q3); judged-n gate (Q1) and the P(net>0) key (Q2) are his calls; combos need a settlement join before they can be scored |
| H-ARMS-MOM-NHL | The NHL open-to-close move carries information past the close | NHL ML / PL / total | MOMENTUM | W117.2 | PARKED (R&D) 11-18: every interval contains 0 | 1,394 games | Reopen with intraday paths (not open / close only) |
| H-ARMS-BOOKS-NHL | Riding the books' side when Kalshi differs at the close pays | NHL ML | RIDE consensus | W117.2 | PARKED (R&D) 11-18: −0.055 after cost | n 1,312 | Reopen at earlier horizons (H-EDGE-2) and other families (H-EDGE-1) |
| MLB-POSTSEASON-FADE | Always-fade in the MLB postseason | MLB | FADE | W118.1 | PARKED (R&D) 11-18: −0.078 [−0.124, −0.027] | 22 games | 2027 forward test (PREREG_2027) |

### II.6 Program ENGINE — do the engines price well enough to route on?
| ID | Claim | Locus | Status | Notes |
|---|---|---|---|---|
| EXP-036 / 037 / 038 | Pre-game shadow arms per sport (NHL / MLB + NFL / NBA) | game families T1-T3 | COLLECTING; routing addenda 11-12 | the forward corpus every test reads |
| EXP-039 / 040 | NBA player points (frozen artifact; minutes + injury challenger) | NBA points | COLLECTING | points priced by the engine from 11-20 |
| EXP-041 | NFL market-anchored pricing | NFL | COLLECTING | conviction pricing (operator 10-21) |
| EXP-042 / 043 | Ride cells; ladder ride forward | ride arm | COLLECTING (EXP-042 cell 10 retired 11-04) | — |
| EXP-044 / 044b / 044c | NBA engine v1 / v2 / v3 | NBA | COLLECTING; blend test 12-29 .. 02-15 | — |
| EXP-045 | NFL engine forward (frozen, sha256) | NFL board | COLLECTING; reads 01-12 | — |
| EXP-047 | NBA engine props shadow | NBA props | COLLECTING | — |
| MLB-2027 | 2026 look-back routing holds in 2027 | MLB 42 cells | PRE-REGISTERED (PREREG_2027) | opening-day dry run passes (W122.4) |
| EXP-MLBENGINE-SPLIT-2027 | MLB engine gap (terciles) as a layer-1 split lets router v2 earn an arm net of exact fee | MLB 12 game cells | PRE-REGISTERED 2026-11-25, frozen 2027-03-01 (sha256 file) | scored looks 04-13 .. 05-25 (totals, run line); moneyline 06-15 and season end 2027-10-05 (UNDERPOWERED); modal NOT DISTINGUISHABLE |

### II.7 Parked elsewhere (W104-W122, short form; the backfill expands each)
- **The 40-row edge map as standalone bets (rows in §II.9)** — PARKED (R&D): no single pattern beats cost alone; each is a routing input (W110-W111).
- **NFL game total T1 + T2, fade arm** — PARKED → routed to ride (EXP-037 NFL).
- **MLB pre-game model vs market (EXP-029)** — PARKED → routed to ride.
- **T4 latency thesis (T-569)** — NOT SUPPORTED with the current feature set; in-play arms wait for a measured speed advantage (ADR-0068).
- **Weather as a factor (W108-W109)** — PARKED (R&D): Kalshi already beats a free forecast; no build.
- **The old NBA book (GG-034 / GG-037)** — PARKED (historical): anti-predictive at the NBA Finals; frozen.

### II.8 Historical backfill (B-110, W129.5)
| ID | Claim | Population | Rule | Verdict / look date | File | Status |
|---|---|---|---|---|---|---|
| EXP-025 / HYP-010 NB | NB1 negative-binomial refit of the HYP-010 Phase-2 count model | MLB (HYP-010 population) | verdict states as EXP-022: INCONCLUSIVE-EXTEND ARCHIVE is not FALSIFIED | INCONCLUSIVE at n (predecessor EXP-022 / T-487); result not re-read here | 05_RESEARCH_EXPERIMENTS/EXP025_HYP010_NB_PREREGISTRATION_2026-08-28.md | PARKED (R&D) |
| EXP-028 | Pre-game MLB hit-prop model beats the base rate on the frozen 2024-26 matrix | MLB hit props | game-clustered paired dBrier, 5,000 bootstraps, seed 17 | RESULTS 2026-09-30 (`EXP028_..._RESULTS`); model vs market is the ROUTER question | 05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/EXP028_pregame_mlb_hits_PREREGISTRATION_2026-09-30.md | PARKED (R&D) |
| EXP-030 | Deeper structure than the three-scalar binomial improves T4M-PROJ calibration on a sealed holdout | MLB T4M-PROJ, sealed holdout | paired Brier gain, harness verdict unmodified | NO DETECTABLE DIFFERENCE (harness INCONCLUSIVE), 2026-09-30 | 05_RESEARCH_EXPERIMENTS/EXP030_T4_STRUCTURE_PREREGISTRATION_2026-09-30.md | PARKED (R&D) |
| EXP-031 | Families rank on market efficiency; some are calibration-biased at first-seen | 14 families (10 MLB, 4 NFL) | frozen n / days rule, label per family | Zero CANDIDATES; 4 NFL families INCONCLUSIVE (2026-09-30) | 05_RESEARCH_EXPERIMENTS/EXP031_MARKET_EFFICIENCY_PREREGISTRATION_2026-09-30.md | PARKED (R&D) |
| EXP-032 | The execution toll is structural, not an artefact of when we looked | pre-game buckets per family | coverage rule per family bucket | RESULTS 2026-10-01 (not re-read here); feeds H-EXEC-* | 05_RESEARCH_EXPERIMENTS/EXP032_EXECUTION_COST_SURFACE_PREREGISTRATION_2026-10-01.md | SUPERSEDED by H-EXEC-1..4 |
| EXP-033 | Kalshi multi-leg books are incoherent enough to Dutch-book after cost | sports books, all legs | margin after asks + ADR-0016 fee | Nothing survived (2026-10-01); 44.1 cost surface had not landed | 05_RESEARCH_EXPERIMENTS/EXP033_MULTILEG_COHERENCE_PREREGISTRATION_2026-10-01.md | PARKED (R&D) |
| EXP-038 (+W111.1 addendum) | NBA pre-game shadow cells; a losing look closes the FADE arm, not the cell | NBA game families, 12 cells | shadow log; addendum routes per leaf | COLLECTING; addendum 2026-11-12 | 05_RESEARCH_EXPERIMENTS/EXP038_NBA_PREGAME_SHADOW_PREREGISTRATION_2026-10-06.md (+ _ADDENDUM_W111_1_ROUTING_2026-11-12.md) | COLLECTING |
| EXP-040 | Projected-minutes + injury challenger beats the points >= 15 model | NBA player points >= 15 | paired Brier vs frozen EXP-039 | COLLECTING (ACCEPTED) | 05_RESEARCH_EXPERIMENTS/EXP040_NBA_PLAYER_POINTS_MINUTES_PREREGISTRATION_2026-10-12.md | COLLECTING |
| EXP-043 | A ladder (>= 4 strikes, LOO normal fit) prices a strike better than the quote by more than cost | all sports, ladder families | take the side when gap > spread + exact fee | COLLECTING; judged n not reachable before the season's later weeks (file) | 05_RESEARCH_EXPERIMENTS/EXP043_LADDER_RIDE_FORWARD_PREREGISTRATION_2026-10-28.md | COLLECTING |
| EXP-044b | NBA engine v2 beats the market and v1 | NBA board | PASS at n >= 1,200 games; w >= 0.01 | Descriptive checkpoint 2027-01-31; verdict look 2027-04-20 | 05_RESEARCH_EXPERIMENTS/EXP044B_NBA_ENGINE_V2_CHALLENGER_PREREGISTRATION_2026-10-28.md | COLLECTING |
| EXP-044c | NBA engine v3 (availability + rotation lineups) beats v2 | NBA board | PASS at n >= 1,200 games per claimed family | Descriptive checkpoint 2027-01-31; verdict look 2027-04-20 | 05_RESEARCH_EXPERIMENTS/EXP044C_NBA_ENGINE_V3_CHALLENGER_PREREGISTRATION_2026-10-30.md | COLLECTING |
| HYP-011 | Moneyline-first LR track beats the base (Phase 2 reroute) | moneyline cells | clean_n < n* => INCONCLUSIVE, not FALSIFIED | PRE-REGISTERED, never run (no model fit) | 05_RESEARCH_EXPERIMENTS/HYP011_moneyline_lr_preregistration_2026-09-03.md | PARKED (R&D) |
| T-565 | T4M-PROJ model-vs-market calibration reproduces | MLB T4M-PROJ | ADR-0046 comparability checklist | RESULTS file `T565_RESULTS_...` (not re-read here) | 05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/T565_PREREGISTRATION_calibration_model_vs_market.md | PARKED (R&D) |
| T-567 | Market efficiency gradient ranks families | all families | pre-registered ranking | RESULTS 2026-09-23 (not re-read here) | 05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/T567_EFFICIENCY_GRADIENT_PREREGISTRATION_2026-09-23.md | SUPERSEDED by EXP-031 |
| T-572 | Closing-line value is a usable instrument | all families | CLV harness thresholds | RESULTS file `T572_clv_harness_RESULTS.md`; CLV now used by H-MEAS-1 | 05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/T572_clv_harness_PREREGISTRATION.md | SUPERSEDED by H-MEAS-1 |
| T-577 | T4M-PROJ epoch-12 cohort: salvage or declare | 905 clean rows (35 FILLED, 139 CANCELED, 731 NOT_RETRIEVABLE) | per-row verdict classes | RESULTS file `T577_RESULTS_cohort_salvage.md` | 05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/T577_PREREGISTRATION_cohort_salvage.md | PARKED (R&D) |
| W83.2 lineup window | NBA lineup news moves the price inside a window | NBA game prices | exhaustive verdict order; else INCONCLUSIVE at n | Superseded in effect by H-EDGE-3 (NOT SUPPORTED 11-20) | 12_EXPLORATORY/20261020_nba_lineup_cross/PREREG_lineup_window.md | SUPERSEDED by H-EDGE-3 |
| NFL-QB-SHRUNK | A shrunk-QB challenger beats the NFL pre-game model | NFL games | ~984 games needed (~3.6 seasons); looks before are keep accruing | COLLECTING (ACCEPTED 2026-10-10) | 12_EXPLORATORY/NFL_QB_SHRUNK_CHALLENGER_PREREGISTRATION_2026-10-09.md | UNDERPOWERED |
| THIN-MARKET | NFL passing-yards model beats the book mid after fill | KXNFLPASSYDS pre-game | 400 strikes over >= 60 games, paired Brier, one-sided 95% | FROZEN 2026-10-20; modal outcome no fill-adjusted edge (P 0.7) | 12_EXPLORATORY/THIN_MARKET_PREREGISTRATION_2026-10-20.md | COLLECTING |
| BLEND-TEST | Blend weights between engine and market (B-051) | engines EXP-041/044/045 | descriptive, no verdict edits | FROZEN 2026-11-06; NBA window 12-29 .. 02-15 | 12_EXPLORATORY/blend_test/BLEND_TEST_PREREGISTRATION_20261106.md | COLLECTING |
| H-ROUTER-2 prereg | Router v2 (pooled + sequential leaf map) | all sports | e-process rule | LOOKING (see H-ROUTER-2) | 12_EXPLORATORY/evidence_design/ROUTER_V2_PREREGISTRATION_2026-11-17.md | LOOKING |
| EXP-MLBSIM-001 | PA-level joint simulation, held-out 2026 report | MLB | a report, not a verdict (ADR-0077) | held-out 2026 report (W126.3) | 12_EXPLORATORY/mlb_engine/PREREG_W126_3.md | COLLECTING |
| MLB-2027 | 2026 look-back routing holds in 2027 | MLB 42 cells | frozen before the first 2027 row | PRE-REGISTERED (see II.6) | 12_EXPLORATORY/mlb_lookback/PREREG_2027.md | PRE-REGISTERED |
| W107.3 threshold | NBA v3 availability threshold, written before any outcome | NBA | descriptive; EXP-044c looks untouched | DESCRIPTIVE below judged n | 12_EXPLORATORY/nba_engine_v3/PREREG_W107_3.md | COLLECTING |
| NHL-TOTALS | NHL totals challenger beats the incumbent (B-029) | NHL totals | pre-registered (W101.1 Part C) | result not re-read here | 12_EXPLORATORY/nhl_engine/NHL_TOTALS_CHALLENGER_PREREGISTRATION_2026-11-05.md | COLLECTING |
| EXP-W119.1-NHL-GOALIE-ST | Goalie and special-teams splits (4 layer-3 splits) change NHL arms | NHL game families | routing test, not a gate | see H-DEPTH-NHL-1: 8 positive of 42 held out, 0 BH | 12_EXPLORATORY/nhl_factors_w112/PREREG_W119_1_GOALIE_ST.md | COLLECTING |
| LEAF-MAP-FWD | The 113 routed leaves' arms hold on forward shadow rows | 113 leaves + 3 family leads | routing result, not a verdict on a market | forward test (W111.3 / B-079) | 12_EXPLORATORY/retro_route/LEAF_MAP_FORWARD_PREREGISTRATION_2026-11-12.md | COLLECTING |
| RIDE-BOARD | Ride / fade board: held-out trade P&L per cell (B-053) | MLB totals etc. | Part 1 frozen; Part 2 cells appended | 0 cells HELD_OUT; KXMLBTOTAL FADE only lead; MLB opens ~2027-03-25 | 12_EXPLORATORY/ride_board/RIDE_BOARD_PREREGISTRATION_2026-11-06.md | UNDERPOWERED |
| EXP-035 (Part 1 + board survey) | The sports board survey finds candidate families on candle history | sports boards | frozen e28166a | Part 1 FAILED at 0972862 (GG-333); standing verdict unrescued | 05_RESEARCH_EXPERIMENTS/EXP035_BOARD_SURVEY_SPORTS_PREREGISTRATION_2026-10-02.md | PARKED (R&D) |
| EXP-035 Gate 2 | KXMLBTOTAL candle history agrees with the archive | MLB totals | 7 agreement checks | PASSED 7/7 (2026-10-02) | 05_RESEARCH_EXPERIMENTS/EXP035_GATE2_PREREGISTRATION_2026-10-02.md | SUPPORTED |
| HYP-012 | NFL moneyline LR track beats the base | NFL moneyline | as HYP-011 | PRE-REGISTERED 2026-09-09; result not re-read here | 05_RESEARCH_EXPERIMENTS/HYP012_nfl_moneyline_lr_preregistration_2026-09-09.md | PARKED (R&D) |

### II.9 The edge map (W107.1 / B-059, folded in W135.1)
The 40-row edge map (`12_EXPLORATORY/edge_map/EDGE_MAP.md`, now a one-line pointer) lived beside this registry as a second, hand-kept list of the same
questions. It is folded here so there is one registry. `edge_map.json` stays as the machine copy the dashboard reads. Rows keep their E/R/M/L/P/X/T ids;
**Registry row** names the EXP / HYP / T id already in this file when the hypothesis text carries one (else `new`). Every source is a committed result file
with its commit. Data epoch: NO-side demo fills before 2026-11-06T01:03:42Z are mirror-priced (GG-1771 / GG-1784), never mixed with post-epoch.
Green rule: net > 0 held out (operator 2026-10-19). Status keys are the map's own (RULED_OUT = the fade arm closed for that test, routed to ride / no bet in these leaves).
| ID | Sport | Hypothesis | Registry row | Status | Net | n | Next look | Committed source |
|---|---|---|---|---|---|---|---|---|
| E01 | NFL | Game total vs market, T1 and T2 (EXP-037) | EXP-037 | RULED_OUT | Held-out arm net/contract (retro_route, NFL game total, 28 games): RIDE -0.014 [-0.069,+0.039]; FADE -0.024 [-0.076,+0.032]; MODEL_FADE -0.032 [-0.122,+0.058]; MOMENTUM -0.025 [-0.085,+0.039]. All intervals include 0: routed to r… | 72 games | hypothesis closed (EXP-037, parked for R&D); per-leaf look rides the retro_route re-run | 12_EXPLORATORY/nfl_first_look/results_W100_2.md @ 4fe12e3 ; 04_EXECUTION/PROOF_CALENDAR.md @ ef80ff9 |
| E02 | NFL | Game total vs market, T3 (EXP-037) | EXP-037 | ACCRUING | not scored | 60 judged at first look | 2027-01-09 (second look at n=150) | 04_EXECUTION/PROOF_CALENDAR.md @ ef80ff9 ; 12_EXPLORATORY/nfl_first_look/results_W101_2.md @ 67cf88a |
| E03 | NFL | Moneyline, spread, team total, T1-T3 (9 cells, EXP-037) | EXP-037 | ACCRUING | not scored | 60 judged at first look (cell-level counts vary) | 2026-12-14 to 2026-12-19 (second look at n=150) | 04_EXECUTION/PROOF_CALENDAR.md @ ef80ff9 ; 12_EXPLORATORY/nfl_first_look/results_W101_2.md @ 67cf88a |
| E04 | NFL | QB-conditioned moneyline T1 (NFLQB) | new | ACCRUING | not scored | 47 games | 2026-11-12/13 (projected) | 04_EXECUTION/PROOF_CALENDAR.md @ ef80ff9 |
| E05 | NFL | Engine (EXP-045) net P&L: spread, total, team total | EXP-045 | ACCRUING | every interval includes 0 | judged n 429 / 442 / 337 (spread / total / team total) | 2027-01-12 (look 1, UNDERPOWERED; modal outcome not distinguishable ~85%) | 12_EXPLORATORY/nfl_engine_forward/results_W94_2.md @ ec92612 |
| E06 | NBA | Blend of engine and market price, v1/v2/v3 x moneyline, spread, total, team total (104.2) | new | NO EFFECT NET | no cell rejects at Holm/BH | 53 games | see blend_test/plan_calendar.md | 12_EXPLORATORY/quant_w104_blend/RESULT.md @ b78cc2b ; 12_EXPLORATORY/blend_test/plan_calendar.md @ 74729df |
| E07 | NBA | Engine v1, v2: moneyline, spread, game total, team total (EXP-044, 044b; 8 cells) | EXP-044 | ACCRUING | not scored | 27-38 of 400 judged per cell | first looks 2026-11-17 to 2026-11-25, then monthly into Jan-Feb 2027 | 12_EXPLORATORY/blend_test/plan_calendar.md @ 74729df ; 12_EXPLORATORY/nba_engine_v3/results_W97_1.md @ c4afff4 |
| E08 | NBA | Engine v3 (availability): spread, team total, moneyline, game total (EXP-044c) | EXP-044c | ACCRUING | not vs market | 10-12 of 100 judged | first looks 2026-11-13 to 2026-11-16 | 12_EXPLORATORY/nba_engine_v3/results_W97_1.md @ c4afff4 ; 12_EXPLORATORY/blend_test/plan_calendar.md @ 74729df |
| E09 | NBA | Player points, availability-conditioned share (EXP-044d candidate) | new | RULED_OUT | Per-leaf arm net: not yet scored - no retro_route family for NBA player points (props not logging; install awaits the operator). Routed to ride / no bet until it logs | not stated in this map's sources | hypothesis closed (EXP-044d candidate, not frozen; parked for R&D) | 12_EXPLORATORY/nba_engine_v3/results_W97_1.md @ c4afff4 |
| E10 | NHL | Shrunk-spread challenger vs current engine (101) | new | RULED_OUT | Held-out arm net/contract (retro_route, NHL, 66 games): game total RIDE -0.023 [-0.045,+0.001], MODEL_FADE -0.023 [-0.080,+0.036]; moneyline RIDE +0.010 [-0.081,+0.106], MODEL_FADE +0.062 [-0.059,+0.170], MOMENTUM +0.074 [+0.015,… | 3,936 held-out games | hypothesis closed (pre-registered rule, W101; parked for R&D) | 12_EXPLORATORY/nhl_engine/results_W101_1_nhl.md @ 666eeaf |
| E11 | NHL | Regulation-total bias fix (model_pit), 100 | new | NO EFFECT NET | partial; not vs market | pooled regulation totals | none | 12_EXPLORATORY/nhl_engine/results_W100_1.md @ 1b117ea |
| E12 | NHL | Game total and moneyline vs market, T1-T3 (EXP-036) | EXP-036 | ACCRUING | not scored | about 210 judged of 2,500 | projected 2028-04, or not reached | 04_EXECUTION/PROOF_CALENDAR.md @ ef80ff9 |
| E13 | MLB | Two-factor model vs naive, moneyline and total (105.3) | new | NO EFFECT NET | not distinguishable | games in sample | none | 12_EXPLORATORY/mlb_engine/RESULT_W105_3.md @ 921253c |
| E14 | MLB | Lineup-aware model vs Kalshi closing line (106.4) | new | RULED_OUT | Per-leaf arm net: not yet scored for MLB - no retro_route family (MLB idle until 2027; 2026 rows are the look-back corpus). Routed to ride / no bet until it is scored | 753 games (ML), 735 (total) | hypothesis closed (106.4, parked for R&D); per-leaf look on the 2026 look-back corpus | 12_EXPLORATORY/mlb_engine/RESULT_W106_4.md @ e0176e8 |
| E15 | MLB | Game-market shadow cells: moneyline, run line, total, team total, T1-T3 (12 cells) | new | ACCRUING | not scored | 0 judged | judged games begin 2027-03-01 | 04_EXECUTION/PROOF_CALENDAR.md @ ef80ff9 |
| R01 | MLB, NBA, NHL, NFL | Ride and fade board, all families, held out (105.4) | new | NO EFFECT NET | 0 HELD_OUT cells | 160 held-out tests; 4 pass uncorrected (chance about 4) | 2027-06-01 and 2027-07-15 (interim); MLB rows from ~2027-03-25 | 12_EXPLORATORY/ride_board/RESULT.md @ 3e58045 |
| R02 | MLB | EXP-042 backward test, 11 ride cells (W91.1) | EXP-042 | UNTESTED | 0 of 11 tested out of sample | 0 of 11 cells tested out of sample | forward rows from ~2027-03-25 | 12_EXPLORATORY/ride_cells/results_W91_1.md @ dc7f290 |
| R03 | MLB | Ladder ride: KXMLBTOTAL T0-2h, tight book, 2-5c gap (EXP-043 H-A) | EXP-043 | ACCRUING | +0.087 per contract | 117 games (second half) | forward rows from ~2027-03-25 | 12_EXPLORATORY/ride_ladder/results_W91_2.md @ e8d2187 ; 12_EXPLORATORY/frozen_evidence_check/results_W98_2.md @ 805d4ca |
| R04 | MLB | Ladder ride: KXMLBTOTAL T0-2h, tight book, 5c+ gap (EXP-043 H-B) | EXP-043 | ACCRUING | +0.217 per contract | 30 games (second half) | forward rows from ~2027-03-25 | 12_EXPLORATORY/ride_ladder/results_W91_2.md @ e8d2187 |
| R05 | MLB | Ladder ride, the 5 other selected cells (36 testable, 7 selected) | new | NO EFFECT NET | FAILED held out | not stated | none | 12_EXPLORATORY/ride_ladder/results_W91_2.md @ e8d2187 |
| R06 | MLB, NFL (archive); NBA/NHL see R09 | Ladder ride, whole sample, taking the strike (W91.2) | new | NO EFFECT NET | +0.007 per bet | 108,279 triggers / 2,191 games | none | 12_EXPLORATORY/ride_ladder/results_W91_2.md @ e8d2187 |
| R07 | NFL (NBA/NHL answered by R09) | Hold-out scan on candle data (W90.1); NBA/NHL part replaced by the archive ride board (R09) | new | UNTESTED | 0 candidates | 1 testable cell | re-run at ~150 games per family | 12_EXPLORATORY/ride_market_scan/results_W90_1.md @ be44377 |
| R08 | all | Fade, totals and team totals (cost-wall table, 106.2) | new | NO EFFECT NET | MLB total interval [-0.008, ...] includes 0; the rest negative | NBA 23 games; others not stated | none | 12_EXPLORATORY/quant_w106_costs/RESULT.md @ 0e612b8 |
| R09 | NBA, NHL | Ride and fade board backward test on 14 days of NBA/NHL archive (W108.1) | new | NO EFFECT NET | 0 of 12 primary tests pass; best primary -0.003 per contract | 8 families; 30-41 held-out games each | re-run at ~150 games per family | 12_EXPLORATORY/edge_map/w108_1/RESULT_W108_1.md |
| M01 | all | Moves of 3c+ continue or revert at 1h/3h (W90.3) | new | NO EFFECT NET | negative | n>=88 per slice | none | 12_EXPLORATORY/momentum_j/results_W90.md @ f1d24f4 |
| L01 | MLB, NFL | Longshot bias, 11 cells that survive cost in-sample (W89.2; re-run W98.2) | new | ACCRUING | positive in-sample, smaller in all 11 | differs from the original run in every cell | forward rows from ~2027-03-25 (MLB); NFL KXNFLTOTAL during the season | 12_EXPLORATORY/longshot_bias/results_W89.md @ f50f49c ; 12_EXPLORATORY/frozen_evidence_check/results_W98_2.md @ 805d4ca |
| L02 | MLB | Pot of gold, 17 pre-registered cells (105.6) | new | ACCRUING | 0 held-out ready | 40,520 settled first snapshots; 32 games in best cell | MLB from ~2027-03-25 | 12_EXPLORATORY/pot_of_gold/RESULT.md @ c2b883d |
| L03 | NBA, NHL | Pot of gold in NBA and NHL | new | NO EFFECT NET | 0 routes held-out positive net | 3,794 joined snapshots; 243 NBA / 213 NHL games | re-read at ~150 games per sport | 12_EXPLORATORY/edge_map/w108_1/RESULT_W108_1.md |
| L04 | all | Multi-leg combos / parlays | new | UNTESTED | n/a | 0 | not yet | 12_EXPLORATORY/pot_of_gold/RESULT.md @ c2b883d |
| P01 | MLB | 50 prop and game-line cells, held-out, after Holm (106.3) | new | NO EFFECT NET | 0 net positive after Holm | held-out games per cell | none | 12_EXPLORATORY/quant_w106_props/RESULT.md @ 21bc755 |
| P02 | MLB | KXMLBHIT retail gap | new | NO EFFECT NET | net -1.4c [-2.7, +0.0] | 41,770 rows / 214 held-out games | none | 12_EXPLORATORY/quant_w106_props/RESULT.md @ 21bc755 |
| P03 | MLB | Game lines (moneyline, spread, total) | new | NO EFFECT NET | net -3.2c | 74,839 rows / 1,188 games | none | 12_EXPLORATORY/quant_w106_props/RESULT.md @ 21bc755 |
| P04 | NBA, NFL, NHL | Player and team props | new | UNTESTED | n/a | 0 | not yet (a gap, not a no) | 12_EXPLORATORY/quant_w106_props/RESULT.md @ 21bc755 |
| X01 | NFL, NBA, NHL | Fills: adverse selection, shadow orders (104.1) | new | NO EFFECT NET | negative | 99,864 usable orders; 13,164 filled (627 games) | post-epoch rows when accrued (n=0 post-epoch) | 12_EXPLORATORY/quant_w104_fills/RESULT.md @ cdcaa7a |
| X02 | NFL, NBA, NHL | Order placement rules (105.2) | new | NO EFFECT NET | negative in every price bucket | 65,217 orders / 17,135 fills / 1,800 games | none | 12_EXPLORATORY/quant_w105_orders/RESULT.md @ ee12477 |
| X03 | all | Maker quoting net of fees (106.2) | new | RULED_OUT | -0.6c to -4.3c per fill in every bucket | not stated | none | 12_EXPLORATORY/quant_w106_costs/RESULT.md @ 0e612b8 |
| X04 | NFL | ADR-0072 forward test (rest vs post), NFL as logged | new | ACCRUING | ADOPT as logged; after GG-1771 correction INCONCLUSIVE | 41 games | post-fix rows (epoch 2026-11-06T01:03:42Z) | 12_EXPLORATORY/forward_test_nfl_final/results_W101_2.md @ 67cf88a ; 12_EXPLORATORY/gg1771_no_pricing/RESULT.md @ aae5e6c |
| X05 | NBA | ADR-0072 forward test, NBA | new | ACCRUING | not computable after correction | not stated | post-fix rows | 12_EXPLORATORY/gg1771_no_pricing/RESULT.md @ aae5e6c |
| X06 | NBA, NFL, NHL | Taking at the quote at decision time (forward entry cost) | new | RULED_OUT | negative; intervals exclude zero (NBA, NFL) | NHL about 200 priced orders per arm; NBA/NFL not stated | none | 12_EXPLORATORY/forward_entry_cost/results_W98_2.md @ 68ec470 |
| T01 | MLB | Live-market latency thesis (T4M-PROJ), T-569 | T-569 | RULED_OUT | pooled forward slope criterion fails | 398,865 rows / 8,325 tickers | closed (current feature set only) | 05_RESEARCH_EXPERIMENTS/RESULTS_SUMMARIES/T569_t4_latency_thesis_RESULTS.md @ f4e4236 |

---

## Part III — Keeping it current
1. Every block that writes a pre-registration or a result adds or updates its registry line in the same PR (ID, status, date, evidence).
2. The strategic window reviews Part II at every wave close: statuses moved, reopen triggers fired, new branches stated.
3. The weekly evidence look's summary feeds the ROUTER and DEPTH lines automatically once wired (B-110 asks for a generated table).
4. Part I changes only by a dated edit, logged in DECISION_LOG; parameter changes are rows in §I.6.
5. This file is in the doctrine stack: older than 14 days is RED in the session scan (Hard Rule 16).
