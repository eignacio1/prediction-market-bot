# Active queue — the only prompt file to read

> **SW-11. Wave 153 out 12-08 ~20:10 PT: six blocks, 153.1-153.6, below (152 closed; the earned leaf did not replicate). Decide B-198 (unit of testing) and B-134 in "Needs your decision". Memory NOT green. Muse on budget.**
> Everything through Wave 130 (SW-9) is archived verbatim at the end of `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md` ("SW-9 FINAL QUEUE, 2026-11-26").
> Standing operator directives: `04_EXECUTION/OPERATOR_DIRECTIVES.md` · doctrine: `02_ARCHITECTURE_DESIGN/DOCTRINE.md`.

## 🔥 GAP BURNER — standing block, always here (paste into its own terminal any time, alongside any wave)

Target: OPEN gaps **166 (2026-12-07; 214 on 12-05) → under 100**, closures with per-gap evidence only (D15) (operator 12-05 00:23 PT: "I want to get it to less than 100 eventually since we're in
the midst of a large institutional build portion of the project"; earlier 11-17 21:17 PT: "250+ gaps is ridiculously high"). Inflow runs
~2-3 a day from the waves, so the burner runs alongside every wave until the count is under 100.
It owns the status lines of existing gaps; wave blocks only append new ones. The window keeps this section at the top of the file.

```
GAP BURNER - STANDING - BURN OPEN GOVERNANCE GAPS TOWARD UNDER 100 - MODEL: Sonnet

FIRST: run `git fetch origin && git show origin/main:.claude/commands/gap-agent.md` and follow it (it binds this block: the never-list,
the classes, the state files 03_DECISIONS/GG_BURNDOWN.md and GG_AGENT_STATE.md, the stop rule). Read it from origin/main; do not
assume the local copy is current. Then read the newest 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W*.md for which files the running wave
owns - never edit those files.

TARGET: OPEN gaps (`grep -cE "^\*\*Status:\*\* OPEN\b" 03_DECISIONS/GOVERNANCE_GAP_LOG.md`) down by 60 a session, toward under 100.
Start with the HIGH, then MEDIUM, then LOW (live 2026-12-08 04:20Z: 166 OPEN = 0 CRITICAL, 8 HIGH, 78 MEDIUM, 79 LOW, 1 unlabelled;
re-grep before you start - never trust a count written here). D15: close only with per-gap evidence, never by regrouping or archiving.
BULK MODE (operator 2026-11-17 21:47 PT: 2 a tick is far too slow). For this session these pace rules replace gap-agent.md's; its
never-list still binds.
1) Bucket ALL OPEN gaps in one scripted pass: for every gap, extract the files, scripts, PRs, tasks and GG ids it names, and check them
   mechanically (exists, merged, an ancestor of box HEAD, duplicate). Write one table in GG_BURNDOWN.md: id, severity, age, class,
   one-line evidence. Classes: A fixed + evidence / B duplicate / D premise gone (names something that no longer exists, superseded by
   a later ADR or by the doctrine, or a one-season item the season has passed) / C small fix / L large / W owned by the running wave /
   O watch.
2) Close every A, B and D in batches of 20 per commit, each with its evidence line.
3) Then class C: up to 10 per tick.
4) L goes on the "Large (for waves)" list with a size; never start one.
If you stall, report the count per class so the window can route the rest.

COEXISTENCE: a wave runs alongside. You own the status lines of EXISTING gaps; blocks append new ones. `git pull --rebase` right before
every push of the gap log; never rewrite another session's text; run scripts/lib/gg_id_uniqueness_check.py before pushing.

Run as `/loop` ticks if the terminal has it; otherwise tick back to back. Stop per the stop rule. Report each tick: OPEN before -> after,
closed by class, and the Large list.
END OF GAP BURNER
```

> **RULE: prompt text here is ONLY for blocks firing now.** Closed prompts move verbatim to
> `04_EXECUTION/ACTIVE_QUEUE_ARCHIVE.md`; closed waves keep their ROWS in the Sequencing track below.

**Verified against:** `origin/main` at ebadc90 (2026-12-08 ~04:20Z, SW-11), GitHub REST, and the box bridge (`deploy_truth_read`
20261208T005759Z: box HEAD 4ee4dd5d; `disk_retention_readback` 20261208T010207Z; `mem_sample_read` 20261208T004448Z; `exec_fills_count_read`
20261208T041036Z).

| Fact | Value |
|---|---|
| Highest GG / ADR | **GG-2064** · **ADR-0079** (T and EXP ids: assign at push time, never pre-assigned here) |
| Gap log | **166 OPEN** (0 CRITICAL · 8 HIGH · 78 MEDIUM · 79 LOW · 1 unlabelled), live grep 04:20Z |
| Registry | **129 cells: 76 shadow · 1 active · 2 blocked · 1 dark · 49 not built** (CLAUDE.md Right-now, generated 12-08) |
| Surface (ADR-0074) | 103 registry-live · 0 unreviewed · 9 no-alarm · **red: memory** (12-07 18Z evening minimum 155 MB) |
| Disk | 68.1% used, 7.9 GB free; retention cron live |
| Capital | **$0 real.** `kelly_fraction = 0.0` on every live band; flat demo stakes only (ADR-0050 / 0072) |
| Look 2 (due 10:00Z 12-08) | export 301 rows, 31,386 bytes: fits the 52,000-byte cap, 1 page, plan_sha f5d4430137c7c57e (counts only) |
| Open PRs | Wave 151: #751 (151.3, draft) · #752 (151.4, draft) · #753 (151.2) · #754 (151.5, draft) · 151.1 none yet · #686 parked |

---


## 🌲 RUNNING SITREP — the forest (kept by every strategic window; **SW-11 from Wave 151, 2026-12-07 →**; SW-10 ran Waves 131 → 150. Register: `04_EXECUTION/WINDOW_REGISTER.md`)

*Last update: **SW-10 handoff, 2026-12-07, Wave 150 CLOSED.** The previous sitrep (last recomputed at the W133/134 close) is archived in
ACTIVE_QUEUE_ARCHIVE.md; it was not recomputed at closes 135-150 (SW-10 audit). SW-11 recomputes at every close.*

### 📏 DISTANCE TO OPTIMUM — SW-10 handoff 12-07 (box `distance_read` 20261206T2055Z; D6 box d6_read 12-04 23:07Z)

| Measure | Value | Source / note |
|---|---|---|
| B1 · B1H | 77 / 129 · **65 writing** | B1H counts only cells writing rows (4 stale, 4 FLOW identity copies, 4 MLB out of season) |
| B2 · B3 · B4 | 22 / 26 · 5 of 5 bands · 6 props families, 1 parlay/combo family | |
| D1 | NFL {matchup, personnel, team, weather} on main (148.3); box read still shows team only | |
| D6 | **1-14 / 129** (strict 1 · loose 14, interim) · loose NBA 5 · NFL 2 · NHL 7 | range per D10; loose count winner's-curse prone (W145.1) |
| E1 · E2 · E3 | 6.5% of 6,931 demo orders filled · +$0.049 / filled contract after fees (451 settled) · fills 52.1% vs non-fills 48.4% | E2 interval at Look 1 spans 0 |
| P1 · P2 · P3 | 25 / 49 · 25 verdicts (12 hypotheses parked) · no first-look date | flat all of SW-10 |
| POWER (new, W151.3) | **13 of 34 open tests can decide this season** · NFL 5/12 · NBA 7/14 · NHL 1/2 · MLB 0/2 · cross-sport 0/4 | box `distance_read` 20261208T050921Z |
| OPEN gaps | 166 (GG max GG-2064) | 214 peak 12-04 |
| Surface | 103 live · 0 unreviewed · 9 no alarm · **red: memory** (12-07 18Z 155 MB) | `runtime_registry.py surface`; `mem_sample_read` 12-08 00:44Z |
| Disk | **68.1% used, 7.9 GB free** (was 75% on 12-04); retention cron live, compressing daily, 0 errors | SW-11 box `disk_retention_readback` 20261208T010207Z. The "~80% by 12-14" projection is superseded |

*SW-11 Wave 151 close, 12-08 05:30Z: recomputed from box `distance_read` 20261208T050921Z. B1 77/129, B1H 65, B2-B4, D6 (box d6_read 12-04), E1-E3 (fill join 12-03) and P1-P3 are unchanged; the POWER row is new. The measures that move next are E (Look 2, 10:10Z; the earned-leaf flip) and B1H (memory-gated flips once 151.1 + 152.1 deploy).*

---

## ▶ NOW — WAVE 169 · SW-11 · seven Sonnet blocks, 169.1-169.7 (operator 12-21 20:39 PT: "Send me 5 for the next wave"; 169.6-169.7 gap burn added 21:24 PT)

**Wave 168 close (12-22 ~05:00Z).** All four land as one PR, #847, merged before this wave was sent.
- **168.1:** engine runner built (11:00Z, approved, not yet installed); GG-2164/2165 fixed; the NBA producer builds 0 games on the box
  (GG-2166).
- **168.2:** ledger v2 settlement built; 0 rows settled until its box key runs.
- **168.3:** DESK-WHEN, 7 of 115 cells survive false-discovery control, mostly RIDE acted 0-2 h before start; DESK-WHAT, 0 of 32.
- **168.4:** NFL share-based redistribution beats base (−0.0079 [−0.0247, +0.0033]); the NBA playing probability helps
  (−0.0072 [−0.0100, −0.0045]), mostly by correcting a level bias (the engine prices yes at 0.359 against 0.417 observed). Both are behind
  the mid.

**Box reads tonight (window, 12-22 04Z):**
- NHL engine on the box: 11 games, 330 rows, all anchored, 0 errors.
- Backfill, taker net per contract: RIDE +0.0076 [−0.0036, +0.0183] (31,054 fills), FADE +0.0068 (12,616), MOMENTUM +0.0121 (10,156); every
  interval spans 0. **NHL puck line RIDE +0.0575 [+0.0056, +0.1048]** (286 fills, 166 games) is the one cell that clears costs. Every
  resting decision is "unknown_tape": no trade prints, so no resting fill can be decided.
- Parlay RFQs: demo answers 92.7% (229 of 247, 25 nights, median 4.9 s); **the quoted YES sits a median 0.19 above the engine's price for
  the same combo.**

**What 169 does with two waves left.** It turns the first evidence into tests and live inputs, not more one-off measurements:
- the other side of the pot of gold: are parlays priced rich (169.1);
- the first theses through gate 1, pre-registered and counted forward (169.2);
- the NBA engine running on the box at the right level (169.3);
- engine prices as live tree splits where they earn (169.4);
- the trade tape that makes resting fills decidable (169.5).

**Pillars:** PROOF (169.1, 169.2) · DEPTH D5(b) / D6 (169.3, 169.4) · EXECUTION E2 / E3 (169.5). No PLUMBING block.

**Dependencies:** none. Everything a block reads is in #847 (Wave 168) or in a box result named in it. **First step in every block:**
`git fetch origin && git merge --no-edit origin/w168-land-all` brings in 168's code whether or not #847 has merged yet (once it has,
the merge is a no-op).

