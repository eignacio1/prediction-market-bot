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

## ▶ NOW — WAVE 167 · SW-11 · six Sonnet blocks, 167.1-167.6 (operator 12-21 16:06 PT: "Give me 5 to send for the next wave"; 167.6 added 17:05 PT: "give me a separate block so another term can build out the code")

**Wave 166 close (12-22 ~00:30Z).** All five landed: #830 merged; #828, #829, #831 and #832 land as one PR, #833, which also carries the
Muse test fix. Built, measured locally, and **not yet run on the box**: prop rows by shape (166.1), NFL same-game correction w166_2_nfl_a
(166.2), backfill net per arm (166.3, memory fixed), NBA props scorer (166.4, rebounds engine holds on 84 games), NHL scratch / challenger
/ acceptance (166.5, producer 9 of 9 on the box). **The window runs every one of those box steps itself from 04:05Z tonight**, not a
block.

**What 166 exposed.** The engines price our cells and decide nothing. `router.route_dual` logs the engine's route next to the serving one,
and its own comment says nothing reads it "to place, size or order anything". Until #833 every board challenger row also routed NO_BET
(no horizon). So no engine price has chosen an arm, placed an order or met a fill. This wave puts engine prices into the decision path on
demo, where it is measured, and finds where the engine earns that right.

**Shape.** One question per block, each ending in rows or a number; any fix a block needs sits inside it. No PLUMBING block.
- engine prices place demo orders on game families (167.1);
- props priced by the measured shape place demo orders (167.2);
- Muse's availability files become engine inputs, point-in-time (167.3);
- where the engine earns at the market's level, per sport and game family (167.4);
- the NBA engine earns beyond rebounds (167.5);
- the research desk: a thesis registry and a paired policy replay harness, then its first round (167.6).

**Pillars:** EXECUTION E1-E3 (167.1, 167.2) · BREADTH B4 (167.2) · DEPTH D1 / D5(b) / D6 (167.3, 167.5) · PROOF (167.4, 167.6).

**Dependencies:** none. 167.1 and 167.2 read their allowed families from a switch, and the window sets it from 167.4's route table
after landing. No block waits on another.

**Rules:** Hard Rule 17 and `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES.md` (standing, new 12-21). Box keys you add are TO RUN in your
handoff. The window runs them in one chain, outside 16Z-04Z. Heavy measurement runs on your machine, not the 1 GB box: 12-19's box runs
of the anchor acceptance, the props score and the backfill net all died on memory or time.

| Block | Owns |
|---|---|
| 167.1 | new `src/prediction_market_bot/decision_trees/engine_arm_orders.py`, new `scripts/run_engine_arm_orders.py`, new PREREG dir `12_EXPLORATORY/engine_orders/`, its box keys |
| 167.2 | new `src/prediction_market_bot/decision_trees/props_shape_orders.py`, new `scripts/run_props_shape_orders.py`, new PREREG dir `12_EXPLORATORY/props_shape_orders/`, its box keys |
| 167.3 | `src/prediction_market_bot/archive_intake/snapshots.py` (nba:lineups contract, new nfl:practice family), `src/prediction_market_bot/nfl_engine/player_layer.py` (availability input, versioned), new `12_EXPLORATORY/availability_pit/` |
| 167.4 | new `src/prediction_market_bot/board_draws/game_routes.py`, `12_EXPLORATORY/board_anchor/` (local runs and results) |
| 167.5 | the NBA engine's player layer (new versioned correction only), `12_EXPLORATORY/nba_props_shape/` |
| 167.6 | new `src/prediction_market_bot/research_desk/`, new `scripts/desk_explore.py`, new `12_EXPLORATORY/research_desk/`, their tests and box key |

`scripts/box_tasks.py` and `deploy/demo_fill.env` are shared: each block adds only its own keys and lines and keeps everyone else's. Merge
main in before the push.

---

### W167.1 — ENGINE PRICES PLACE DEMO ORDERS (game families)

