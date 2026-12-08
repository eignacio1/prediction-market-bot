# Active queue — the only prompt file to read

> **SW-11. Wave 152 out 12-07 ~21:45 PT: four blocks, 152.1-152.4, below (151 closed; 151.1 #755 held for the window to merge after Look 2). Look 2 Tue 12-08 10:10Z, earned-leaf flip 10:50Z. Memory NOT green. Muse running on the new table since 05:00Z; reply text in "Needs your decision" and in chat.**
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

## ▶ NOW — WAVE 152 · SW-11 · four Sonnet blocks, 152.1-152.4 (operator 12-07 21:08 PT: "151 is done ... set up 152 -- give me 4 blocks (substantive blocks)")

**Wave 151 close (verified against GitHub 12-08 ~05:20Z):** 151.2 #753, 151.3 #751, 151.4 #752 (+#756 docs), 151.5 #754 all MERGED, each with a
handoff on main. **151.1 #755 is OPEN by design**: CI green, marked READY FOR WINDOW MERGE AFTER LOOK 2; the window merges it after Look 2 is
recorded (~10:30Z). What 151 found: the NHL runner's evening peak is 331 -> 194 MB on a box-sized fixture (cause: the router's NHL filter state
read whole parquet files through pandas); live_v2 unchanged at 133 MB; both hit a pandas + pyarrow import floor of ~73 MB. 13 of 34 open tests
can decide this season (NFL 5/12, NBA 7/14, NHL 1/2, MLB 0/2). Muse shot zones split: pooled routed +4.1c [-0.4, +8.3] on 199 held-out
2025-26 games (detectable 5.5c): a lead, not a result. PAM inside the engine: no change at n 397 (EXP-NBAPAMENG-001 closed, parked for R&D).