**Rules:** Hard Rule 17 and `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md`. Frozen populations stay sealed. A route change to the serving path
is the operator's call (router-v2 / LEAF-MAP-FWD), so anything that changes routing is challenger-only. Box keys you add are TO RUN.

| Block | Owns |
|---|---|
| 169.1 | `12_EXPLORATORY/pot_of_gold/`, `scripts/pot_of_gold_rfq_answers_read.py`, new `src/prediction_market_bot/decision_trees/combo_fade_orders.py`, its keys |
| 169.2 | new `12_EXPLORATORY/desk_confirm/`, its own new lines in HYPOTHESIS_DOCTRINE (II.10 DESK rows and new PREREG rows) |
| 169.3 | `src/prediction_market_bot/nba_engine/`, the NBA section of `scripts/board_draws_produce.py`, its keys |
| 169.4 | `src/prediction_market_bot/decision_trees/router.py` (challenger split only), `scripts/run_board_engines.py` (schedule), the NFL availability wiring in `src/prediction_market_bot/nfl_engine/` |
| 169.5 | `scripts/archive_dense_capture.py`, `12_EXPLORATORY/exec_backfill/`, its keys |

---

### W169.1 — ARE PARLAYS PRICED RICH? THE OTHER SIDE OF THE POT OF GOLD