```
W167.1 - EXECUTION - MODEL: Sonnet - ~3 h
PURPOSE: EXECUTION — an engine-routed order stream on demo. The first time an engine price chooses an arm, places an order and meets a
fill. Measured as E1-E3 for the new stream. Kelly 0, flat demo stake.

READ FIRST: COMMON_RULES.md; `src/prediction_market_bot/decision_trees/router.py` (`route_dual`, `DualRoute.record`); `src/prediction_market_bot/board_draws/challenger.py` (where the dual
record is written, `row_source == "board"`); `src/prediction_market_bot/decision_trees/arm_orders.py` (gates, placement, log events); `deploy/demo_fill.env`;
`HYPOTHESIS_DOCTRINE.md` rows H-POOLED-1, H-EXEC-4, H-EXEC-5, H-DEMO-BOOK-EXEC-1 and router-v2 / LEAF-MAP-FWD, plus each one's PREREG
population filter.

1. **Keep the frozen populations sealed (do this first).** A frozen test is never changed. Every order from this stream carries
   `source = "engine_v1"`. For each frozen test above, show from its own population filter that an `engine_v1` row is excluded. A test
   replays a fixture through each filter and gets the same row counts with and without `engine_v1` rows. If any filter cannot exclude
   it without editing the frozen filter, that family is left out of this stream, and the handoff says which test and why.
2. **The stream.** Use the engine route of each board challenger row (`dual.engine`) when it has a tree, a side and a known leaf:
   - families come only from a new switch `PM_ENGINE_ORDER_FAMILIES` (comma list, default empty = off);
   - reuse arm_orders' gates (demo host, kill switch, band / time to tip, idempotency per (leaf, market, UTC day), demo-book caps with
     their own derivation, cash) and its placement;
   - log `arm_order` / `arm_would_order` / `arm_skip` to a new `logs/engine_arm_orders/orders.jsonl`, so `scripts/arm_orders_read.py` joins
     fills unchanged;
   - every skip is a counted reason.
3. **PREREG** in a new `12_EXPLORATORY/engine_orders/PREREG.md`, committed before any order:
   - new hypothesis H-ENGINE-ORDERS-1: engine-routed orders net above zero per filled contract after the fee;
   - per family × arm, the detectable effect at 80% power and its n, and the looks.

   Add its HYPOTHESIS_DOCTRINE line. The window freezes it (delegated, 12-08).
4. **Replay (the number).** Re-route the logged board rows from 12-14 to now with the fixed horizon (`tip_utc`). Report per sport ×
   family × arm: engine-routed arms, how many differ from the serving route, and the orders the stream would have placed after every
   gate. Do it on your machine from a new box export key you add (`engine_orders_replay_read`, counts only, no outcome field).
5. Add a cron entry in `RUNTIME_REGISTRY.toml` (status built-off) and a new readback key `engine_arm_orders_read`. Switch nothing on. The
   window sets the families from 167.4's route table.

Handoff: replay counts per family × arm, exclusion proof per frozen test, PREREG path, keys TO RUN, and what was not verified.
END OF BLOCK
```

---

### W167.2 — PROPS PRICED BY THE MEASURED SHAPE PLACE DEMO ORDERS

```
W167.2 - BREADTH - MODEL: Sonnet - ~3 h
PURPOSE: BREADTH — props, the retail-priced flow ("beating buddy off his phone placing parlays, that's the first step"), get an order
stream priced by 166.1's route table: engine rung, hurdle or generic, per (sport, stat). E1-E3 for props on new stats; B4 moves.

READ FIRST: COMMON_RULES.md; `src/prediction_market_bot/board_draws/prop_shapes.py` (ROUTES, COMBO_ROUTES); `src/prediction_market_bot/board_draws/challenger.py` (prop rows);
`src/prediction_market_bot/decision_trees/props_arm_orders.py` (EXP-NBAPROPS-002's 14 kept leaves: its population, which this block must not touch);
`scripts/run_props_arm_orders.py`; HYPOTHESIS_DOCTRINE prop rows.

1. **Sealed first, as in 167.1.** Orders carry `source = "props_shape_v1"`. Show EXP-NBAPROPS-002's and H-EXEC-4's filters exclude them,
   with a fixture test. A (stat, leaf) already in EXP-NBAPROPS-002's kept set is left out of this stream.
2. **The stream.** Order only on (sport, stat) rows whose route is `routed` (not provisional, not unmeasured), and only on stats in
   a new switch `PM_PROPS_SHAPE_FAMILIES` (default empty). Price each rung from the routed shape against the demo book at submit. Reuse
   props_arm_orders' gates, caps derivation and log events; log to a new `logs/props_shape_orders/orders.jsonl`.
3. **PREREG** new H-PROPS-SHAPE-1 in `12_EXPLORATORY/props_shape_orders/PREREG.md` before any order, with its HYPOTHESIS_DOCTRINE line.
4. **Next slates (the number).** On your machine, run the producer and challenger for the next NBA and NFL slates (public Kalshi reads,
   60 minutes at most). Report per (sport, stat, shape): priced rows, rungs within the caps, and the orders the stream would place.
   These are the same rows the box will log once the window runs 166.1's step.
5. Add a registry entry (built-off) and a new readback key `props_shape_orders_read`. Switch nothing on.

Handoff: rows and would-orders per (sport, stat, shape), the exclusion proof, PREREG path, keys TO RUN, and what was not verified.
END OF BLOCK
```

