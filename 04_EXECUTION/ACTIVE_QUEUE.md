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

## ▶ NOW — WAVE 162 · SW-11 · four Sonnet blocks, 162.1-162.4 (operator 12-16 20:57 PT: "Set up the next wave - give me 4")

**Wave 161 close (12-17 ~06:30Z).** All five built.
- **Open PRs:**
  - #805 (161.1) and #807 (161.5): conflicts.
  - #803 (161.3) and #806 (161.4): guard failures.
  - 161.2: pushed, no PR yet (its engine acceptance needs the box stores).
  - #800: merged with main by 161.1.
- 162.1 lands all of it.
- **The finding that sets this wave (161.2 RESULT, report only, 8,688 held-out legs / 99 admissible games):**
  - Market-anchored draws price alt spreads, alt totals and team totals within noise of each leg's own market mid: log loss +0.004
    [-0.006, +0.013].
  - They are 0.05 log loss better than unanchored draws.
  - **But that was with a generic stand-in shape, not the engines.** So on liquid ladders, anchoring alone does the work.
  - The engines can earn their keep only where the market is thin: **props and same-game / multigame parlays**, which is exactly the pot of gold.
  - Neither was scored: no prop or combo quotes in that run.
- **Also from 161:**
  - The strike rule is settled (>= N, GG-2084).
  - 14 board families are registered, not logging.
  - Correlation corrections are versioned (w161_4_nba_a).
  - The producer + challenger v2 are built OFF.
  - DEMO_BOOK_PRICING was flipped on by the window (operator 20:57 PT, #808).

**Shape (window, written once; strategy and blocks audited together, one pass).**
1. **Land and run 161 on the box (162.1).** Built is not running: R1 moves only when the producer writes draws every evening.
2. **Prove the engine where it matters (162.2).** Props and parlays, anchored engine vs generic shape vs market. If the engine does not beat
   the generic shape there, the engine roadmap changes, and you hear it as a routing result, not buried.
3. **One pot-of-gold runner (162.3).** Three bespoke combo shadows become one runner on the shared board. This is the convergence the 12-15
   "recursive" warning asked for. It also attacks the memory gate: nba_combo_shadow peaks at 327 MB, the largest evening user.
4. **The proof path (162.4).** The engine delta becomes a real split in the tree (D5(b) "applied"). The anchored PREREG is finalized for you. The
   demo-book pricing population gets the PREREG your 12-09 ruling requires before it is judged.

**Pillars:** RUNNING R1 (162.1, 162.3) · DEPTH D5(b) / D6 (162.2, 162.4) · BREADTH B4 (162.3) · EXECUTION E1-E3 (162.4) · PROOF P3 (162.4).

**Pushback (window):**
- **No new engine depth this wave.** Until 162.2 shows where the engine beats a generic shape, deeper engines are a bet without a measure.
- **Installs stay the window's**, on green evenings. 162.3's runner is what makes the evenings green.

**Surface:**
- 162.3 adds one runner (paused). After the window's swap: net -1 live (nba_combo_shadow) and -2 paused entries (the NFL runners).
- combo_rfq_demo shares deploy/cron.nba_combo_shadow and writes box.json / tips.json. It stays unless the swap plan names what replaces it.
- 162.1, 162.2 and 162.4 add box_tasks keys only.

**Dependencies:**
- 162.1 merges #805 first (one pricer), then #803, #806, #807 and 161.2's PR.
- 162.2 and 162.3 branch from main once #805 and #803 are in. Until then they work from those branches read-only.
- 162.4 builds on #807 (161.5's drafts and delta split).

**Audited** (one combined strategy + tactics pass, as the operator asked, to save tokens): SEND WITH CHANGES, 7 must-fixes, all applied.
Three of them were window tactical misses, logged as W111: the box dependency, the paused NFL runners, no full night since the flip.
**Gate:** wave_preflight_check, one explained finding (acceptance.py is on 161.2's branch).
**Common rules:** `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W162.md`. W161's rules carry over unchanged; the file holds only ownership and three new lines.

### W162.1 — LAND WAVE 161 AND RUN IT ON THE BOX (engine acceptance, producer dry runs)

```
W162.1 - RUNNING R1 / PROOF (engine acceptance) - MODEL: Sonnet - ~3 h
PURPOSE: Wave 161 is built and not merged.
- #805 (161.1) and #807 (161.5) conflict with main; #803 (161.3) and #806 (161.4) fail the guard; 161.2
  (session/20261217T013425Z-w161-2-anchor) has no PR.
- 161.2's acceptance ran on a generic stand-in because the engine feature stores live on the box.
Land all five, then run what only the box can run: the engine acceptance, and the producer dry runs that unlock the evening install.

READ FIRST: COMMON_RULES_W162, the five 161 handoffs (11_MEMORY_HANDOFF/SESSION_HANDOFF_20261217*_W161_*.md), 12_EXPLORATORY/board_anchor/RESULT_W161_2.md
(the acceptance command), scripts/box_tasks.py (argument-free allowlist; heavy keys run under systemd-run MemoryMax, like pooled_1_counts_read).
1. Merge order:
   - #805, then #803, #806, #807, then open 161.2's PR and land it.
   - Always merge main INTO each branch; never force-push.
   - Read each guard failure, fix the cause, and run the full suite before each push.
   - The window merges each PR when it is green; post in the PR when it is ready.
2. Box keys:
   - One allowlist key per run, argument-free: `board_anchor_accept_nba` and `board_anchor_accept_nfl` (161.2's 12_EXPLORATORY/board_anchor/acceptance.py, on its branch, on the
     engine draws: NBA v4_pam BoardDrawsCache, NFL nfl_game_draws, with the w161_4_nba_a correction as a second column for NBA).
   - Plus 161.3's five keys if #803 did not add them.
   - Memory caps are measured, not guessed: 161.2's own run peaked at 466 MB because it caches archive days, so cap the cache.
3. Run them as BOX_TASKS requests, one per push, outside 16Z-04Z, waiting for each result:
   - NBA dry run, NHL dry run, NFL dry run, the scratch run, the scratch challenger;
   - then NBA acceptance, then NFL acceptance.
4. Write RESULT_W162_1.md in 12_EXPLORATORY/board_anchor/ (report only): the engine table beside 161.2's stand-in table (anchored engine vs
   anchored stand-in vs mid vs raw). The question it answers: does the engine's shape beat a generic shape on liquid ladders? Expect no.
   The answer routes, it does not stop anything.
5. Handoff: PRs merged, box numbers per sport (peak RSS, seconds, rows), and the exact install line for the window.
   If time runs short, this is the priority order:
   - PRs landed (#805 and #806 both edit board_draws_nba.py: merge #805 first, then main into #806);
   - the three dry runs;
   - NBA acceptance.
   The rest go to the window as TO RUN lines. acceptance.py needs a new column for the w161_4_nba_a correction.
STRETCH: NHL acceptance with real start times, if the NHL event store on the box carries them.
END OF BLOCK
```

### W162.2 — PROPS AND PARLAYS: WHERE THE ENGINE HAS TO EARN ITS KEEP (anchored engine vs generic shape vs market)

```
W162.2 - DEPTH D5(b) / PROOF - MODEL: Sonnet - ~3 h
PURPOSE: 161.2 showed that anchoring with a GENERIC shape already matches liquid ladders. The engines' value must therefore show on what the
market prices thinly: player props, and same-game / multigame parlays. Those are the pot of gold, and they have never been scored.
Score them, admissible only, so the next engine wave is aimed by a measure, not by hope.

READ FIRST: COMMON_RULES_W162, RESULT_W161_2.md, board_draws/anchor.py + quotes.py + price.py (161.2), quant/props_candles.py (fetch_candles,
quote_at: public Kalshi candles, $0), the archive series on the box (KXNBAPTS, KXNHLGOAL, KXNFLPASSYDS in RUNTIME_REGISTRY; KXMVE combos in
market_type_registry), nba_engine/board_draws_nba.py, 161.4's correction w161_4_nba_a (12_EXPLORATORY/joint_structure/), RESULT_W160_2A.md.
1. Coverage first: games before 2026-11-06T01:03Z with quotes at tip - 1 h for:
   (a) player props (KXNBAPTS / REB / AST / 3PT; NFL yards props);
   (b) combo / parlay markets (KXMVE*: same-game and multigame).
   Sources: the PRICE_ARCHIVE copy on the box (a read-only BOX_TASKS count key) and historical candles. Count per family before scoring anything.
   Rows after 2026-11-06T01:03Z (COMBO_SHADOW, PRICE_ARCHIVE) may be counted for the forward plan, NEVER scored against settlement.
   The engine draws for games before the floor live on the box, so scoring runs there through a new key, props_parlays_score_read (no arguments,
   MemoryMax). It runs only once #805, #806 and 161.2 are on main. If they are not there by hour 2, ship the scorer tested on fixtures, and the window runs the key.
2. Props: anchor each game on its main lines only, then score the held-out prop ladders. Four columns, all anchored the same way: engine
   (v4_pam), engine + w161_4_nba_a, the generic stand-in, and the prop's own mid. Use log loss and Brier, game-clustered 90% intervals.
3. Parlays: for every combo with a quote, compare the anchored joint p (engine, engine + correction, stand-in) with the combo's mid.
   - The question is whether the engine's correlations price the parlay closer to settlement than the stand-in's independence or the market.
   - Also report lift (joint / product of marginals): realised vs each model.
4. RESULT_W162_2.md (report only), with "what this means for the engine roadmap" in one paragraph of routing language:
   - which families the engine shape earns;
   - which ones the stand-in suffices for;
   - which ones are untestable for lack of quotes.
   If coverage is too thin to score, say so and give the forward plan: which series to start capturing, and the n per family per week.
5. Handoff with the numbers and the coverage table.
STRETCH: the same for NHL goal-scorer props (KXNHLGOAL), if the coverage holds.
END OF BLOCK
```

### W162.3 — ONE POT-OF-GOLD RUNNER ON THE SHARED BOARD (three combo shadows -> one; frees the evening memory)

```
W162.3 - BREADTH B4 / RUNNING R1 / DEPTH D6 - MODEL: Sonnet - ~3 h
PURPOSE: the pot of gold is priced by three bespoke runners, each with its own pricer path:
- scripts/nba_combo_shadow.py (hourly, up to 327 MB, the largest evening memory user);
- scripts/nfl_combo_shadow.py;
- scripts/nfl_multigame_combo_shadow.py.
The shared board now exists: producer store (161.3), anchor (161.2), one pricer price_combo (161.1). Build ONE pot-of-gold runner on it, prove it
decides what the old ones decide where they overlap, and measure the memory it frees. The window swaps on a green evening. This is the
convergence, so it is never rebuilt again.

BASE: work from a read-only local merge of #805, #803, 161.2 and #807 until 162.1 lands them. Only one block edits challenger.py at a time:
do not touch it while 162.1 is fixing #803. run_pot_of_gold takes the shape as a parameter (engine | standin) and logs both p's, so 162.2's
answer re-routes it without a rebuild.
READ FIRST: COMMON_RULES_W162, the three runners and their RUNTIME_REGISTRY entries, board_draws/challenger.py (ledger v2, board mode),
store.py, price.py (price_combo, weights), anchor.py, legs.parse_combo, PREREG_DRAFT_POT_OF_GOLD_NFL_POOLED, H-COMBO-POOLED-1 in
HYPOTHESIS_DOCTRINE, kalshi_fees.json.
1. New scripts/run_pot_of_gold.py: for each open combo market of the slate (KXMVE same-game and multigame, every in-season sport):
   - read the draws from the store and anchor them on the game's main lines;
   - price_combo with weights, with the correction id passed through;
   - pot-of-gold arm row: anchored joint p vs the combo ask, fee from kalshi_fees.json, entry rule p > ask + fee + cost (from the router's arm
     config, not new constants).
   Rows go into ledger v2 with row_source "combo". orders false, Kelly 0.
2. Parity on fixtures for all three. Only nba_combo_shadow is live; the two NFL runners are paused and have no ledger. Every difference is
   explained (anchoring, the correction, one pricer); no silent drift. The live parity is the one-evening overlap, which the window reads from
   decision columns only, never a settlement column.
3. Memory: peak RSS of the new runner on one evening's slate (fixture), against the old three (their registry numbers).
   - Register the runner paused, with the proposed schedule.
   - Swap plan: install new, then a one-evening overlap, then retire the old three.
4. The pooled PREREG question: does H-COMBO-POOLED-1's population change under the new runner? If it does, write a DRAFT amendment for the
   window (frozen tests are never edited by a block).
5. Handoff: parity table, memory before and after, the swap line for the window.
STRETCH: cross-sport multigame (NBA x NHL same night) if any open combo mixes sports.
END OF BLOCK
```

### W162.4 — THE PROOF PATH: ENGINE DELTA AS A TREE SPLIT, THE ANCHORED PREREG FINAL, AND THE DEMO-BOOK EXECUTION PREREG

```
W162.4 - DEPTH D5(b) applied / EXECUTION E1-E3 / PROOF P3 - MODEL: Sonnet - ~3 h
PURPOSE: three proof gaps.
(1) The engine delta (raw engine p - devigged market p) is a measured number (161.5) but not a split the tree can route on. Until it is, depth
    is not "applied" (DOCTRINE §1).
(2) The anchored-comparison PREREG is a draft. It must be final for Earl's approval at wave close, so the first anchored rows the window
    installs are pre-registered.
(3) DEMO_BOOK_PRICING went ON 12-17 (#808). Its orders are a new population, and per the 12-09 ruling they need their own PREREG before
    they are judged. Fills must be measurable against the book they met (E1-E3).

READ FIRST: COMMON_RULES_W162, 12_EXPLORATORY/anchored_delta/ (RESULT_W161_5.md, delta_split.py, PREREG_DRAFT_ANCHORED_COMPARISON_1.md,
PREREG_DRAFT_BOARD_FAMILIES_1.md), decision_trees/router.py (Situation, route, route_dual), decision_trees/leaf_map.py, HYPOTHESIS_DOCTRINE I.6
(B-198), 12_EXPLORATORY/demo_pricing/DECISION_DEMO_PRICING.md, edge_location/exec_fills/PREREG.md + LOOK_3.md, scripts/e1_restated_read.py.
1. The engine delta as a candidate split:
   - Situation carries engine_delta (optional, None = today).
   - leaf_map can split a leaf on delta bins defined in a frozen config.
   - route() output is unchanged when the config is empty (golden test).
   - route_dual records the delta and the leaf it would take. Default OFF.
   - The new engine_delta / delta_leaf keys appear in record() only when engine_delta is not None. The golden test covers route() AND
     record() over the frozen leaf map (record() feeds the challenger ledger).
2. Finalize the anchored PREREG:
   - Merge 161.5's two drafts into ONE (router on anchored p + the delta split vs router on serving p, plus the board families), pooled at
     split level per B-198: sequential boundary, power, decision date from the delta-split sds.
   - Each bin's arm is fixed from rows before the floor, or the contrast is declared arm-free. No arm is set from a forward look (161.5's
     "fixed at freeze from the first look" is not a pre-registration).
   - Status: FINAL DRAFT for Earl. The window brings it at wave close.
3. Demo-book execution PREREG DRAFT (new population: book_at_submit.book_source = demo):
   - E1: fills per order vs the book met.
   - E2: net per fill after the fee charged.
   - E3: win rate on fills vs non-fills.
   - Pooled per arm family, sequential. Orders per week are projected from arm-order counts before the flip, labelled derived (no full night
     since the flip falls inside this block).
   - Separate from H-EXEC-4, which stays as is. The draft does not take rows after the flip out of H-EXEC-4.
4. One new read-only box key, `demo_book_funnel_read`: per night since the flip, orders, demo_book_empty, demo_book_read_failed, fills, taker share.
   Counts only, no outcome column (no peeking). Tested on fixtures; the window runs it after 04Z on 12-18.
5. HYPOTHESIS_DOCTRINE lines for both drafts, plus the handoff.
STRETCH: the delta split's power calendar per sport (the date each sport's first split can be judged at current volume).
END OF BLOCK
```

## Needs your decision
> **SW-11 12-17 (Wave 162):** nothing new to decide now. At wave close, two drafts for your approval: the FINAL anchored PREREG (162.4) and the
> demo-book execution PREREG (162.4).
> **RULED 12-16 20:57 PT ("Yes do it"): DEMO_BOOK_PRICING ON** (#808). Still open: ARCHIVE_READ_TOKEN (below).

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