```
W169.1 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — demo's RFQ answers price a combo's YES a median 0.19 above the engine. If the engine is the better-calibrated price, the
retail parlay is rich, and the arm is its other side ("beating buddy off his phone placing parlays, that's the first step"). Settle the
quoted combos and find out.

READ FIRST: COMMON_RULES.md; `scripts/pot_of_gold_rfq_answers_read.py` and `scripts/run_pot_of_gold.py`; box result
20261222T043724Z_pot_of_gold_rfq_answers_read (answered 229 of 247, 25 nights); the same-game correlation correction w166_2_nfl_a
(`12_EXPLORATORY/` 166.2 result); HYPOTHESIS_DOCTRINE II.5 (pot of gold).

1. **Settle every answered combo** from Kalshi results by leg. Per combo: quoted YES, engine price (with w166_2_nfl_a for NFL), and the
   result. Report log loss and Brier of quote vs engine vs result, hit rate vs each price by leg count, game-clustered intervals and n. At
   this n it is descriptive: say so.
2. **If the quote is rich** (the engine calibrates better and the hit rate sits below the quote): build the other side as a demo path
   through RFQ, built OFF. New `src/prediction_market_bot/decision_trees/combo_fade_orders.py`, a new switch `PM_COMBO_FADE` (default
   off), a new PREREG H-COMBO-FADE-1 with its HYPOTHESIS_DOCTRINE row, and caps with their own derivation. Kelly 0. **If it isn't**,
   report it as a routing result and park the thesis for R&D.
3. Add a new box key `combo_rfq_settle_read` that re-settles nightly so n grows.

Handoff: the settled table, the verdict as a routing result, the PREREG path if built, keys TO RUN, and what was not verified.
END OF BLOCK
```

---

### W169.2 — CONFIRM ZONE: THE FIRST THESES THROUGH GATE 1, PRE-REGISTERED AND COUNTED FORWARD

```
W169.2 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — Program DESK's first candidates move from EXPLORE to CONFIRM (HYPOTHESIS_DOCTRINE II.10). Each is pre-registered, with a
forward scorer counting it from now. This is how an exploratory number becomes something that can earn a leaf.

READ FIRST: COMMON_RULES.md; HYPOTHESIS_DOCTRINE II.10 and I.4-I.6; `12_EXPLORATORY/research_desk/rounds/20261222_DESK-WHEN.md` (7
survivors); box result 20261222T042642Z_exec_backfill_net_read (NHL puck line RIDE as taker +0.0575 [+0.0056, +0.1048], 286 fills, 166
games); `12_EXPLORATORY/exec_backfill/` (SEALS).

1. **Gate 1 audit, per candidate:**
   - a mechanism written down;
   - survival under false-discovery control across ITS OWN round. Re-run the backfill's per-cell results under BH: NHL puck line RIDE
     is one cell of many;
   - net after fee and spread;
   - no sealed rows.

   A candidate that fails is reported with its reason, and stays parked for R&D.
2. **For each that passes, a pre-registration** in a new `12_EXPLORATORY/desk_confirm/PREREG_<id>.md`:
   - effect size, and n at 80% power;
   - pooled where leaves share a mechanism; sequential looks;
   - its own population, disjoint from every frozen test's.

   Add a forward scorer that reads logged rows and arm orders, with no router change, and a new box key `desk_confirm_read`. Each
   candidate's line in II.10 moves to CONFIRM. The window freezes the pre-registrations (delegated).
3. **Calendar.** From current volume, each test's first look date. MLB candidates accrue nothing until April 2027: say so, and rank the
   in-season ones first.

Handoff: per candidate pass / fail with reason, the PREREGs, look dates, keys TO RUN, and what was not verified.
END OF BLOCK
```

---

### W169.3 — THE NBA ENGINE RUNS ON THE BOX, AT THE RIGHT LEVEL, WITH AVAILABILITY

```
W169.3 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH — NBA has the biggest slate and the weakest engine. On the box it builds 0 games (GG-2166). It prices yes too low across
the board (0.359 against 0.417 observed, 168.4). Its playing-probability input isn't wired. Fix all three so that the scheduled runner
(168.1) prices NBA every night.

READ FIRST: COMMON_RULES.md; gap log GG-2166; box result 20261222T040659Z_board_draws_scratch_run; `scripts/board_draws_produce.py` (NBA
section); `src/prediction_market_bot/nba_engine/availability.py` and the 168.4 result in `12_EXPLORATORY/availability_pit/`;
`02_ARCHITECTURE_DESIGN/DATA_SOURCES.toml`.

1. **GG-2166.** Find exactly which raw files the NBA producer loads, and how the box gets current-season data from a permitted free
   source in DATA_SOURCES.toml. Never route around a site that blocks the box: a blocked source is a registered gap. Add the refresh as
   a box key, and a new key `board_draws_nba_dry` that proves tonight's games build.
2. **Level.** Fit a versioned level correction on earlier dates and score it on later ones: props and the four game families. Report
   engine with vs without vs the mid: log loss, intervals, n. The default stays unchanged.
3. **Availability live.** Wire availability.py's playing probability into the NBA producer as a versioned input behind a new switch
   `PM_NBA_AVAILABILITY` (new, default off), stamped point-in-time from Muse's lineups.

Handoff: GG-2166 cause and fix, the level table, the wiring, keys TO RUN, and what was not verified.
END OF BLOCK
```

---

### W169.4 — ENGINE PRICES BECOME LIVE TREE SPLITS FOR THE FIVE FAMILIES THEY EARN

