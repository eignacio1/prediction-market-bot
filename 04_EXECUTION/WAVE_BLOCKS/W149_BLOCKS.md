## ▶ NOW — WAVE 149 · SW-10 · five Sonnet blocks, 149.1-149.5 (operator 12-06 13:11 PT: "148 is finished ... give me 5 for the next wave")

**State at draft (12-06 13:25 PT, origin/main 7314e0f):** Wave 148 merged 148.1 (#739 earned-leaf taker, OFF), 148.2 (#742 memory
peaks cut at the cause: NHL staked 133 -> 31 MB, passyds 109 -> 56, NBA live v1 164 -> 107, v2 173 -> 132 on fixtures), 148.3 (#738 D1 NFL
{personnel, team} -> {matchup, personnel, team, weather}; H-DEPTH-NFL-V3-1 pre-registered, splits OFF), 148.5 (#741 B1H map fixed, T5 dry
run 56-59 calls / Sunday, EXP-NFLINPLAY-003 decided by Earl 12-06). **Not landed:** 148.4 (#740, waits for a 04Z box run; the window
finishes it), and three Wave 147 blocks stranded as conflicting drafts since 12-05 14:10 PT: 147.1 (#735 props layers 3-5), 147.4 (#733
props size_for), 147.5 (#737 gap burn, 177 -> 170 on its branch). OPEN gaps on main: 182. Box HEAD 9189fe65 (148.2 not yet deployed).
`map_arm_contamination_read` (12-05 22:32Z): legacy rows whose logged arm differs from the frozen artifact - NFL router_v2 17,483 of
34,582, NBA router_v2 11,705 of 101,887, NBA nba_depth 7,431, NHL nhl_v2 2,152, NHL nhl_depth 1,598, challenger_w141 442 / 151 / 156.

**Purpose and measure per block:** 149.1 DEPTH D6 (NBA props per-layer counts; lands 147.1 + 147.4) · 149.2 EXECUTION (E1 on the earned
leaf from 12-08: the D3 lift scoped by switch, GG-2063) · 149.3 PROOF (P1: why ~95k NBA challenger rows match no leaf;
descriptive readers on the map's own arm) · 149.4 BREADTH (B1H +4: NFL ARITH on API-Sports, EXP-NFLINPLAY-003, built OFF) · 149.5 PLUMBING (OPEN gaps 182 -> under 130; lands
147.5; the wave's one plumbing block).

**Pushback (window):** two of five blocks land work already built (149.1, 149.5's first step). That is the cost of three terminals that
stopped without closing; the window now checks every block's PR at each wave close instead of trusting "finished" (W91). No connector
block this wave beyond 149.1 (it is the rule-25 connector: props assets in the tree, uncredited). **Pushback (PROOF, for Earl):** W148.3 put NFL v3's weather / matchup splits at a judged n of 387-1,718 games per leaf; the earliest
leaf is judged at the end of the 2030 season. Per-leaf held-out tests at one sport's volume cannot decide in our lifetime of this
project; the step-back after Look 2 should take pooled / sequential designs (router v2 already pools) as its first question. Not a block
here. **Window owns, not a block:** landing #740 (148.4 stress read) before the 12-08 flip; the B-149 memory measure after 148.2 deploys
(mem_sample_read on two evenings); GG-2061 (join.py cancel label) right after 12-08 10:00Z.
**Surface:** 0 new crons or services;
149.2 and 149.4 add switch lines that ship OFF. **Dependencies:** none between blocks. 149.1 touches `props_arm_orders.py`, never `arm_orders.py`
(149.2's). 149.4 and 149.5 both touch `GOVERNANCE_GAP_LOG.md` (149.4 appends, 149.5 edits status lines).

**File ownership:**
- **149.1:** the branches of #735 and #733 (`coverage.py`, `d6_read.py`, `props_arm_orders.py` size_for logging, their tests and docs).
- **149.2:** `decision_trees/arm_orders.py` (the `is_nfl_per_leaf` return only), `decision_trees/earned_leaf_taker.py` (read),
  `deploy/demo_fill.env` (one commented line), new `12_EXPLORATORY/earned_leaf/FLIP_W149_2.md`. **Not** anything in Look 2's closure.
- **149.3:** `scripts/candidate_arms_read.py`, `evidence/weekly.py`, `web_dashboard.py` (descriptive readers), a new read-only box task,
  new `12_EXPLORATORY/candidate_arm_fix/CAUSES_W149_3.md`. **Not** `leaf_map_v2_forward.py`, `leaf_map_forward.py`, `leaf_key_fav.py`,
  any PREREG, `LOOKS.json`, frozen artifact, `router.py`, `shadow_route.py`, `props_arm_orders.py`.
- **149.4:** `scripts/run_nfl_inplay_shadow.py`, `nfl_apisports.py`, the ARITH pricer's input adapter, `deploy/cron.nfl_inplay` (commented
  lines only), new `12_EXPLORATORY/nfl_inplay_arith_apisports/`. **Not** the EXP-NFLINPLAY-001 / -003 PREREGs.
- **149.5:** the branch of #737; status lines of existing gaps in `GOVERNANCE_GAP_LOG.md`, `GG_BURNDOWN.md`, the gap index.
- **Shared, own line each, rebase:** `scripts/box_tasks.py`, `HYPOTHESIS_DOCTRINE.md`, `GOVERNANCE_GAP_LOG.md` (`gg_id_uniqueness_check`
  on every append), `deploy/demo_fill.env`.

**Wave 149 common rules:** the Wave 146 rules hold (`COMMON_RULES_W146.md`). Pre-registration before any scored row. Kelly 0. Never
"no edge". D1. Switch lines ship OFF. **Nothing changes what H-EXEC-4 Look 2 reads before 12-08 10:00Z** (exec_fills.py, look_1_run.py,
exec_fills_export.py, fill_join.py, join.py, c5_execution/demo_fill_policy.py, scripts/arm_orders_read.py, quant/inference.py, _fence.py,
demo_fill_forward_report.py, demo_fill_markout_collector.py, and their imports: check with `python3 -c` before you merge). **No order-writing path changes behaviour
before Look 2** (arm_orders.act, run_nhl_shadow_staked, props_arm_orders): switch OFF = byte-identical, fixture-proved. No peeking at frozen
forward tests: 149.3 fixes how scorers read rows and reports counts, never a score. Every new read streams, peak <= 60 MB measured; box
reads run outside 16Z-04Z. **Push your branch and open the PR within your first 30 minutes and after every step. You are not done until
your PR is merged and your handoff is on origin/main (W146.4); a draft PR at session end is a stranded block.**

### W149.1 — LAND THE STRANDED PROPS D6 WORK: 147.1 (#735) AND 147.4 (#733)

```
W149.1 - DEPTH D6 NBA, RULE-25 CONNECTOR - TWO WAVE-147 BLOCKS BUILT AND STOPPED AS CONFLICTING DRAFTS (12-05 14:10 PT): #735 (W147.1,
props layers 3-5: coverage.d6_layers reads leaf_maps/nba_props_v2.json, d6_read layer 3 from router_candidates.nba_props.prop_split_kept,
skip reasons counted; fixture props layer-4 cells 0 -> 6, layer 5 stays 0) AND #733 (W147.4, prop order rows carry the arm_sizing.size_for
record; placed stake unchanged, $1 flat demo, Kelly 0). LAND BOTH - MODEL: Sonnet
PURPOSE: DEPTH (D6 NBA per-layer counts; props credited). Box d6_read 12-05 07:46Z NBA per_layer [13,12,12,9,5,9,5], wired 5 / 28.

0. Session start per CLAUDE.md. Read both PR bodies and diffs, the W147 blocks for 147.1 / 147.4 in ACTIVE_QUEUE (now IN FLIGHT), W147.2's
   handoff (map_arm: props_arm_orders stays on the post-split arm, GG-072 consumer list).
1. #735 first: rebase on origin/main, resolve (nav files: take main's), rerun its tests, mark ready, merge on green. Then #733 the same
   way. With PROPS_SIZE_FOR_CUTS unset, every order's event, reason, side, ticker, price_yes and stake_usd are identical on a fixture
   replay; only the added size_for / size_for_would_cut / size_for_cut_applied / size_for_error fields differ. Props orders are book
   PROPS_ARM_ORDERS (logs/props_arm_orders/orders.jsonl), outside H-EXEC-4 (PREREG s1). #733 brings arm_sizing / row_sizing into the
   live props process: measure its peak RSS before / after on a fixture (the box is memory-red).
2. 147.1 item 3 (pam_player_x_opp logged field) stays undone: register it as a backlog line, not here.
3. deploy_truth_read, then d6_read (outside 16Z-04Z). Report NBA per-layer counts before / after and props_cells with each cell's layers;
   say which layer each of the 12 prop cells stops at and why (evidence vs plumbing).
4. Close both W147 claim rows. Handoff: per-layer counts, what you did NOT verify.
END OF BLOCK W149.1
```

### W149.2 — THE 12-08 FLIP, MADE A SWITCH: D3 SCOPED SO ONLY THE EARNED LEAF TRADES (GG-2063)

```
W149.2 - EXECUTION E1 - 148.1 BUILT THE EARNED-LEAF TAKER (PM_EARNED_LEAF_TAKER, OFF; REFUSES BEFORE 2026-12-08T10:00Z), BUT THE NFL
PER-LEAF WITHHOLDING (arm_orders.act ~259, is_nfl_per_leaf, NFL_PER_LEAF_REASON ~205, W117.1 A3) HAS NO SWITCH AND RETURNS FIRST, SO ON
ALONE PLACES NOTHING (GG-2063). THE WINDOW'S SCHEDULED 12-08 11:40Z RUN MUST NOT HAND-EDIT CODE - MODEL: Sonnet
PURPOSE: EXECUTION (E1/E2 on the earned leaf from 12-08). D12: "put the demo orders on the leaf".

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read SW-10 D3 and D12, GG-2063, the W148.1 handoff and TAKER_W148_1.md,
   arm_orders.py (~200-215, ~250-262), earned_leaf_taker.py, the accepted qualification PREREG (12_EXPLORATORY/earned_leaf/, PREREG:47
   option 2: "this leaf only" vs "all NFL per-leaf leaves"), the Needs-your-decision line on D3 scope.
1. Switch PM_NFL_PER_LEAF_SCOPE: unset / "withhold_all" = today, byte-identical; "earned_leaf" = the withholding returns False only
   when earned_leaf_taker.applies(row, router, arm) AND the taker switch is ON (GG-2063's fix; a test proves earned_leaf + taker OFF still
   returns NFL_PER_LEAF_REASON, so the leaf never gets a resting order, placement A); "lift_all" = the operator's 12-03 D3 as written,
   with the earned leaf still taker-only. Before the cutoff any value behaves exactly as withhold_all (same reason string; a refusal field
   only). A commented line in deploy/demo_fill.env.
2. Replay proof: one NFL slate of arm-order rows through act() with (unset), (earned_leaf + taker ON after the cutoff), (lift_all): counts
   placed / skipped by reason per setting; the earned leaf's orders carry placement="earned_leaf_taker" and are dropped by ab_read.
3. FLIP_W149_2.md: the order for the window's 12-08 run: Look 2 read -> deploy (ships 148.2 and Wave 149 together) -> deploy_truth_read
   -> the scope and taker switches IN THE SAME STEP -> a first-order readback box task; the rollback line. Env lines written for both of
   Earl's answers (leaf only -> earned_leaf; all -> lift_all), each with the taker ON; with no answer, D3 as decided 12-03 stands and the
   doc says which line that is. With counts from the replay, how many orders per setting enter H-EXEC-4's population (book ARM_ORDERS)
   from Look 3 (12-15); whether taker orders are excluded from H-EXEC-4 is a pre-registration question for Earl (a Needs-your-decision
   line). Nothing in join.py / exec_fills changes here (GG-2061, cancel_60s label, after 12-08). Nothing switched here.
4. Look 2 import check (arm_orders.py is outside the readers' closure; prove it again). Tests; merge on green; deploy_truth_read. Handoff:
   the switch, the replay table, what you did NOT verify (no live order placed).
END OF BLOCK W149.2
```

### W149.3 — CHALLENGER ROWS: WHY 95,000 NBA ROWS MATCH NO LEAF, AND THE DESCRIPTIVE READERS ON THE MAP'S OWN ARM (GG-2057)

```
W149.3 - PROOF - BOX map_arm_contamination_read 12-05 22:32Z (04_EXECUTION/BOX_TASKS/results/20261205T223256Z_map_arm_contamination_read.md):
leaf_not_in_artifact NBA router_v2 38,294 / 101,995 AND nba_depth 56,801 / 101,995 ROWS; legacy rows whose logged arm != the artifact:
NFL router_v2 17,483 / 34,582, NBA router_v2 11,705, nba_depth 7,431 (UPPER BOUND: its own arm is the depth override), NHL nhl_v2 2,152,
nhl_depth 1,598. THE FROZEN SCORERS ARE ALREADY SAFE: leaf_map_v2_forward.py ~122-139 SCORES EVERY ROW ON THE FROZEN ARTIFACT'S ARM BY
LEAF ID (GG-2057: "LEAF-MAP-V2-FWD is not affected"); leaf_map_forward.py ~90-143 AND leaf_key_fav.py ~61-66 NEVER READ A LOGGED ARM.
THE DESCRIPTIVE READERS DO - MODEL: Sonnet
PURPOSE: PROOF (P1: rows a forward test can actually use). Counts only; no score is read.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read GG-2057, the W147.2 handoff, candidate_arm.py (own_arm, is_legacy),
   map_arm_contamination_read.py, leaf_map_v2_forward.py ~122-139, candidate_arms_read.py, evidence/weekly.py, web_dashboard.py.
1. Do not edit leaf_map_v2_forward.py, leaf_map_forward.py or leaf_key_fav.py. Apply own_arm / is_legacy only to the descriptive readers
   (weekly.py, candidate_arms_read.py, web_dashboard.py). For nba_depth and nba_props a legacy row's own arm is unknown (the override was
   not logged separately): exclude and count it, never rescore it from the router_v2 artifact.
2. The real deliverable: why 38k NBA router_v2 and 57k nba_depth rows have a leaf id the artifact does not hold. Key format, epoch,
   a leaf the map dropped, or unmapped by design? Count by cause, from code and a box read. If it is a key mismatch in a frozen scorer's
   row population, write it up as a Needs-your-decision line for Earl (which rows the scorer reads is a pre-registration matter); fix only
   descriptive readers here.
3. New read-only box task (outside 16Z-04Z) for the cause counts. It imports no scoring function (score_test, due, cluster_bootstrap) and
   writes no LOOKS.json; a test asserts its output has no mean / lo90 / p / CI keys.
4. Tests; merge on green; deploy_truth_read. Handoff: cause table, readers fixed, the operator line if any, what you did NOT verify.
END OF BLOCK W149.3
```

### W149.4 — NFL FULL-GAME IN-PLAY (ARITH) ON API-SPORTS: BUILD EXP-NFLINPLAY-003, OFF

```
W149.4 - BREADTH B1H - OPERATOR 12-06 ("proceed with the recommendation"): ARITH ON API-SPORTS DECIDED YES AS EXP-NFLINPLAY-003 (PREREG +
sha256 COMMITTED, e2c8b12; 6-MIN CADENCE, A NEW ADDENDUM, NOT THE REGISTERED 2-MIN TEST). THE 4 T4NFL-ARITH CELLS WRITE NOTHING WHILE ESPN
403s THE BOX (GG-2037). T5 ON THE SAME SOURCE: DRY RUN 56-59 CALLS ON 11-29's 10 GAMES, MAX 30 / UTC DAY, 58 MB RSS ON THE MAC
(W148.5). BUILD THE RUNNER CHANGE BEHIND A SWITCH, OFF - MODEL: Sonnet
PURPOSE: BREADTH (B1H +4 NFL ARITH cells once the window flips). First rows 12-08 to 12-13 per W148.5.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read EXP-NFLINPLAY-001, -002, -003 PREREGs, the W140.1 / W142.6 / W148.5
   handoffs, run_nfl_inplay_shadow.py (~15, ~55, ~512 bands), nfl_apisports.py (~45 timer), the ARITH pricer, budget.json,
   DATA_SOURCES.toml ~78-87, RUNTIME_REGISTRY ~1653-1665.
1. Build to -003 exactly (05_RESEARCH_EXPERIMENTS/, sha 91bb8293...): the pricer called with possession="", yards_to_endzone=None,
   down=0; rows tagged source=apisports, mode=arith_no_drive; no price while PM_NFL_INPLAY_TIMER is undeclared; halftime and OT write no
   row and are counted; Q4 rows tagged by quarter, reported apart and never counted as independent of T5 (-003 says "Q1-Q4" under What
   is tested and "Q1-Q3" under Build: flag it for the window, build Q1-Q3 + tagged Q4). -003 has no feed-lag gate: do not invent one.
   poll_due (nfl_apisports.py ~161-181) becomes 6 minutes across [kickoff, kickoff + 4.25 h] under the switch only; OFF keeps today's.
2. Switch PM_NFL_INPLAY_ARITH_SOURCE (OFF) on the existing runner; T5 and ARITH share one call budget, hard stop 90 of 100 / day: show
   the arithmetic for a 13-game Sunday with both on. With the switch OFF the runner's output is byte-identical (fixture proof).
3. Dry run on a synthetic API-Sports-shaped scoreboard built from nflverse play-by-play for 11-29 (W148.5's harness): rows per ARITH
   cell, calls (re-run nfl_t5_dryrun.py budget and match -003's 60 / 56, or log the deviation), peak RSS. Draft the commented env / cron
   lines and the promote line. -003 calls the switch-on "install-class, like 002 stage 2": if that is a crontab change it is an
   `_install` task with Earl's yes by name; if env only, a window flip. Say which.
4. Look 2 import check. Tests; merge on green; deploy_truth_read. Handoff: rows / calls / RSS, the flip lines, what you did NOT verify
   (no live capture; the timer unit).
END OF BLOCK W149.4
```

### W149.5 — GAP BURN, DIRECTED: LAND 147.5, THEN 182 → UNDER 130

```
W149.5 - PLUMBING - OPEN gaps on main 182 (grep -cE "^\*\*Status:\*\* OPEN\b" 03_DECISIONS/GOVERNANCE_GAP_LOG.md, 12-06 13:20 PT). W147.5's
batch 1 (#737, 7 closed with evidence, GG-2050 one-line probe fix + test) stopped as a conflicting draft. Waves 147-148 opened ~12 new
gaps. OPERATOR: under 100 EVENTUALLY - MODEL: Sonnet
PURPOSE: PLUMBING (OPEN gaps 182 -> toward 130; report the live count, it is a target, not a promise). The wave's one
plumbing block.

0. Session start per CLAUDE.md. Read GG_BURN_PLAN_2026-12-05.md (6 buckets), the /gap-agent skill's evidence classes, #737's diff.
1. Land #737 first: rebase, resolve (gap index: regenerate; nav files: take main's), merge on green.
2. Then by bucket, largest first, with evidence per gap (a merged PR / commit / box result that resolves it, or a superseding gap):
   resolved-by-later-work, duplicates (merge into one, cross-reference), stale (the condition no longer exists: show the check). Large ->
   stays OPEN with a backlog id (gap-agent class L); MLB-offseason -> WATCH with the 2027 re-check date if the condition only exists in
   season; Bucket 5 (class O: pre-registration, Kelly, G6, operator calls) -> one line each for Earl, never closed here. No new status
   token. Never close a gap by rewording it. Never touch a gap a live Wave 149 block owns (GG-2057, GG-2059..2063, GG-2037), any gap whose
   fix lives in a file a 149 block owns (class W), or one in Look 2's closure before 12-08 10:00Z (GG-2060, GG-2061, demo_fill_policy).
3. Push every 10 closures (one commit each batch, gg_id_uniqueness_check + index regenerated). If a gap needs code, a one-line fix with a
   test is fine; anything larger gets a backlog id and stays OPEN.
4. Handoff: count before / after from the live grep, closures by bucket, any gap you reopened, what you did NOT verify.
END OF BLOCK W149.5
```
