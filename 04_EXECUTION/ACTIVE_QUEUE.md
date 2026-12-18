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

## ▶ NOW — WAVE 164 · SW-11 · five Sonnet blocks, 164.1-164.5 (operator 12-18 13:50 PT: "send me 4"; 164.5 added 14:59 PT: "Proceed")

**Wave 163 close (12-18 ~22:30Z).**
- **Merged:** #816 (163.4 evening memory: 8 big jobs share one lock, deploy waits for room).
- **Fixed by the window and re-pushed:**
  - #815 (163.3): one redundant skip removed.
  - #818 (163.5): the skip ceiling raised 18 -> 21 for three tests that need the NHL event store.
- **Open:**
  - #819 (163.2) is report only.
  - #817 (163.1): its new runner measured **1,209 MB** in CI's memory test (cap 700) against a 1 GB box. It does not land until 164.1 fixes that.
- **prepush_check now separates "fails on main too"** (missing local dependencies, as on the terminals' Python 3.9) from real failures, so those
  no longer block a push.

**What 163 measured (report only, games before the floor):**
- **NFL props, 30 scoring games (Dec 2025):**
  - Engine shape at the market's own main-rung level beats the best generic family on receiving yards (-0.018 log loss) and receptions (-0.029).
  - It ties the market on all four stats.
  - Most of 162.2's "room" was the shape family: a zero-inflated lognormal closes ~85% of the normal's gap.
  - **First place the engine's shape earns anything.** Caveat: one season's weeks 13-17, a 30-game sample. That is why 164.3 exists.
- **NHL:** inputs built (163.5). Local dry run: 11 of 11 games, 155 MB, 9 s. The box dry run is tonight.
- **Demo execution:** crossing is built OFF (163.3). Derived from night 1: about 35 fills a week across all arms against 310 per arm family. Demo cannot
  reach n this season. Your decision, below.

**Shape (window).**
- The pricing that works (engine shape, market level) has to become the board's pricing core for props (164.2).
- Its evidence has to grow past 30 games without a terminal waiting hours: long pulls move to the box (164.3).
- The pot-of-gold runner has to fit the box (164.1).
- NHL props get the same test NFL just passed (164.4).

**Pillars:** DEPTH D5(b) / D6 (164.2, 164.4) · BREADTH B4 / RUNNING R1 (164.1) · PROOF (164.3).

**Pushback (window):** no new pot-of-gold PREREG until 164.1 reports how often demo answers RFQs. No NBA engine-depth work until tonight's
box run (props_parlays_score_read) gives the NBA engine column.

**Surface:** 164.3 adds one box key (read-only collector, MemoryMax). Nothing else.

**Dependencies:**
- 164.4 copies 163.2's collector (#819 branch: 12_EXPLORATORY/nfl_props_shape/collect.py) into its own folder.
- 164.2 and 164.4 do not share files: 164.4 computes its "engine at market level" column in its own folder, like 163.2 did.

**Gate:** wave_preflight_check: three findings, all explained. run_pot_of_gold.py is on #817, collect.py is on #819, and the box keys are new. **Rules:** `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W164.md`. Delivery is **Hard Rule 17**.
Every external data pull carries a cap: 60 minutes of collection, then score what exists. Anything longer is a box key.

### W164.1 — THE POT-OF-GOLD RUNNER FITS THE BOX (1,209 MB -> measured under the cap), AND HOW OFTEN DEMO ANSWERS AN RFQ

```
W164.1 - BREADTH B4 / RUNNING R1 - MODEL: Sonnet - ~3 h
PURPOSE: 163.1 built one pot-of-gold runner (#817). Its handoff says 105 MB on a fixture, but CI's
test_memory_new_runner_vs_old_nba_runner_import_and_slate measured 1,209 MB (cap 700) on a 1 GB box. It cannot be installed, and #817
cannot merge. Separately, the runner prices each combo against a demo RFQ answer, and nobody has measured how often demo answers. If it rarely
does, the pot of gold needs another price source. Fix the memory, measure the answer rate, land #817.

READ FIRST: COMMON_RULES_W164, PR #817 (branch session/20261218T181928Z-w163-1-pot-of-gold-runner), its handoff, tests/test_w163_1_pot_of_gold.py
(the memory test at ~line 303), scripts/run_pot_of_gold.py, scripts/combo_rfq_demo.py + its RUNTIME_REGISTRY entry (cron 17 18 * * *),
exp_output/COMBO_RFQ_DEMO/ on the box.
1. Reproduce the 1,209 MB locally with the CI test's exact inputs, and find what allocates it (tracemalloc or a per-import RSS ladder).
   - The fixture claim (105 MB) and CI (1,209 MB) measure different things: say which is real for the box.
   - Fix the cause (lazy imports, streaming the slate, freeing draws per game), not the cap.
2. Classify PM_POT_OF_GOLD in running_inventory.py (switch, with its reason); that is the other CI failure on #817.
3. One new read-only box key, `pot_of_gold_rfq_answers_read`: from exp_output/COMBO_RFQ_DEMO since it was installed, per night, RFQs sent / answered /
   answer latency / answered price vs our price. Counts and prices only; no settlement column.
4. One new box key, `pot_of_gold_dry`: run_pot_of_gold.py --dry-run on tonight's NBA slate under systemd-run MemoryMax=300M. Peak RSS on the run line.
   The window runs it after merge, outside 16Z-04Z.
5. #817 green on prepush_check, one push; the window merges. Handoff:
   - the memory cause and fix (before / after);
   - the swap line;
   - the RFQ answer-rate table, if the window ran the key, else the TO RUN line.
STRETCH: if the answer rate is low, list the other price sources a combo has (last trade, our own RFQ at a better price, the legs' product),
with how many combos each covers. Count only; no build.
END OF BLOCK
```

### W164.2 — THE PROPS PRICING CORE: ANCHOR THE ENGINE ON THE PLAYER'S OWN MAIN RUNG (engine shape, market level)

```
W164.2 - DEPTH D5(b) applied / D6 - MODEL: Sonnet - ~3 h
PURPOSE: 163.2 measured what works on NFL props. The engine's player draws, tilted so each player's main rung equals its market mid ("engine_rung"),
tie the market and beat the best generic shape on receiving yards and receptions. Today that tilt exists only in an exploratory script.
board_draws/anchor.py anchors on GAME lines only. Make player-rung anchoring part of the board's pricing core, so every prop ladder and every
parlay with a player leg is priced as engine shape at market level, from one joint draw set.

READ FIRST: COMMON_RULES_W164 (§ interfaces), board_draws/anchor.py + quotes.py + price.py + contract.py (players keyed by (side, player, stat)),
12_EXPLORATORY/nfl_props_shape/ on #819's branch (engine.py, score.py: how engine_rung was tilted), RESULT_W163_2.md, RESULT_W162_2.md,
board_draws/challenger.py (ledger v2; anchor_fn), legs.py (player-prop parsing).
1. anchor(g, quotes, ..., player_rungs=True):
   - after the game tilt, add one smooth statistic per quoted player stat (the player's stat itself), and solve the same convex dual so each
     player's main rung lands inside its bid / ask band;
   - main rung = the tightest two-sided band on that ladder;
   - ESS floor, fallback and residuals exactly as today; players with no quote are untouched.
   - player_rungs=False is byte-identical to today (golden).
2. Joint consistency: a parlay with player legs prices from the same weights. A test shows a same-player 2-leg combo's p moves with the tilt
   and stays inside [max(0, pA+pB-1), min(pA, pB)].
3. Replay check (report only), reusing 163.2's admissible cached data from #819's branch: the new anchor reproduces 163.2's engine_rung
   columns on RECYDS / REC to 1e-6 (same draws, same rungs). That proves the core equals what was measured.
4. Challenger: board-mode prop rows use anchor(..., player_rungs=True) when the anchor_fn is configured that way. Default OFF, ledger v2 fields
   unchanged (anchor_on lists the player rungs).
5. Handoff: the interface, the replay match, and ESS stats on the replay (how much the player tilt costs).
STRETCH: the same replay on NBA props, if tonight's box run (props_parlays_score_read) has written its engine draws where you can read them.
Otherwise a TO RUN line.
END OF BLOCK
```

### W164.3 — LONG PULLS RUN ON THE BOX, NOT IN A TERMINAL: GROW THE NFL PROPS SAMPLE FROM 30 GAMES TO THE SEASON

```
W164.3 - PROOF - MODEL: Sonnet - ~2.5 h (the long pull runs on the box overnight, not in this session)
PURPOSE: 163.2's result rests on 30 scoring games (Dec 2025) because pulling 288 games one candle call at a time takes ~4 h. A terminal must never wait on that again.
Also, 163.2 found a defect: quant/props_candles' batch endpoint answers EMPTY for markets settled before Kalshi's historical cutoff (2026-10-21),
indistinguishable from "no quote". 162.2's NFL coverage (35-40%) is probably understated by it. Fix the defect at its source, move the
collection to a box key that runs overnight and resumes, and re-score 163.2 on the full sample the next day.

READ FIRST: COMMON_RULES_W164, quant/props_candles.py (fetch_candles, quote_at), #819's branch 12_EXPLORATORY/nfl_props_shape/collect.py
(the per-ticker historical fallback, sharding, resume) + score.py + RESULT_W163_2.md, scripts/box_tasks.py (argument-free keys, MemoryMax),
the box's Kalshi rate limits (429 handling already in collect.py).
1. props_candles: when the batch call returns empty for a market settled before the historical cutoff, fall back to the historical endpoint
   per ticker. A test with a recorded response for each case (pre-cutoff empty batch, post-cutoff normal). Grep every caller (GG-072); list them.
2. A new collector in 12_EXPLORATORY/props_collect/ (copied from 163.2's, not imported across folders). Generalized to NFL / NBA / NHL prop series,
   resumable, sharded, rate-limited, writing only inside its own fenced out/ folder.
   Box key `props_collect_nfl_2025` (MemoryMax 250M, nice -n 10, its own lock), runnable outside 16Z-04Z in chunks of <= 60 min that resume.
   The window runs it nightly until done.
3. Re-score: a score command that reads the box's collected cache and reruns 163.2's score.py logic. Selection on 2025 weeks 1-9 (restore
   SEL_WEEK_MAX = 9), scoring on the rest before the floor. Its key is `props_score_nfl` (read-only). The window runs it once collection reports done.
4. Coverage correction: recount 162.2's NFL coverage with the fixed fetch, counts only, and file the GG that 163.2 named (with the evidence).
5. Handoff: the defect fix + callers, both keys, expected nights to finish (calls x rate), and the window's run order.
STRETCH: the same keys for NBA (2025-26 regular season before the floor), so tonight's NBA engine numbers get a bigger sample too.
END OF BLOCK
```

### W164.4 — NHL PROPS: THE TEST NFL JUST PASSED (engine shape at market level vs the best generic vs the market)

```
W164.4 - DEPTH D5(b) - MODEL: Sonnet - ~3 h (collection capped at 60 minutes)
PURPOSE: 163.5 put NHL engine inputs on the box and in the repo (frozen fit, upcoming-game row, Muse goalie PIT). 163.2 showed the scoring that
tells whether an engine's shape earns its keep: engine draws tilted to the market's main rung vs the best generic family vs the mid, paired,
game-clustered. Run that test on NHL player props (anytime goal, points, shots on goal) before the floor. It decides whether NHL props are priced
by engine shape or a generic one.

READ FIRST: COMMON_RULES_W164, RESULT_W163_2.md + #819's 12_EXPLORATORY/nfl_props_shape/ (collect.py with the historical fallback, shape.py,
engine.py, score.py: copy what you need into 12_EXPLORATORY/nhl_props_shape/, do not import across folders), RESULT_W162_2.md §3,
nhl_engine/board_draws_v1.py (emit_game_draws; skater layer), 163.5's frozen fit + loader (#818), Kalshi NHL prop series
(KXNHLGOAL and any points / shots series: list what exists before collecting).
1. Series inventory: which NHL player-prop series exist before the floor, and their ladders. Count before collecting.
2. Collect with a HARD CAP of 60 minutes (the 163.2 collector, NHL series, historical fallback), most recent pre-floor games first. Score what
   exists; the rest goes to 164.3's box collector as a TO RUN line.
3. Columns, as in 163.2: mid; generic (Poisson / NB for counts, Bernoulli base rate for anytime goal) at the main-rung level; engine (163.5
   inputs + skater layer, anchored on the game's main lines); engine_rung (engine tilted to the main rung).
   Log loss and Brier, paired, game-clustered 90% intervals, selection / scoring split by date.
4. RESULT_W164_4.md: per stat, which shape earns, in routing words. Engine inputs used at each game's as_of (goalie snapshot date stated).
5. Handoff.
STRETCH: NHL same-game player x team-total correlation (skater points x team goals), realised vs engine draws, for the pot of gold.
END OF BLOCK
```

### W164.5 — EXECUTION BACKFILL: COST-AWARE NET FOR EVERY ARM FROM HISTORY, WITH DEMO AS THE CALIBRATION CHECK

```
W164.5 - EXECUTION E1-E3 (backfilled, labelled) / PROOF - MODEL: Sonnet - ~3 h
PURPOSE: demo cannot produce execution evidence at the n the tests need this season (~35 fills / week vs 310 per arm family, 163.3). Operator
12-18 14:59 PT: backfill it against history. Taker fills can be backfilled almost exactly: if the archived book had size at the ask when the order
would have fired, it fills at that ask plus the fee. Resting fills come out as a range: sure fill when a later trade went through the limit, maybe
when it only touched. Adverse selection on resting orders is understated by construction. Labelled a backfill, never live execution evidence (GG-527).
Demo's real fills become the calibration check: backfill prediction vs what actually happened on the same orders, same nights. Post-Nov 6 games are
used; only the frozen tests' own populations are sealed until their looks (step 3).

READ FIRST: COMMON_RULES_W164, scripts/archive_market_prices.py (top-of-book rows; depth is SAMPLED per family, not continuous),
scripts/archive_dense_capture.py (forward trade prints from /markets/trades, depth samples), scripts/demo_fill_counterparty_read.py
(at_or_through: the trade-through rule already written), c5_execution/arm_orders.py (book_at_submit on every order row),
c5_execution/demo_fill_policy.py, 12_EXPLORATORY/demo_pricing/PREREG_DRAFT_DEMO_BOOK_EXEC_1.md + 163.3's crossing rule,
edge_location/exec_fills/PREREG.md (what E1-E3 mean here), quant/kalshi_fees.json.
1. New 12_EXPLORATORY/exec_backfill/backfill.py, a pure function: (decision: ticker, side, limit, arm, ts, lifetime) + archived book rows + trade prints
   -> {taker_fill: yes / no / unknown_depth, taker_price, resting: sure / maybe / no, resting_price, fee}.
   - Taker = size at the far touch at ts (book row within N s, N justified); "unknown_depth" when no depth sample is near.
   - Resting = at_or_through over [ts, ts + lifetime].
   - Unit tests on hand-built books and tapes.
2. Calibration (costs only, no outcomes): every real demo arm order since 11-06 (order logs + book_at_submit) through the backfill against
   the PRODUCTION archive and tape. Compare the predicted fill (taker / resting) with what demo actually did, per arm family.
   - Report agreement, and the direction of the miss: does the backfill over-fill resting orders, as expected?
   - One read-only box key, `exec_backfill_calibrate_read`: counts and prices only, MemoryMax.
3. Net, backfilled, on EVERY game, Nov 6 onward included. Only the frozen tests' own populations are held back (operator 12-18 15:01 PT: "we
   need a route for games after Nov 6").
   - Build the held-back list from HYPOTHESIS_DOCTRINE: rows COLLECTING / FROZEN with a forward start date, each as (arm, family / leaf, start).
     Today that includes H-POOLED-1 (MODEL_FADE x NFL_SPREAD / NBA_SPREAD / NHL_PUCK_LINE from 12-14), H-EXEC-4 (demo fills from 11-20) and the
     router-v2 / LEAF-MAP-FWD arms from 11-06. Verify each one; do not trust this list.
   - Everything outside that list gets backfilled net after costs, per arm / family / leaf, game-clustered, in two columns: taker-only and
     taker + sure-resting. These are the post-Nov 6 routes.
   - Held-back populations are computed BLIND and sealed: written only to the box under exp_output/sealed/, never printed, never committed, sha256 in
     the handoff. The window opens each one at its test's scheduled look.
   - Replay the router's arm decisions as frozen today: route() on the shadow rows.
   - One read-only box key, `exec_backfill_net_read`.
4. RESULT_W164_5.md (report only): calibration table, backfilled net table, and in routing words which arms survive costs as takers.
   PREREG DRAFT: a pooled execution test on backfilled costs, calibrated monthly against demo (B-198 pooled at split level), for Earl.
5. Handoff: both keys (the window runs them after merge, outside 16Z-04Z), and the calibration answer.
STRETCH: depth coverage. The share of decisions with a depth sample within N s, per family. If it is low, the one-line archiver change
(--depth-sample-per-family) that would raise it, with its request-volume cost. Proposal only.
END OF BLOCK
```

## Needs your decision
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