```
W169.4 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH — the engine earns over the generic models on NFL moneyline and total, and on NHL moneyline, puck line and team total
(167.4, `game_routes.py`). Today its price only fills a logged record (`router.route_dual`). Make the engine-vs-market gap a split the
trees use for those five families: challenger route logged, serving path unchanged. Measured as D5(b) applied splits and D6.

READ FIRST: COMMON_RULES.md; `src/prediction_market_bot/decision_trees/router.py` (route_dual, the tree's split inputs);
`src/prediction_market_bot/board_draws/game_routes.py`; `scripts/run_board_engines.py` (168.1, schedule 11:00Z; tips before 15Z and
19-23Z get no band); the 168.4 NFL share rule; HYPOTHESIS_DOCTRINE (router-v2 / LEAF-MAP-FWD population).

1. **The split.** For rows whose family routes to the engine, the gap (engine minus anchored market, in its horizon band) enters the
   per-cell tree as a split candidate. Leaves are judged by the router's own per-leaf rule on net after costs. The challenger route is
   logged beside the serving one, and the serving path is unchanged: switching it is the operator's call.
2. **Every tip gets a band.** Add producer runs to the runner's schedule so that tips before 15Z and 19-23Z get pre-game prices. Show the
   memory and time arithmetic against the evening gate (≥280 MB free 00Z-07Z), from 168.1's measured steps.
3. **NFL availability live.** Wire 168.4's share-based redistribution into the NFL draws as a versioned input behind a new switch
   `PM_NFL_AVAILABILITY` (new, default off).
4. **The number.** Replay on logged rows with engine prices (manual runs, NHL tonight). Per family: how many routes the split changes,
   and the challenger vs serving net where the rows are settled.

Handoff: the split as built, the replay counts, the schedule arithmetic, and what was not verified.
END OF BLOCK
```

---

### W169.5 — THE TRADE TAPE: RESTING FILLS BECOME DECIDABLE

```
W169.5 - EXECUTION - MODEL: Sonnet - ~3 h
PURPOSE: EXECUTION — every resting decision in the backfill is "unknown_tape" (12-22 net read), so how resting orders would have done is
unknown. That is the axis that matters most on a thin demo book. The capture exists (`scripts/archive_dense_capture.py`, prints mode),
paused until the operator approves `archive_dense_install` by name. Make it lean, measure its budget, and make the backfill read it.

READ FIRST: COMMON_RULES.md; `scripts/archive_dense_capture.py` (prints, W127.4 cut); its RUNTIME_REGISTRY entry (paused; gates: disk
under 80% after 30 days, request rate under half the documented limit); `12_EXPLORATORY/exec_backfill/` (the resting rule, sure / maybe);
the box result 20261222T042642Z_exec_backfill_net_read.

1. **Lean capture.** Prints only for markets in our order streams and challenger rows, from listing to settlement, at a measured request
   rate and disk per day. Prove both install gates with arithmetic from the measurements.
2. **The backfill reads prints.** Resting fills are decided as sure or maybe where prints exist, with tests on fixtures. Decisions without
   prints stay unknown and are counted.
3. **The number now.** On the prints already archived (3 h pre-start windows since 11-10): resting decisions decided, and net per
   placement (resting vs taker) per arm. Then the operator can approve `archive_dense_install` on numbers.

Handoff: the budget arithmetic, resting decisions decided and net per placement, keys TO RUN, and what was not verified.
END OF BLOCK
```

---

### W169.6 — BURN THE NINE OPEN HIGH GAPS (operator 12-21 21:24 PT: "The 9 high priority gaps will need to be addressed in one terminal block")

```
W169.6 - PLUMBING - MODEL: Sonnet - ~3 h
PURPOSE: PLUMBING (OPERATOR-REQUESTED) — close or fix the nine OPEN HIGH gaps, each with its own evidence (D15: a gap closes only with per-gap evidence, never by
archiving or regrouping). There are no OPEN CRITICAL gaps: GG-166 and GG-170 are already RESOLVED in the archive. GG-2166 (NBA on the box)
is 169.3's, so leave it.

You own exactly these entries in `03_DECISIONS/GOVERNANCE_GAP_LOG.md`: GG-004, GG-312, GG-333, GG-1010, GG-2014, GG-2046, GG-2049,
GG-2054, GG-2073. Touch no other entry; 169.7 owns the rest.

HOW TO CLOSE ONE: set its status line to `**Status:** RESOLVED (<date>, W169.6: <evidence>) · **Severity:** <unchanged>`. Evidence is a
commit sha, a file:line, a test name, or a box result stem. CLOSED-AS-SUPERSEDED / CLOSED-AS-DUPLICATE (naming what supersedes it) are
allowed where true. A gap whose fix is real work under about 45 minutes: do the fix, with a test. A gap that truly can't close now stays
OPEN with one dated line saying what blocks it, and it isn't counted.

THE NINE, AND WHERE TO START (verify each start; never assume):
1. **GG-004** (EV benchmark wasn't the commercial question): APR-0024 (`clean_n ≥ n*`, variance-derived) and ADR-0076 (G6 per book,
   sport) now define the commercial question. If they cover it, CLOSED-AS-SUPERSEDED.
2. **GG-312** (36 accepted ADRs with no APPROVALS_REGISTER row): mechanical. Add the missing rows from each ADR's own header, then run
   `scripts/check_register_parity.py` clean.
3. **GG-333** (EXP-035 candle numbers VOID): find every consumer of those candle numbers (grep). If none, close with the VOID recorded in
   HYPOTHESIS_DOCTRINE. If one remains, cut it.
4. **GG-1010** (NHL confirmed starting goalie not free): Muse now supplies NHL goalies, read by
   `src/prediction_market_bot/decision_trees/filters/nhl_depth.py` and the NHL producer. Evidence: vendored goalie files under
   `qualitative_data/archive_vendor/snapshots/live/nhl/` plus the reader test.
5. **GG-2014** (box ~39 MB free, 20 OOM kills in 24 h): today's read is box result 20261222T045740Z_mem_sample_read (lowest hours 167
   and 220 MB, below the 250 MB floor; 346 MB at 03Z). File the OOM-kill count read (box key `box_memory_read`, outside 16Z-04Z). Restate
   the gap with today's numbers, or close it if the 39 MB / 20-kill condition is gone and a separate current gap covers the evening floor.
6. **GG-2046** (NBA PAM / archive splits log only `unknown`: no roster / rotation provider): Muse lineups now pass intake (W167.3) and
   `src/prediction_market_bot/nba_engine/availability.py` reads them (W168.4). Wire those splits to that provider, with a test, or show
   they already read it.
7. **GG-2049** (box disk 74%, growing 0.5%/day): read the disk now (box key `disk_read`) and check what
   disk_retention changed. Close it with the number if it's under the install gate's projection.
8. **GG-2054** (the Mac checkout 1,105 commits behind): `.claude/hooks/session_guard.sh --session-start` now refuses a checkout more than
   200 behind. Evidence: the guard and its test.
9. **GG-2073** (demo fill stall had no named cause): the cause was named and fixed. Production-priced orders were crossing an emptied
   demo book; DEMO_BOOK_PRICING has been ON since 12-17 (#808), and fills went 5/308, then 13/370 (demo_book_funnel results 12-18).

After every change, run `python3 scripts/lib/gg_id_uniqueness_check.py`, then `python3 scripts/generate_gap_arm_index.py`, then
`python3 scripts/retire_resolved_gaps.py --apply --out-src 03_DECISIONS/GOVERNANCE_GAP_LOG.md --out-archive
03_DECISIONS/GOVERNANCE_GAP_LOG_ARCHIVE.md`.

Handoff: per gap closed / fixed / still open, with its evidence, and the live OPEN count before and after (the anchored grep in CLAUDE.md
Step 3).
END OF BLOCK
```