---

### W167.3 — MUSE'S AVAILABILITY FILES BECOME ENGINE INPUTS, POINT-IN-TIME (NFL inactives; NBA lineups accepted)

```
W167.3 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH — the personnel / availability factor class (D1) enters the NFL engine from Muse's snapshots, stamped point-in-time.
Today nothing reads NFL inactives, and NBA lineups from 12-17 on are refused at intake. Ends in price deltas per game.

READ FIRST: COMMON_RULES.md; `src/prediction_market_bot/archive_intake/snapshots.py` (FAMILIES, COMMON_FIELDS, the lineup contract, MARKER_STATUSES);
`qualitative_data/archive_vendor/snapshots/live/nfl/` (inactives files) and `live/nba/` (lineups); `src/prediction_market_bot/nfl_engine/player_layer.py`; the NBA
`04_EXECUTION/MUSE_MONDAY_2026-12-21.md` (job → reader map).

1. **NFL inactives → the NFL engine.** A player listed inactive in a snapshot stamped before kickoff gets zero snaps in the player layer,
   and his share is redistributed by the layer's own depth rule. The engine reads only snapshots with `snapshot_at_utc` before the
   price time. This ships as a new versioned input; the frozen engine fit stays unchanged.
2. **NBA lineups accepted at intake.** Accept the format Muse emits from Dec 23: `status` of confirmed, projected or out, plus a
   `game_id`. Use a fixture built from that description and keep the older format readable. nba_depth keeps logging. The NBA engine is
   167.5's: do not edit it here.
3. **NFL practice reports:** add an `nfl:practice` family only if `MUSE_MONDAY_2026-12-21.md` states its fields. If it doesn't, say so
   and skip it. No guessed contract.
4. **The number.** On every game the vendored files cover:
   - games where availability changed an input;
   - the board price delta, with input vs without, for spread, total and the affected props;
   - log loss vs the market on those games. This is descriptive: say the n and that it is not a test.

   Exclude H-POOLED-1's sealed games.

Handoff: games changed, price deltas, n, the PIT rule as built, and what was not verified.
END OF BLOCK
```

---

### W167.4 — WHERE THE ENGINE EARNS AT THE MARKET'S LEVEL, PER SPORT AND GAME FAMILY

```
W167.4 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — props got a measured route table (166.1); game families have none. Build it: per sport × family (spread / puck line,
total, moneyline, team total), engine anchored vs best generic vs the market. Route a family to the engine only where it earns. The
table sets 167.1's families.

READ FIRST: COMMON_RULES.md; `12_EXPLORATORY/board_anchor/` (`run_accept.py`, 166.5's resumable acceptance `--rows-cache`
`--deadline-s`); `src/prediction_market_bot/board_draws/prop_shapes.py` (copy its ROUTES shape: routed / provisional / unmeasured, with source); the box results
20261219T041027Z / 041152Z (NBA and NFL acceptance died on the box's 400 MB cap: run them on your machine).

1. Run the acceptance for NFL, NBA and NHL on your machine: pre-floor seasons, plus admissible games after Nov 6. H-POOLED-1's sealed
   handicap-line games from 12-14 stay out. Data pulls are 60 minutes at most each; use the caches.
2. Per sport × family: log loss and Brier vs the market's mid at the same horizon, game-clustered intervals, and n. Mark `routed` only
   where the interval clears the mid or the best generic, the same rule 166.1 used.
3. Write `src/prediction_market_bot/board_draws/game_routes.py` (frozen table, source per row) with a test that reproduces each row from the stored result.

Handoff: the table (sport × family → route, effect, interval, n), the rows that changed versus the provisional engine-everywhere default,
and what was not verified.
END OF BLOCK
```

---

### W167.5 — THE NBA ENGINE EARNS BEYOND REBOUNDS (points, threes, assists)