**Pillars: 3 + 1 plumbing.** 152.1 PLUMBING (memory, round 2: under the pandas floor) · 152.2 PROOF (does the earned leaf's exact rule
hold on a season it has never seen?) · 152.3 DEPTH, the rule-25 connector (NHL game-level xG into the NHL trees, 2025-26) · 152.4 EXECUTION
(the earned leaf's taker fills get their own row in every reader before they pollute E1-E3: GG-2064, GG-2061).

**Pushback (window).**
- **I corrected myself to you tonight.** "Favourites are underpriced" is already closed (H-EDGE-5 NOT SUPPORTED; H-ROUTER-3 "ride every
  favourite" -2.6c/row). The leaf's key is v1's: the YES mid fell >= 0.5c (`quant/retro_route.py` move_bin). In 114 of its 116 rows NO was
  the favourite, so there "YES fell" means the favourite firmed. The direction-signed version is its own frozen forward test (LEAF-KEY-FAV-FWD).
  152.2 tests the exact v1 rule on a season the leaf never saw: the cheapest way to learn whether +7.5c is real, and it reads no frozen row.
- **The audit changed two blocks.** An NFL Muse connector was dropped: officiating -> totals is already a closed test (EXP-NFLSPLITS-001,
  11-24), and NFL priced history no frozen test owns is too thin. In its place, 152.4 fixes the readers that would pool the earned leaf's
  crossing taker fills into RIDE NFL cells from the 10:50Z flip on.
- **Audited** (independent read-only auditor, 12-07 ~21:40 PT): READY WITH FIXES; all 4 must-fixes applied (152.2's rule is v1's "YES mid
  down", imported from retro_route, not "favourite firmed"; the officiating connector dropped as a closed test; L01's KXNFLTOTAL rows
  protected from 10-27; 152.1 precomputes nhl_filters_for_row's output, since the function itself imports pandas). It also flagged that the
  NHL refresh cron is marked "paused" in the registry but logged as installed: 152.1 confirms which before relying on it.
- **What the evidence closed or ruled out, so this wave doesn't repeat it:** "back the books when Kalshi differs" (H-ARMS-BOOKS-NHL, -5.5c),
  "far-from-start drift" (H-EDGE-2), "news latency" (H-EDGE-3). MLB depth is out: the priced 2026 corpus is postseason only (25 games), so
  nothing there has power (W118.1).
- **No forward test** (B-198 is yours). 152.4 touches Look 2's closure files, so like 152.1 its PR is held and the window merges it after the
  Look 2 read; all of its work can be done now.
- **The memory read:** 151.1 cut the NHL peak 41% and hit a floor: importing pandas + pyarrow costs ~73 MB before any work. 152.1 removes
  pandas from the two evening hot paths (precomputed state, persisted frozen fit). If that isn't enough, the next option is fewer
  concurrent processes, not smaller ones.

**Surface:** 0 new crons, services, installs or switches. **Dependencies:** none between blocks. 152.1 and 152.4 end at "PR green, READY FOR
WINDOW MERGE AFTER LOOK 2"; the window merges #755, then 152.1, then 152.4. **Common rules:** `04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W152.md`.

### W152.1 — MEMORY ROUND 2: TAKE PANDAS OFF THE EVENING HOT PATHS (NHL runner filter state, NBA live_v2)

```
W152.1 - PLUMBING (the memory gate: every evening hourly minimum >= 250 MB, >= 280 MB for the logging keys; it gates +8 B1H cells,
nhl_inplay_install and the B-141 switch-ons) - MODEL: Sonnet
PURPOSE: 151.1 found the causes and a floor: importing pandas + pyarrow is ~73 MB before any work. Get both evening processes under it.

READ FIRST: 04_EXECUTION/WAVE_BLOCKS/COMMON_RULES_W152.md. Then PR #755 (W151.1, open, held for the window: its description has the
measured phases) and 11_MEMORY_HANDOFF/SESSION_HANDOFF_20261208_W151_1.md, src/prediction_market_bot/decision_trees/filter_supply.py
(_nhl_state), scripts/run_nhl_shadow_staked.py, nba_engine/live_v2.py (load_history +35 MB, fit_frozen +17 MB, pandas floor 71 MB).
Base your PR on #755's branch (session/20261208T013305Z-w151-1-mem-peaks), not main; after the window merges #755, retarget to main and
rebase. Do not edit #755.
MERGE IS HELD, as for 151.1: the NHL runner writes rows Look 2 reads. You end at "PR green, proof attached, READY FOR WINDOW MERGE
AFTER LOOK 2"; the window merges #755 and then yours.

1. NHL filters without pandas at run time. nhl_filters_for_row itself imports pandas (filter_supply.py ~line 235: pd.Timestamp, rank,
   asof), and factors_w112's state builders are pandas, so precomputing _nhl_state alone is not enough. Precompute the per-game OUTPUT of
   nhl_filters_for_row (the twelve leaves plus its `look` dict) for every game in the store, as a compact file (< 15 MB loaded), inside the
   EXISTING daily step scripts/run_nhl_event_store_refresh.py (RUNTIME_REGISTRY key "cron|29 13 * * *|..."; no new cron or service). The
   registry says status "paused" but DECISION_LOG (~line 3590) says it was installed 11-18: confirm it is actually live with the light box
   tasks (deploy_truth_read / the cron readback the registry names) and say which. If it is not live, the precomputed file is never built:
   write that as a finding, keep the fallback, and stop there. nhl_filters_for_row reads the precomputed row when its source stamp
   matches and falls back to today's path otherwise (logged, counted). On the precomputed path the runner imports neither pandas nor pyarrow
   (test under `python -X importtime`). Measure the refresh step's own peak before -> after (it is ~270 MB today).
1b. Overlap: run_nhl_shadow_staked's T1 / T2 cron lines have no lock (T3 has flock; RUNTIME_REGISTRY ~lines 79, 619, 890) and on 12-07
   20Z two instances ran at once (179 + 132 MB). Add an in-process single-instance lock (fcntl on a lock file; a second instance exits 0 and
   logs one counted line). No crontab or deploy/cron.* edit.
2. SECONDARY (only if 1 and 1b are done and green): live_v2: persist what fit_frozen computes (Hard Rule 4: a frozen model should be loaded, not fitted at run time) at the point the
   frozen artifact is produced, and stream load_history to the columns and window live_v2 reads. Remove pandas from its hot path if the
   math allows; if it can't, say exactly which call needs it.
3. Equality gates (write the tests): NHL order replay byte-identical (the 151.1 replay); live_v2 output rows identical on a fixture; the
   precomputed state equals the computed state field for field on the box-sized fixture (tests/fixtures/mem_w151_1/).
4. Measure peak RSS per phase on the box-sized fixture, before -> after, both processes. Targets: NHL runner <= 60 MB, live_v2 <= 90 MB.
   If a target is missed, say why in one line.
5. Handoff: before -> after table, the import list proof, "TO RUN: mem_sample_read after one evening slate (window)". Not verified:
   box evening minima.
END OF BLOCK
```

### W152.2 — DOES THE EARNED LEAF REPLICATE? ITS EXACT v1 RULE ON A SEASON IT HAS NEVER SEEN

```
W152.2 - PROOF (P2/P3: the one earned leaf, L|NFL|NFL_SPREAD|T3|4|down, RIDE, +7.5c on 39 games, tested on independent data) - MODEL: Sonnet
PURPOSE: the stress read (12_EXPLORATORY/earned_leaf/STRESS_W148_4.md) shows +7.5c [+4.5, +10.5] on 39 games, 116 rows, 114 of them NO-side:
a favourite priced ~88c winning 96.6%. The same leaf's pre-freeze rows made +3.2c [-2.8, +8.3] on 68 games. Generic favourite-riding is
closed (H-EDGE-5, H-ROUTER-3). Test the leaf's exact rule on data it never saw.

READ FIRST: COMMON_RULES_W152.md (rule 3: no NFL row from 2026-11-12 on; the earned-leaf qualification / decay watch, LEAF-MAP-FWD and
LEAF-KEY-FAV-FWD forward rows are untouchable). The rule is v1's leaf key, in src/prediction_market_bot/quant/retro_route.py: leaf_key =
(sport, market_type, band, fav-price bin, move_bin); move_bin "down" = the YES mid fell >= FLAT_BAND (0.005) since the ticker's previous
row; arm RIDE; cost via side_net. IMPORT leaf_key, fav_price, move_bin, side_net; do not re-implement. "down" is not "the favourite firmed":
it is the same only when NO is favoured (114 of 116 rows here). The direction-signed key is LEAF-KEY-FAV-FWD (HYPOTHESIS_DOCTRINE ~line 248,
FROZEN forward); its pre-11-12 look-back is 12_EXPLORATORY/leaf_key_fav/LOOKBACK_2026-12-05.md. Read it; do not redo it.
Then scripts/earned_leaf_stress_read.py (how the look's rows are streamed and cut), 12_EXPLORATORY/edge_location/h5_flb/ and
12_EXPLORATORY/nfl_engine/market_tests/results.md (~lines 40-44: KXNFLGAME 2025 has 1-minute candle sets for ~185 games;
KXNFLSPREAD history has NEVER been fetched, so step 1 is a real unknown), 12_EXPLORATORY/nba_pam_mass_tier/w89_join.py (~line 88:
1-minute candle fetch you can reuse).

1. Data first (W32): what Kalshi's free public history returns for NFL spread series in the 2025 season (and 2024), at what candle
   granularity (prefer 1-minute), and how many games survive the leaf's filters (band T3 timing as the bot defines it, fav-price bin 4,
   move "down"). Cache under 12_EXPLORATORY/earned_leaf/replication/.
2. Replication on 2025 (and 2024) NFL spreads: the exact v1 rule, RIDE at the ask (or the closest proxy the candles allow: say which and
   which way it biases), held to settlement, net after the taker fee, game-clustered. Report n, net, 90% interval, win rate vs price paid,
   the detectable |net| at that n (rule 4), and the same rows WITHOUT the move condition (the bin-4 favourite baseline), so the move
   condition's own contribution shows.
3. Transfer, description only, power beside every number: the same v1 rule on NBA and NHL 2025-26 game markets that have candles. Report
   YES-favoured and NO-favoured rows separately (there "down" means opposite things).
4. Write 12_EXPLORATORY/earned_leaf/replication/RESULT_W152_2.md and an exploratory HYPOTHESIS_DOCTRINE row (own id). If NFL spread
   history does not exist at usable granularity, the deliverable is the data table, the power you'd have, and what would make it testable.
5. Handoff: one sentence ("the rule made X on N independent games, detectable >= Y; the move condition added Z"), the baseline, the
   transfer table. Never "no edge". No forward PREREG (B-198 is Earl's).
END OF BLOCK
```

### W152.3 — CONNECTOR: MUSE NHL GAME-LEVEL xG INTO THE NHL TREES, SCORED ON 2025-26 (rule 25)

```
W152.3 - DEPTH (D5b NHL: a factor class applied = a tested split, per leaf, net after costs, held out, per arm; Muse families reaching a
tree +1) - MODEL: Sonnet
PURPOSE: NHL has the deepest clean priced history in the repo: 2025-26 moneyline, 1,296 games (h5_flb/RESULT.md ~line 13). Game-level xG
(MoneyPuck, C-1378..C-1751 in Muse's queue) reaches no tree. Wire it in as a split and score it where there is power.
KNOWN BEFORE YOU START: (a) shot quality is already a tested split (W112.4 shot_quality@side / @total, nominal leads only,
12_EXPLORATORY/nhl_factors_w112/RESULTS.md ~line 7): your feature must be something else (xG share, finishing vs xG, xG trend); cite it.
(b) Muse's xG asset row has files = [] and R-080 covers definitions, not game rows (ASSET_REGISTRY ~lines 1066-1083): find where the game
rows actually live before anything else. (c) MoneyPuck game-by-game is also the bot's own SCRIPT family (data_offload/TRIAGE.md ~line 12),
its install is pending Earl (B-128), and its terms are non-commercial with credit (DATA_SOURCES.toml ~line 129): use it for research
only, credit it, and say so in the PR.

READ FIRST: COMMON_RULES_W152.md (no NHL row from 2026-27: those are the forward data of H-DEPTH-NHL-1, H-DEPTH-PAM-8 and the NHL leaves).
Muse's archive per rule 10 (git trees API at a pinned SHA + contents API per file; never clone; never call archive_intake/fetch.py's
ensure_clone). Then decision_trees/filters/nhl_depth.py (the pattern; read-only: H-DEPTH-NHL-1 is collecting), archive_intake/
closing_lines.py (how a Muse table is pinned and hashed), 12_EXPLORATORY/edge_location/h5_flb/ and 12_EXPLORATORY/nhl_consensus/
(where the 2025-26 NHL prices come from), 12_EXPLORATORY/archive_nba_split/ (151.4: the shape your deliverable should have).

0. Registry truth, NHL and NBA snapshot rows only: nhl_depth.py and nba_depth.py read Muse goalie, lineup and referee snapshots, but
   ASSET_REGISTRY.toml shows those groups with consumers []. Correct only those rows, proved by import path (not this block's count).
1. Coverage at one pinned SHA: which seasons x teams the xG family covers, and whether rows are per game with dates (needed for
   point-in-time). COVERAGE.md under new 12_EXPLORATORY/archive_nhl_xg/.
2. Features, point-in-time: rolling xG share / shot-quality over each team's PRIOR games only (no same-day row); prove it with a test.
   Prefer a feature the NHL engine does not already carry (read its inputs first; if xG duplicates it, say so and pick the closest
   non-duplicate: e.g. finishing vs xG, or xG trend).
3. Score on 2025-26 NHL moneyline (and puck line / total where priced): a 2-3 leaf split, POOLED first, then per leaf per arm
   (ride / fade / no bet; momentum only if intraday paths exist), time-split held out, game-clustered, power beside every number.
   Exploratory HYPOTHESIS_DOCTRINE row (own id). Backward look-back, not a forward PREREG.
4. Wire it: new decision_trees/filters/nhl_archive_xg.py behind a default-OFF key (built OFF: memory red; the table on the box is Earl's
   B-134 call). ASSET_REGISTRY.toml consumer row (own rows; `scripts/asset_registry.py check` passes).
5. Handoff: coverage, n, pooled and per-leaf results with power, the routing they imply in words, registry before -> after.
END OF BLOCK
```

### W152.4 — THE EARNED LEAF'S TAKER FILLS GET THEIR OWN ROW BEFORE THEY POLLUTE E1-E3 (GG-2064, GG-2061)

```
W152.4 - EXECUTION (E1 / E2 / E3 stay honest after the 12-08 10:50Z flip; the earned leaf's own evidence is reported as itself) - MODEL: Sonnet
PURPOSE: from the flip on, the demo log holds RIDE / NFL / KXNFLSPREAD orders with placement = "earned_leaf_taker": they cross to the far
touch, live 20 s and are expected to fill. Descriptive readers pool them into RIDE NFL cells, so E1's fill rate, E2's P&L per fill and E3's
fills-vs-non-fills would mix a crossing order with resting ones (GG-2064). Fix every reader so taker fills are their own row; fix GG-2061
(join cancel label) in the same pass.

READ FIRST: COMMON_RULES_W152.md. GG-2064 and GG-2061 in 03_DECISIONS/GOVERNANCE_GAP_LOG.md (GG-2064 lists readers (1)-(3) and says its
consumers are not fully traced: trace them first). D14 amendment
12_EXPLORATORY/edge_location/exec_fills/AMENDMENT_2026-12-06_EARNED_LEAF_TAKER.md (H-EXEC-4 drops earned_leaf_taker from Look 3 on;
scripts/look_3_cut.py already does: do not change it). 12_EXPLORATORY/edge_location/exec_fills/B196_W150_3.md.
MERGE IS HELD: join.py, arm_orders_read.py and demo_fill_forward_report.py are in Look 2's frozen closure. You do all the work now and end at
"PR green, READY FOR WINDOW MERGE AFTER LOOK 2"; the window merges it after #755 and 152.1. H-EXEC-4's frozen scorers
(exec_fills.py, look_1_run.py, exec_fills_export.py) are NOT edited: their exclusion is D14's, already in look_3_cut.

1. Trace (GG-072): grep every reader of the demo arm-order log, the fill join and the forward report (src/, scripts/, 12_EXPLORATORY/,
   dashboards, distance_to_optimum.py, d6_read, fill_join_read). List each with how it keys cells, in the PR. Nothing is fixed before the
   list is complete.
2. Fix: every descriptive reader keys or filters on placement, so earned_leaf_taker rows are reported as their own row ("NFL spread
   earned-leaf taker") and never pooled into a RIDE cell's fill rate, P&L or adverse-selection numbers. distance_to_optimum's E1-E3 print
   that row separately.
3. GG-2061: the join's cancel label, per its gap entry. Write the test it names.
4. Tests on a fixture with mixed placements: pooled tables unchanged for non-taker rows (byte-identical), the taker row appears on its own,
   counts add up. Close GG-2064 and GG-2061 with per-gap evidence in the same PR (D15).
5. Handoff: the reader list, before -> after on the fixture, "READY FOR WINDOW MERGE AFTER LOOK 2". Not verified: the first live taker
   rows (the window reads them after the flip).
END OF BLOCK
```

---

## Needs your decision
> **SW-11 (12-07 ~17:50 PT), new:**
> **DONE 2026-12-07 17:37 PT (operator: "Go ahead and switch them off"):** SW-10's two leftover scheduled tasks are disabled. Was: switch off two of SW-10's scheduled tasks: "H-EXEC-4 Look 2 (12-08)" (11:00Z) and "After Look 2: retire markout, lift NFL withholding" (11:40Z). My copies run first (10:10Z, 10:50Z) and ownership is logged in DECISION_LOG, so theirs should stand down; switching them off removes the risk.
> **Muse:** the 12-07 message was applied 05:00Z (16 jobs, 83 runs/week, STATUS 1.32 MB -> 0.33 MB). **Reply to send now** (in chat and below): IG unfollow watch stays off this week (your call: say the word to turn it on); feed-pulse jobs: does it cost usage; claim order C-5889 then the 61 cut-off chunks; usage % in HEARTBEAT.
> **Unit of testing (B-198), right after Look 2:** coarser leaves / pooled or sequential / fill-based tests vs one earned leaf a year. 152.2 tells us, on a season the leaf never saw, whether its rule replicates; that is the concrete case for the decision.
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