---

### W169.7 — WIDE SWEEP: OPEN GAPS UNDER 100 (operator 12-21 21:24 PT: "Arbitrary goal is to get it under 100")

```
W169.7 - PLUMBING - MODEL: Sonnet - ~3 h
PURPOSE: PLUMBING (OPERATOR-REQUESTED) — 192 OPEN today; under 100 means at least 93 closed, each on its own evidence (D15). The operator expects most to be
closable: "I'd be hard-pressed to believe that there are more than 100 that is so consequential or can't be addressed right now at this
current state of the project".

You own every OPEN MEDIUM, LOW and UNSPECIFIED entry in `03_DECISIONS/GOVERNANCE_GAP_LOG.md`. Not the nine HIGH ones (169.6), not
GG-2166, and not any gap a 169 block opens tonight.

WORK IN THIS ORDER (it front-loads the cheap closes):
1. **Export the list.** Write a CSV (id, title, severity, opened, pillar) to a new `12_EXPLORATORY/gap_sweep/OPEN_20261222.csv`, oldest
   first. The oldest are the likeliest to be superseded.
2. **Superseded or already fixed.** For each gap, `git log -S '<key identifier>' --oneline` and grep the code it names. If the defect is
   gone (renamed, deleted, retired, replaced by a later ADR / doctrine), close it with RESOLVED (commit / file evidence) or
   CLOSED-AS-SUPERSEDED (name what replaced it). Most of the pre-November entries should fall here.
3. **Duplicates.** Group by subject (the arm index helps). Keep the most specific, and mark the rest CLOSED-AS-DUPLICATE naming the
   survivor.
4. **Quick fixes.** A gap whose fix is under 15 minutes (a doc line, a missing test, a stale constant): fix it with a test where it's
   code, then RESOLVED.
5. **What's left** stays OPEN, untouched. Never downgrade severity, reword, or defer to make the count. In the handoff, list the
   remaining ones grouped by what blocks them (season, data, operator decision, real work), so the next window can plan them.

STATUS LINE FORMAT, unchanged except the token: `**Status:** RESOLVED (<date>, W169.7: <evidence>) · **Severity:** <unchanged>`.
Resolved-class tokens (`scripts/retire_resolved_gaps.py`): RESOLVED, CLOSED-AS-ARTIFACT, CLOSED-AS-DUPLICATE, CLOSED-AS-SUPERSEDED.

Commit in batches of about 20 gaps. After each batch run `python3 scripts/lib/gg_id_uniqueness_check.py`, then `python3
scripts/generate_gap_arm_index.py`. At the end, retire: `python3 scripts/retire_resolved_gaps.py --apply --out-src
03_DECISIONS/GOVERNANCE_GAP_LOG.md --out-archive 03_DECISIONS/GOVERNANCE_GAP_LOG_ARCHIVE.md`. Box reads only if a gap needs one: one per
push, outside 16Z-04Z.

Handoff: closed by class (fixed / superseded / duplicate / quick-fixed) with counts, the live OPEN count before and after, and the
remaining list by blocker.
END OF BLOCK
```

## Needs your decision

> **APPROVED 2026-12-21 21:09 PT (operator: "Yes I approve"):** `archive_dense_install`, run by the window only after 169.5 shows that disk
> use and request rate fit the install's gates (disk under 80% after 30 days, request rate under half the documented limit).

> **APPROVED 2026-12-21 18:36 PT (operator: "Yes I approve the install"):** `board_engines_install` (168.1), demo only, kelly 0. The window
> runs it after 168.1 lands, with its memory numbers clearing the evening gate.

> **APPROVED 2026-12-21 16:56 PT (operator: "Yes I approve the two installs."):** `engine_arm_orders_install` (167.1) and
> `props_shape_orders_install` (167.2), demo only, kelly 0. The window runs each after its block lands, with the PREREG frozen and memory green.
> **SW-11 12-18 (Wave 164) — EXECUTION: RULED 14:59 PT ("Proceed").** Backfill execution against history (164.5). Taker fills are backfilled almost
> exactly; resting fills come out as a range. Demo's real fills calibrate the backfill. Pooling (option 1) comes with 164.5's PREREG draft for your approval.
> **Still waiting on you:** the FINAL anchored PREREG (`12_EXPLORATORY/anchored_delta/PREREG_FINAL_H-ANCHOR-CMP-1.md`); flipping DEMO_BOOK_CROSSING=edge
> (163.3, demo only, built OFF), which matters only once you pick option (1) or (2); ARCHIVE_READ_TOKEN.