```
W167.5 - DEPTH - MODEL: Sonnet - ~3 h
PURPOSE: DEPTH — on NBA props the engine beats generic only on rebounds (165.4, held at 84 games in 166.4). Find why it loses on points,
threes and assists, fix the player layer at the cause, and re-score on the same games.

READ FIRST: COMMON_RULES.md; `12_EXPLORATORY/nba_props_shape/` (RESULT_W165_4_NBA.md, collect / score / shape);
`12_EXPLORATORY/props_collect/result_w166_4_local.json` (177 games, 2026-03-20 .. 04-13); the NBA engine's player layer and minutes
model.

1. **Diagnose on the scored games:** split the engine's miss by minutes error vs per-minute rate error vs shape (variance and zero mass),
   per stat. The largest share is the cause.
2. **Fix it as a new versioned correction**, selected on the earlier dates only. Examples: a minutes distribution in place of a point,
   usage that shifts with who is on the floor, threes as attempts × make rate.
3. **Re-score** on the later dates: engine (corrected) vs best generic vs the mid, per stat, with log loss, Brier, game-clustered
   intervals and n. Update the route row in your result file. Do not edit `prop_shapes.py`, the frozen table; the window applies it.

Handoff: the cause per stat with its share, the correction, re-scored rows, and what was not verified.
END OF BLOCK
```

---

### W167.6 — THE RESEARCH DESK: THESIS REGISTRY + PAIRED POLICY REPLAY, FIRST ROUND (DESK-HOW)

```
W167.6 - PROOF - MODEL: Sonnet - ~3 h
PURPOSE: PROOF — Program DESK (HYPOTHESIS_DOCTRINE II.10, operator 12-21) gets its engine. Every deployment thesis is replayed on the SAME
logged opportunities as its baseline, so the result measures the deployment choice, not the price. Ends in the first EXPLORE round's paired
numbers for DESK-HOW (placement).

READ FIRST: COMMON_RULES.md; HYPOTHESIS_DOCTRINE II.10 (sources, axes, zones, gates, BH q = 0.10); the board
https://claude.ai/artifact/E2NbuqVdaRpK22buus2toj; `src/prediction_market_bot/board_draws/challenger.py` (ledger v2 rows);
`12_EXPLORATORY/exec_backfill/` (backfill, `sealed.py` SEALS); `src/prediction_market_bot/decision_trees/arm_orders.py` (placement).

1. **Field audit first.** For each axis (What, When, How, How much, With what, Exit), check which fields the ledger v2 rows and the
   backfill carry: price at decision, book top and depth, time to start, line move, fee, settlement. Write the result as a table
   in a new `12_EXPLORATORY/research_desk/FIELD_AUDIT.md`. An axis that lacks its fields is reported as missing, never faked.
2. **Thesis registry.** A new `src/prediction_market_bot/research_desk/theses.py`: a `Thesis` dataclass with id, source, axis, locus,
   mechanism, arm, baseline policy, candidate policies, measure, consequence, zone and status.
   It loads from a new `12_EXPLORATORY/research_desk/theses.toml`. A test fails if any DESK row in II.10 has no entry, or if an entry has no mechanism or no
   baseline.
3. **Paired replay harness.** A new `src/prediction_market_bot/research_desk/replay.py`:
   - a policy is a function (opportunity, book state) → order or none;
   - fills and costs come from the execution backfill: taker fills exact, resting fills as a sure / maybe range, reported both ways;
   - it returns the per-opportunity difference versus the baseline policy, with a game-clustered 95% interval and n;
   - rows in the frozen tests' populations (SEALS) are excluded, with a test that proves it.
4. **EXPLORE runner.** A new `scripts/desk_explore.py <thesis-id>` runs every candidate against the baseline and applies
   Benjamini-Hochberg at q = 0.10 across the round. It writes `12_EXPLORATORY/research_desk/rounds/<date>_<id>.json` and `.md`, every line
   labelled EXPLORATORY.
5. **First round, DESK-HOW (the number).** Baseline: taker at the touch. Candidates:
   - rest at the touch for 20, 60 and 300 s;
   - one tick inside for 60 s;
   - cross only when the edge after the spread is above zero.

   Report per family × arm: paired net per opportunity, interval, n and BH survivors. Run it on your machine where the backfill data is
   local, 60 minutes at most. Otherwise add a new box key `desk_explore_how_read` (read-only, MemoryMax 300M) and list it TO RUN.

Handoff: the field audit, the registry entries, the round's table (or TO RUN with the key), and what was not verified.
END OF BLOCK
```

## Needs your decision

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