> **SW-11 12-15 19:30 PT: one action only you can take.** Create a fine-grained GitHub token, read-only, for repository eignacio1/sports-intel-archive
> (Contents: Read), and save it as Actions secret ARCHIVE_READ_TOKEN in eignacio1/prediction-market-bot. Without it the bot's copy of Muse's files
> stays frozen at 12-08 (W160.6 builds the daily refresh that uses it).

> **SW-11, 12-15:** (1) send the Muse message (`04_EXECUTION/MUSE_MONDAY_2026-12-15_DRAFT.md`, paste section); (2) after tonight's Look 3, your ruling on DEMO_BOOK_PRICING (#788; `12_EXPLORATORY/demo_pricing/DECISION_DEMO_PRICING.md`).

> **RULED 2026-12-08 22:14 PT (operator: "Yes you have my approval for the recommendations regarding operator decisions"): all three as recommended.** (1) vendor switch stays on; #769 rebased as #770 and merged by the window. (2) wait for 154.1, then decide (b) as a labeled secondary read. (3) stop t4-mlb until MLB spring training: the window adds a stop task after 154.2 lands (154.2 owns box_tasks.py this wave), registry status in the same PR. Was: SW-11, Wave 153 close - three for the morning:
> **1. Muse NHL snapshots: confirm your yes.** The 153.5 terminal recorded your approval as "Continue -- you have my approvals" and switched
> `PM_MUSE_SNAPSHOT_VENDOR=on` on the box; PR #769 (pin bump to 8243720d) is green. The window did not see that approval, and it is not in
> DECISION_LOG. Your 19:44 ruling said switch-on after memory is green. **Recommended: keep it on and merge #769** (read-only small files;
> NHL goalie rows reached the bot for the first time, 0 -> 590). The window holds #769 until you say yes.
> **2. Execution measurement if the demo book is dead (decide before Look 3, 12-15; 154.1 brings the facts).** (a) Taker orders on demo
> for chosen arms: always fill, but they only measure the cost to cross a thin demo book. (b) Measure execution against the production
> venue's public tape as a labeled counterfactual beside E1. Doctrine says that is not execution evidence (GG-527), so it would need your
> amendment. (c) Accept that real execution evidence waits for G6. **Recommended: wait for 154.1;** if the fast fills were one source that stopped,
> then (b) as a labeled secondary read plus settlement-first pooled tests (154.4), with no change to H-EXEC-4.
> **3. Idle MLB service holds memory.** `run_t4_mlb_live.py` (t4-mlb, the one ACTIVE cell) held 133 MB at the 12-08 evening's lowest
> hour with MLB idle until 2027. Stopping it until spring frees the most memory of any single change, and memory gates the NFL ARITH flips and the
> NHL in-play install. **Recommended: stop t4-mlb until MLB spring training** (no real capital involved; restart is one line). Your call by name.

> **SW-11 (12-07 ~17:50 PT), new:**
> **DONE 2026-12-07 17:37 PT (operator: "Go ahead and switch them off"):** SW-10's two leftover scheduled tasks are disabled. Was: switch off two of SW-10's scheduled tasks: "H-EXEC-4 Look 2 (12-08)" (11:00Z) and "After Look 2: retire markout, lift NFL withholding" (11:40Z). My copies run first (10:10Z, 10:50Z) and ownership is logged in DECISION_LOG, so theirs should stand down; switching them off removes the risk.
> **Muse:** the 12-07 message was applied 05:00Z (16 jobs, 83 runs/week, STATUS 1.32 MB -> 0.33 MB). **Reply to send now** (in chat and below): IG unfollow watch stays off this week (your call: say the word to turn it on); feed-pulse jobs: does it cost usage; claim order C-5889 then the 61 cut-off chunks; usage % in HEARTBEAT.
> **RULED 2026-12-08 19:44 PT (operator: "Proceed with recommendations for those decisions"): (a)+(b) now, (c) after W153.2; DOCTRINE §1 + HYPOTHESIS_DOCTRINE I.6.** Was: Unit of testing (B-198) - the window recommends (a)+(b): 152.2 showed the one earned leaf does not replicate on independent data (-0.4c on 196 games), and 1 BH pass in 83 leaf looks is weak evidence on its own. (a) **No new 15-game leaf tests**; existing frozen ones run to their looks. (b) **New forward tests at the split / mechanism level, pooled across leaves, with sequential monitoring** (e.g. the NBA shot-zone split if 153.6 holds), each with power and a decision date this season stated up front. (c) **Fill-based execution tests** once 153.2 restores fills. Your call: (a)+(b) now, (c) after 153.2; or something else.
> **RULED 2026-12-08 19:44 PT: vendor.** Was: B-134 - Muse snapshot files on the box: the window recommends **vendor** the small daily snapshot files into the bot repo at a pinned archive SHA (the box already pulls the repo; no token on the box). 153.5 builds that path OFF either way; switching it on is a separate step you approve by name once memory is green (and a pin bump is a PREREG amendment, yours).
> **151.4 and B-134:** once the archive split is scored, putting its small derived table on the box is your open B-134 call (vendor at a pinned SHA, recommended). Nothing reaches the box until you say yes.

> **SW-10 handoff (12-07) — open for Earl, one line each, SW-11 owns them:**
> **Unit of testing (SW-10 audit, B-198):** coarser leaves / pooled-sequential / fill-based tests, vs ~one earned leaf a year. Recommended: no new 15-game leaf test until you answer; brief `12_EXPLORATORY/edge_location/power_ledger/STEPBACK_W150_1.md`.
> **Step-back** (your 12-05 ask): after Look 2, using the brief above.
> **GG-2054:** move the stale Mac root checkout (your machine). Recommended: yes.
> **B-134:** Muse token vs vendoring. Open.
> **Class-O gaps:** GG-1254 (pre-register a forward window for the 11 W89.2 survivors: yes, when ride is next scheduled); GG-416 (re-derive Gate 2/G7 on the tick grid before any gate cites it: yes); GG-408 (EXP-027 NFL incumbent has no artifact: retire the head-to-head recommended).
> **Hard Rule 9** band clause vs ADR-0068 horizon bands: your call (open since 11-30).
> **DECIDED 2026-12-06 14:36 PT (D15, operator: "No don't land the batch"):** #737 batch 2 (79 gaps archived unfixed) is not landed; #737 closed by the window (batch 1 already on main via #743). 150.2 does the evidence version and comments its closures on #737.
> **DECIDED 2026-12-06 13:29 PT (D13, operator: "I accept both recommendations"):** the withholding lifts for **the earned leaf only** (taker orders); every other NFL per-leaf leaf stays withheld. The 12-08 11:40Z scheduled run does it with W149.2's switch.
> **DECIDED 2026-12-06 13:29 PT (D14):** earned-leaf taker orders are **excluded** from H-EXEC-4's judged population from Look 3 (dated amendment `12_EXPLORATORY/edge_location/exec_fills/AMENDMENT_2026-12-06_EARNED_LEAF_TAKER.md`); Look 3's cut (look_3_cut -> ab_read) already drops them; 150.3 proves it end to end (B-196).
> **W148 (12-05 14:30 PT), FYI not a decision:** the API-Sports in-play source feeds only the 4 NFL last-quarter (T5) cells. The window flips those itself once 148.5's dry run shows rows, calls under budget and a memory figure the box can carry. The 4 full-game ARITH cells need a pre-registration amendment to run on API-Sports; 148.5 writes that decision for you.
> **DECIDED 2026-12-06 (operator: "proceed with the recommendation") — W148.5, the 4 full-game ARITH cells on API-Sports:** yes, as EXP-NFLINPLAY-003 (dated addendum, own id, 6-minute cadence, drive term off; 001 untouched and BLIND). Pre-registration committed, no code or env yet. Next: a block builds the runner change behind a default-OFF flag, then the window switches it on with the T5 flip. Arithmetic: `04_EXECUTION/W148_5_NFL_T5_FLIP_AND_ARITH_DECISION.md`.
> **W147.3 (12-05), the earned leaf's closing line:** amend the frozen decay-watch PREREG (PREREG_DECAY_WATCH_W146_1 s.2) so CLV is measured against the last archive mid before kickoff (covers 95.7% of rows; the old definition can never be measured for this leaf). Window recommends yes, as a dated amendment. Say yes / no.


> **DRAFT 12-05, your call (W146.1):** the first earned leaf's demo-fill qualification (`12_EXPLORATORY/earned_leaf/PREREG_QUALIFICATION_DRAFT_W146_1.md`).
> (1) Placement: **taker variant for this leaf only (recommended)**, or leave RIDE resting. (2) Lift the NFL withholding for **this leaf only
> (recommended)**, or for all NFL per-leaf leaves as D3 reads today. Accepting changes nothing by itself: the build (a leaf-scoped crossing rule,
> an order tag the placement A/B excludes) is its own block, Kelly stays 0, and it qualifies a leaf, not the NFL book or G6.

> **Decided 12-03 23:01 PT (D5):** NBA box scores from API-NBA's free plan. Account created by the operator 12-03 23:05 PT (100 / day per
> sport). W141.7 asks for the key at its terminal prompt (never the chat) and does the rest.

> **Decided 12-04 08:39 PT (D6):** D6 layer 5 counts by profit, always (theoretical while shadow). DOCTRINE §7; the code follows in B-165.

> **Decided 12-04 15:35 PT (D8, D9):** D6 profit is to be "regression backed against quant mechanics based on the type of bet that's being
> made, market, size etc etc" (B-179, next wave); interim counts reported as both numbers. NFL engine v3: "yes - switch NFL on" (ON).
> **Decided 12-04 15:39 PT (D10):** "our ACCEPTANCE for "profitability" can be banded ... we can proceed with a range". D6 is reported as a
> range (today 1-14 cells, interim); B-179 pre-registers the band edges on the regression-backed estimate.

> **Decided 12-05 10:07 PT (D11, D12):** retire the markout collector ("Yep go ahead and retire it"; the window files it after Look 2 on
> 12-08); the earned leaf's qualification PREREG accepted ("also yes put the demo orders on the leaf"), placement B (taker), in force from
> D3's lift after Look 2 once B-195 builds the taker variant.

> **Approved 12-04 11:04 PT (operator: "Yes approved"):** `nfl_combo_shadow_install` (NFL same-game combos T1-T3, pot of gold; W142.1;
> SW-10 D7). Not filed yet: the disk gate (GG-2049) refuses installs today. The window files it once, after 143.5 merges and a fresh
> disk_read shows the gate's projection within 80%, and reports the result.

> **Decided 12-03 16:33 PT** (operator: "proceed w recommendations for these operator decisions"; DECISION_LOG SW-10 D1-D4):
> 1. ESPN (GG-2033): no routing around the block; tips from a vendored schedule (W139.1); other ESPN consumers get permitted sources or GGs.
> 2. Leaf map (GG-2010): v1 stays frozen until LEAF-MAP-FWD's judged n; v2 is a pre-registered shadow challenger after W139.2's brief.
> 3. NFL per-leaf withholding: stays on until Look 2 (12-08 10:00Z), switched off in the first wave after.
> 4. Pot-of-gold weekly: `evidence_weekly_install` with PM_POT_OF_GOLD_ARM=1, approved; filed by the window once the budget is GREEN.

> **W139.1 (12-04), one line to confirm:** the vendored NBA tip times come from the `sportsdataverse-data` GitHub release (MIT; ESPN's schedule republished there, which the box already reads for its event store), not from an ESPN or NBA host. If you want a league-published file instead, say so and only the by-hand builder changes (GG-2040). The two ESPN hosts that still answer the box (`site.web.api.espn.com`, `sports.core.api.espn.com`) were NOT used. NFL kicked off 12-04 01:15Z with no injury snapshot and no in-play feed (GG-2037); nothing can recover that game.

> **W140.1 (12-04), a source decision for the NFL in-play pricer (GG-2037):** it is installed and live (your 11-25 approval), but it cannot see which game is live: its game list is the ESPN scoreboard (`site.api.espn.com`), which 403s the box. It now logs BLIND instead of IDLE. No permitted source for a live NFL game list exists in the repo (nflverse is post-game only). Two ESPN hosts still answer the box and were NOT used under your 12-03 rule: `site.web.api.espn.com` (scoreboard) and `sports.core.api.espn.com` (the plays feed it already reads once it has a game id). Choose: **(a)** permit one of them for the in-play pricer's game list only; **(b)** the window finds a non-ESPN free live feed (none known); **(c)** leave it BLIND until ESPN lets the box back. Under (b) or (c) the ~12-15 EXP-NFLINPLAY-001 forward look cannot reach its n (>= 40 games) this season. The injury snapshot and the position resolver no longer need ESPN (nflverse injuries / schedule; Kalshi settlement).

> **APPROVED BY NAME 2026-11-25 20:42 PT (approval stands, 0 of 5 installed; 12-01 GREEN read failed on two new peaks, W137.4 fixes them):** `props_arm_orders_install` · `nhl_inplay_install` · `data_offload_install` (accepts MoneyPuck's terms) · `archive_dense_install` · `mlb_board_install` (must run by 2027-03-18).
> **W131.1 STOPPED at the pre-check, 2026-11-26 04:52Z (GG-2014):** box free memory 39 MB (< 250 MB floor), 20 OOM kills / 24 h, SURFACE BUDGET RED (two silent NBA combo arms). Result stems `20261126T0452Z_box_memory_read`, `20261126T0452Z_budget_read`, `20261126T0501Z_silent_arms_read`. Next: a box memory/overlap fix wave, then re-run the pre-check and the five installs. Nothing to decide from the operator.
>
> **W134.6 (2026-12-01): combo RFQ writing rows, 0 OOM kills since #633, budget GREEN, but slate-peak memory unmeasured, so NOT GREEN; 0 of 5 installed.** `mem_sample_install` approved and DONE 00:44Z (logger live, once a minute, read-only, removable with `mem_sample_uninstall`). Next: after one full slate run `mem_sample_read` + `box_memory_read_w134`; GREEN gates the five installs. No yes needed from you now.
>
> **OPEN:**
> - **Muse's GitHub token expires ~2027-02-28** (fine-grained, sports-intel-archive only, made 11-30). Renew it before then: same steps, paste the new one into Muse's Settings → Secure store.
> - **Muse's git transport (Muse, 11-27):** Muse's runtime strips the SSH setting from its git config on every call, so Muse can't pull its queue or push snapshots. Fix it on Muse's side before runs resume Mon 11-30: allowlist that setting there, or give Muse HTTPS access with a token scoped to the archive repo only. Window recommends the scoped HTTPS token; never disable the safety wrapper.
> - ~~SW-9's Monday check-in~~ DONE 2026-11-25 20:49 PT: cancelled (operator); re-scheduled into SW-10's chat for Mon 11-30 21:00 PT (`trig_01F9qqN998ufNNN7w9Vo1WXU`).
> - Muse goalie / referee files on the box (W129.1): (a) read-only token in box .env, or (b) vendor small files at a pinned SHA. Window recommends (b), pinned past 11-24 after Muse resumes.
> - Long-carried: GG-529 (EXP-038 second look before January) · leaf map v2 promotion (GG-2010) · PM_LEAF_MAP_VERSION is yours.
> - **Markout collector cron minute (W145.5, 12-05):** `deploy/cron.demo_fill_markout` runs `4-54/10`, so :14 :24 :44 :54 land on the same minute as `nba_player_points_t3`
>   (`14,24,44,54`). The memory cut makes the overlap cheap (peak ~52 MB on the fixture vs 266), so this is tidiness, not urgency. Candidate: `9,29,49 * * * *` (every 20 min; the only
>   other jobs on :29 / :49 are the daily 13Z `nhl_event_store_refresh` and the 13:49 job). A 20-min cadence delays a +30 min markout by under 10 min. There is no install task for this
>   cron yet; it needs a `demo_fill_markout_cron_install` box task built first, then your approval of that name. **Also yours:** the job has written 0 new rows since 11-19 06:24Z
>   (no shadow orders logged after 11-18 00:51Z); retire it or keep it for when shadow orders return.

---

## DO NOT — standing

- **Never bypass, disable, or work around a permission control.** Record the exact command and the exact refusal text, then hand back. An approval authorizes a CHANGE, never a bypass.
- **Submit no order against the production Kalshi account or with real funds. Demo only, always.**
- Touch sizing or any `kelly_fraction` without an ADR, including T1.
- Push code to main while an MLB game is live (until GG-432 is decided).
- Promote `assert_ledger_invariants.py` to `--strict`.
- Repair or backfill a DERIVED field without establishing provenance first (GG-228).
- Land red work to clear a backlog.
- Relabel a pre-registered verdict, or change a pre-registered parameter, after seeing results.
- Recommend against a sport, band or market family on one finding.
- Modify or re-time an existing price-capture window. Additive sibling writers only.
- Rotate, truncate or clear a VPS log or journal.
- Restart a production service without a scoped, written authorization. Do not hand-pull on the VPS.
- Add or edit a cron entry without explicit operator authorization.
- Pre-assign T-/GG-/ADR- numbers. Claim at run time; verify uniqueness across `git log --all`.
- Report a live fix RESOLVED without proving the RUNNING process contains it.
- Manufacture a position, a row, a cohort member, a price, a fill, or a final score.
- Delete, truncate or rewrite a live pool file. Work on copies.
- Weaken a predicate, or widen an allowlist without citation, to raise a count.
- Modify `p_hits_gte_threshold` — 1,694 rows' provenance citation rests on its source hash.

