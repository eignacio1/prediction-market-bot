## ▶ NOW — WAVE 148 · SW-10 · five Sonnet blocks, 148.1-148.5 (operator 12-05 14:14 PT: "set up the next wave. 5 again")

**State at draft (12-05 14:20 PT, origin/main 6e4e39e):** Wave 147 is in flight: 147.2 (map_arm, #736) and 147.3 (archive CLV +
THRU, #734) merged; 147.1 (#735), 147.4 (#733), 147.5 (#737) open. W146.6 addendum closed (worktrees 158 -> 109). Saturday memory gate
NOT green (12-05: under 250 MB at 06Z and 17Z-21Z, low 102 MB at 18:23Z); nothing switched. Earned leaf archive CLV (147.3, descriptive,
36 games): **-0.53c at the ask, +0.01c at the mid** - the price does not drift toward the position before kickoff; the +7.5c is settlement.
D6 box 12-05 07:46Z: NBA 5/28, NFL 2/32, NHL 7/21. B1H 63 / 129: the 4 NFL T4NFL-ARITH cells write no rows (FLOW are identity copies)
in NFL season (ESPN 403s the box, GG-2037); the API-Sports path built in
W142.6 feeds only the 4 T5 cells, and those are not switched on.

**Purpose and measure per block:** 148.1 EXECUTION (E1 on the earned leaf, from 12-08) · 148.2 PLUMBING (evening MemAvailable minima;
the wave's one plumbing block) · 148.3 DEPTH (D1 NFL, D5(b) NFL; the wave's rule-25 connector) · 148.4 PROOF (P3: what the earned
leaf's +7.5c rests on, descriptive) · 148.5 BREADTH (B1H: NFL in-play T5 +4 ready to flip; T4NFL causes; 3 unmapped families).

**Pushback (window):** a fifth block could have been another gap burn; 147.5 is still running, and two burners on one log collide.
B-195 (148.1) is built now so the 12-08 trigger can flip it; it is the order path for your D12 approval and goes nowhere before Look 2.
**Surface:** 0 new crons or services. 148.1 and 148.3 add switch lines that ship OFF; 148.5 adds no component (the in-play runner is
installed; its source and timer lines stay commented). **Dependencies:** none between blocks. 148.3 rebases on #735 (147.1) if it touches
`coverage.py` or `d6_read.py`; 148.5 and 148.3 both touch `scripts/distance_to_optimum.py` (own lines, rebase).

**File ownership:**
- **148.1:** new `decision_trees/earned_leaf_taker.py`; `decision_trees/arm_orders.py` (one guarded call in `act`, nothing else);
  `c5_execution/placement/ab_read.py` (the exclusion only; outside Look 2's import closure);
  `deploy/demo_fill.env` (one commented line); new `12_EXPLORATORY/earned_leaf/TAKER_W148_1.md`. **Not** `quant/earned_leaf.py`, its PREREGs,
  `placement_branch.py`, the rest of `c5_execution/placement/` (join.py is in Look 2's closure), `arm_sizing.py`, `risk.py`.
- **148.2:** the three named runners' read paths (`nba_engine/live_v2` and what it loads, the NHL staked runner, the pass-yards
  snapshot script); `deploy/cron.passyds_prekickoff`, `RUNTIME_REGISTRY.toml` and an `_install` task only if its minute moves. **Not** `demo_cancel_sweeper` or anything
  in the Look 2 list below.
- **148.3:** `nfl_engine/` v3 meta export, `scripts/distance_to_optimum_d1_manifest.json`, new `12_EXPLORATORY/nfl_v3_splits/`, new PREREG,
  `decision_trees/logging_switches.py` (WAVE148_KEYS) and its pin test. **Not** `board_v3.py` pricing, `nfl_v3_challenger.py` row fields.
- **148.4:** new `scripts/earned_leaf_stress_read.py`, new `12_EXPLORATORY/earned_leaf/STRESS_W148_4.md`. Read-only. **Not**
  `quant/earned_leaf.py`, `quant/closing_line.py`, any PREREG, `LOOKS.json`.
- **148.5:** `scripts/run_nfl_inplay_shadow.py`, `nfl_apisports.py`, `deploy/cron.nfl_inplay` (commented lines only), new
  `12_EXPLORATORY/nfl_inplay_t5/`, `scripts/distance_to_optimum.py` (B1H map only), `pregame_shadow/silent_arms.py` (map entries only,
  after #737). **Not** the EXP-NFLINPLAY-001 PREREG or the ARITH pricer.
- **Shared, own line each, rebase:** `scripts/box_tasks.py`, `HYPOTHESIS_DOCTRINE.md` (own rows), `GOVERNANCE_GAP_LOG.md` (append only;
  147.5 edits status lines; `gg_id_uniqueness_check` on every append), `deploy/demo_fill.env`.

**Wave 148 common rules:** the Wave 146 rules hold (`COMMON_RULES_W146.md`). Pre-registration before any scored row. Kelly 0. Never
"no edge". D1 (a site that blocks the box is replaced, never routed around). Switch lines ship OFF. **Nothing changes what H-EXEC-4 Look 2
reads before 12-08 10:00Z** (exec_fills.py, look_1_run.py, exec_fills_export.py, fill_join.py, scripts/arm_orders_read.py,
quant/inference.py, _fence.py, demo_fill_forward_report.py, demo_fill_markout_collector.py, and anything they import: check with
`python3 -c` on each before you merge). No peeking at frozen forward tests (LEAF-MAP-FWD, LEAF-MAP-V2-FWD, LEAF-KEY-FAV-FWD, H-EXEC-4,
the earned-leaf watch): descriptive reads say so in their first line. Every new read streams, peak <= 60 MB measured. The box is
memory-red in the evening: no block switches anything on. **Push your branch and open the PR within your first 30 minutes and after
every step.** Your handoff can't be written until your commits are on origin/main (W146.4).

### W148.1 — THE EARNED LEAF'S DEMO ORDERS: A TAKER VARIANT, BUILT OFF (B-195, SW-10 D12)

```
W148.1 - EXECUTION E1 - SW-10 D12 (OPERATOR 12-05 10:07 PT: "also yes put the demo orders on the leaf"): THE ONLY EARNED LEAF,
L|NFL|NFL_SPREAD|T3|4|down (RIDE +0.0750 [+0.0448, +0.1041], 39 GAMES, A TAKER PAPER NUMBER), GETS DEMO ORDERS THAT CROSS TO THE FAR
TOUCH AT ORDER TIME. BUILT BEHIND A SWITCH, OFF; THE WINDOW TURNS IT ON WITH D3'S LIFT AFTER H-EXEC-4 LOOK 2 (12-08 10:00Z) - MODEL: Sonnet
PURPOSE: EXECUTION (E1/E2 on the earned leaf). Resting orders are adversely selected (93% never fill); the leaf's number is a taker number,
so its orders must be taker orders or the forward test measures the wrong thing.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read SW-10 D12 and D3 in DECISION_LOG, the accepted
   12_EXPLORATORY/earned_leaf/PREREG_QUALIFICATION_DRAFT_W146_1.md (placement B), quant/earned_leaf.py (leaf id, capacity), arm_orders.py
   (act ~221, is_nfl_per_leaf ~207, the W144.3 A/B hook ~311), placement_branch.py (~32-35, ~100: the A/B population rule), the W147.3
   handoff (archive CLV: -0.53c at the ask, +0.01c at the mid, 36 games).
1. New earned_leaf_taker.py: given an arm-order row on the earned leaf only, price = the side's best ask at order time (the far touch);
   size = arm_orders.size_for exactly as today (PREREG:21 "No new size"; no cap invented); lifetime = placement_v2.LIFETIME_S (20 s, the
   derived crossed-order lifetime), stated in TAKER_W148_1.md as a build parameter the PREREG is silent on, flagged for Earl in the
   handoff. Every other row: untouched. Switch PM_EARNED_LEAF_TAKER (OFF), an ORDER switch: never in LOGGING_KEYS (test_w142_2 ~308);
   a commented line in deploy/demo_fill.env.
2. One guarded call in arm_orders.act, placed AFTER the is_nfl_per_leaf withholding return (~259), so D3 still governs it. In code the
   taker refuses before 2026-12-08T10:00Z even when switched ON (the D11 retire-task pattern).
3. Exclusion. ab_read.look_3_cut (~119-139) drops orders only by T_switch or ab_arm and returns everything early when T_switch is None
   (~125), so a tag alone would put taker orders into H-EXEC-4 Look 3+ and read_ab's RIDE invariance. Add
   c5_execution/placement/ab_read.py to your files (outside Look 2's import closure; nothing else in placement/): drop
   placement == "earned_leaf_taker" BEFORE the early return, and in read_ab. Test: taker orders dropped with T_switch None and set; every
   other order's output byte-identical.
4. Each order row carries closing_line's key names (closing_line.py ~119-141): market_ticker, ts_utc, mid, yes_bid, yes_ask,
   start_time_utc, plus the far touch paid. closing_line scores the row's ask, not the fill: say what CLV-at-fill needs (the fill price
   joined in) and build the join only if it is small; else a GG.
5. With the switch OFF: every order field byte-identical on a replay of a day of arm-order rows (fixture proof). Taker orders still pass
   book_caps / cap_reason / cash_skip_reason: report skip counts by reason (GG-1935). join.py ~247 hard-codes cancel_rule "cancel_60s"
   for every arm order (taker orders would be mislabelled): join.py is in Look 2's closure, so register a GG, do not fix it.
6. Look 2 import check (common rules). Tests; merge on green; deploy_truth_read. Handoff: the switch line, the exclusion proof, the
   replay proof, what you did NOT verify (no live order is placed here).
END OF BLOCK W148.1
```

### W148.2 — PLUMBING: THE EVENING MEMORY STACK (B-149)

```
W148.2 - PLUMBING - BOX mem_sample_read 12-05 21:32Z (04_EXECUTION/BOX_TASKS/results/20261205T213216Z_mem_sample_read.md): HOURLY
MemAvailable MINIMA UNDER THE 250 MB FLOOR AT 17Z 172, 18Z 102, 19Z 148, 20Z 186, 21Z 220. TOP PROCESSES IN THE DIPS:
nba_engine.live_v2 187-209 MB (cron.conf:663, EVERY 10 MIN 16-23Z, 0-4Z), run_nhl_shadow_staked 174-290 MB (cron.conf:521-525),
passyds_prekickoff_snapshot.py 160 MB, demo_cancel_sweeper 107-142 MB. THE EVENING NBA/NHL STACK KEEPS EVERY SPLIT KEY OFF - MODEL: Sonnet
PURPOSE: PLUMBING (B-149, the wave's one plumbing block). Measure: hourly minima 16Z-23Z >= 250 MB with 0 OOM kills on the first two
slate evenings after deploy (mem_sample_read + box_memory_read).

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read B-149's history (ROLLING_BACKLOG.json), the W138.5 / W139.3 / W144.5
   handoffs (what was already cut), the mem_sample_read above, cron.conf 521-525 and 658-672.
1. Per process, the cause of its peak, measured (tracemalloc or RSS at checkpoints on a box-sized fixture): whole-file loads, a frame
   built from a full ledger, a library imported at module scope. Number per process, before.
2. Fix the cause in nba_engine.live_v2 (and what it loads), run_nhl_shadow_staked, passyds_prekickoff_snapshot: stream, slice by date,
   or load the one column it uses. Outputs byte-identical on a fixture replay for each (the rows are shadow evidence).
   run_nhl_shadow_staked feeds arm_orders.act (make_on_row, ~14) and so WRITES H-EXEC-4's population: before 12-08 10:00Z no cron change
   to any nhl_staked line, and its replay covers the rows passed to on_row as well as the shadow rows; if you cannot prove that, hold its
   merge until after Look 2.
3. Overlap: passyds (deploy/cron.passyds_prekickoff, :02/:22/:42) starts in the same minutes as NBA live / live_v2 (cron.conf:663). If a
   minute moves, it is passyds's (not an order writer). A changed cron line reaches the box only through an allowlisted `<name>_install`
   box task (box_tasks.py pattern) plus a Needs-your-decision line: nothing reaches the crontab without Earl's yes by name. Registry entry
   in the same PR.
4. demo_cancel_sweeper is NOT touched before 12-08 10:00Z (it sets how long orders rest, i.e. Look 2's population). Register its fix
   as a GG with the measured peak; the window files it after Look 2.
5. Look 2 import check. Tests; merge on green; deploy_truth_read. File mem_sample_read for the next two evenings (24h apart) as box tasks;
   the box measure closes after your session. Handoff measure: fixture peaks before / after, box minima pending; what you did NOT verify.
END OF BLOCK W148.2
```

### W148.3 — CONNECTOR: NFL v3'S WEATHER AND MATCHUP, CREDITED AND PRE-REGISTERED AS TREE SPLITS

```
W148.3 - DEPTH D1 / D5(b) NFL, RULE-25 CONNECTOR - NFL ENGINE v3 IS ON (SW-10 D9) AND PRICES EVERY NFL GAME MARKET CONDITIONED ON
FORECAST WEATHER (Open-Meteo) AND MATCHUP CROSSES (MatchupBook), LOGGING p_yes, p_yes_v3_neutral AND p_yes_board_v2 ON EVERY ROW
(nfl_v3_challenger.py header). THE DISTANCE TABLE STILL SAYS D1 nfl_pregame_v1: team, BECAUSE scripts/distance_to_optimum_d1_manifest.json
LISTS ONLY v1 AND THE QB CHALLENGER (~108-119). THE ASSET IS IN THE TREE'S INPUTS, UNCREDITED AND NOT A SPLIT - MODEL: Sonnet
PURPOSE: DEPTH (D1 NFL factor classes; D5(b) NFL: classes applied as a tested split). NFL is the template sport.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read nfl_v3_challenger.py, board_v3.py, matchup_book_v3.py, EXP-NFLD1-001
   (its PREREG and section 8), the D1 manifest, distance_to_optimum.py D1/D2 (~279-335), SEATS/nfl.toml, filters.py (NFL splits that
   exist), D6 / D8 / D10 in DECISION_LOG, the NFL leaf-map PREREGs.
1. Credit: a v3 meta artifact (features and factor classes v3 conditions on, from the code, not a list typed by hand) and a manifest entry
   for it. D1 NFL before / after, from the script.
2. Connector: p_yes_v3_neutral zeroes weather AND matchup together (nfl_v3_challenger.py ~5), so prices give only the combined shift
   (p_yes - p_yes_v3_neutral). Per-class splits come from the input fields on the row: row["weather"] (wind, temp, roof, lead_h) and
   row["matchup"] (the crosses). v3 runs at T1 only (~309): scope the PREREG to T1 leaves, or define a point-in-time carry-forward of the
   latest T1 value with its age for T2-T4. The forward population starts at the PREREG commit; thresholds are NOT set from v3 rows
   already logged (v3 on since D9, 12-04). If a memory gate switches v3 off, the connector has no inputs: say so. Pre-register the
   splits (EXP id, judged n derived from variance, per leaf, net per arm after costs, held out, banded per D10) BEFORE any row. Logged-only
   field on the NFL router row behind a new key in WAVE148_KEYS (OFF; memory-gated); pin test updated. Routing and orders unchanged
   (byte-identical with the key ON and OFF, fixture proof).
3. Report what D5(b) NFL needs to count "applied": the judged n and the earliest date the NFL slate reaches it (PROOF_CALENDAR line).
4. Look 2 import check. If #735 (147.1) has not merged and you need coverage.py or d6_read.py, rebase after it. Tests; merge on green;
   deploy_truth_read; distance_read. Handoff: D1 NFL before / after, the PREREG id, the date, what you did NOT verify.
END OF BLOCK W148.3
```

### W148.4 — WHAT THE EARNED LEAF'S +7.5c RESTS ON (DESCRIPTIVE)

```
W148.4 - PROOF P3 - DESCRIPTIVE ONLY, NO NEW SCORED TEST: THE ONLY EARNED LEAF (L|NFL|NFL_SPREAD|T3|4|down, RIDE +0.0750, 39 GAMES, 116
ROWS) SHOWS NO CLOSING-LINE DRIFT (147.3: -0.53c AT THE ASK, +0.01c AT THE MID, 36 GAMES). SO THE RETURN IS SETTLEMENT: "THE FAVOURITE
FIRMED" PRICES FAVOURITES BELOW THEIR WIN RATE. BEFORE DEMO MONEY RIDES IT (D12) AND BEFORE THE STEP-BACK, SAY HOW CONCENTRATED IT IS - MODEL: Sonnet
PURPOSE: PROOF (P3: the leaf's next look and what it rests on). Not a new verdict: the frozen look stands as read.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read the LEAF-MAP-FWD PREREG and first look, quant/earned_leaf.py,
   the W146.1 and W147.3 handoffs, 12_EXPLORATORY/earned_leaf/, the 29-looks deviation in DECISION_LOG.
1. New scripts/earned_leaf_stress_read.py (box task, streams, <= 60 MB, run outside 16Z-04Z) on the look's own 116 rows / 39 games
   (only rows with start < earned_leaf.LOOK_CUT, 2026-12-05T08:50Z; never a decay-watch row), game-clustered:
   leave-one-week-out and leave-one-team-out (the min and which one), by favourite price bin (80-85, 85-90, 90+), by home / away favourite,
   by size of the move, the top 5 games' share of the total. Each with its game count.
2. Placebos with the same rule (favoured side >= 80c, YES mid fell >= 0.5c) on rows the look did not use: NFL_SPREAD T2 and T4 horizons,
   NFL_GAME_TOTAL and NFL_TEAM_TOTAL T3, NBA and NHL spreads T3. Placebo rows: games with start_time_utc < 2026-12-04T15:05:40Z only
   (LEAF-MAP-V2-FWD's forward start; LEAF-KEY-FAV-FWD starts later, 12-05 16:42Z), excluding any LEAF-MAP-FWD leaf without a recorded
   look in LOOKS.json; or the pre-2026-11-12T00:25Z look-back corpus. A placebo near +7.5c says the mechanism is broad; near 0 says it is
   this leaf. Labelled descriptive, no p-values read as verdicts.
3. The 11-12 to 12-05 favoured-side tally left undone by 146.6 (counts only).
4. Write STRESS_W148_4.md: first line "DESCRIPTIVE - not a test". No PREREG, LOOKS.json or frozen file edited. Tests on fixtures; merge on
   green; run the box task. Handoff: the table, the one sentence you would tell Earl, what you did NOT verify.
END OF BLOCK W148.4
```

### W148.5 — BREADTH: NFL IN-PLAY T5 READY FOR SUNDAY'S FLIP; WHY T4NFL IS SILENT; THREE FAMILIES B1H CANNOT SEE

```
W148.5 - BREADTH B1H - BOX distance_read 12-05 17:13Z: B1H 63 WRITING / 129. NFL IN-PLAY T4NFL-ARITH x4 WRITE NO ROWS IN SEASON (ESPN
SCOREBOARD AND PLAYS 403 THE BOX SINCE 12-04 01:15Z, GG-2037; nfl_inplay LOGS BLIND); T4NFL-FLOW x4 ARE IDENTITY COPIES, NEVER COUNTED
(distance_to_optimum.py ~128, ~257). W142.6 BUILT PM_NFL_INPLAY_SOURCE=apisports (run_nfl_inplay_shadow.py ~55), BUT IT WRITES THE T5
(LAST QUARTER) CELLS ONLY (~15, ~512 bands=(T5_BAND,)), EXP-NFLINPLAY-002, market_type_registry.py ~1118-1124; NO PRICE UNTIL
PM_NFL_INPLAY_TIMER IS SET (nfl_apisports.py ~45). UNMAPPED B1H FAMILIES: NBA_SAME_GAME_COMBO, NFL_PLAYER_PASS_YDS,
MLB_PLAYER_PROP_HITS (~136-139) - MODEL: Sonnet
PURPOSE: BREADTH (B1H). +4 NFL T5 cells writing from the 12-06 / 12-07 slates if the window can flip; honest counts for the rest.

0. Session start per CLAUDE.md. Open a draft PR in 30 minutes. Read GG-2037, the W140.1 / W142.6 handoffs, RUNTIME_REGISTRY ~1653-1665,
   run_nfl_inplay_shadow.py, nfl_apisports.py, EXP-NFLINPLAY-001 and -002 PREREGs, DATA_SOURCES.toml ~78-87, budget.json,
   silent_arms.py, distance_to_optimum.py B1H (~125-140, ~253-257). Rebase on #737 (147.5) before touching silent_arms.py.
1. Per cell, the count and cause: ARITH x4 (BLIND scoreboard + ESPN summary / plays 403); FLOW x4 (identity copy, not counted); T5 x4
   (source OFF, timer unset). Count, not prose.
2. T5 ready to flip: API-Sports `live=all` cannot be replayed, so build a synthetic API-Sports-shaped scoreboard from nflverse
   play-by-play for last Sunday (11-29; MNF 11-30) and dry-run: rows per T5 cell, calls against budget.json (<= 56 of 100 on a 13-game
   Sunday, hard stop 90), peak RSS of a pass (the box is memory-red 17-21Z). State PM_NFL_INPLAY_TIMER's value and unit from the PREREG
   (its unit stays unverified until a live capture). Draft, commented, exactly the env / cron.nfl_inplay lines and the
   promote_cell_status line the window needs. If a fix is needed for T5 rows to appear, make it, OFF by default.
3. ARITH: build nothing. Write the decision Earl has to make: amend EXP-NFLINPLAY-001 so ARITH runs on the API-Sports scoreboard (a
   pre-registration change), with the call-budget arithmetic for a full-game cadence inside 100 calls / day alongside T5.
4. B1H map: from a box listing (box task, outside 16Z-04Z), each unmapped family's real ledger. The map is exactly
   `{prefix}{MARKET_TYPE}_{band}.jsonl` (~129): NBA combo is one file for all bands and pass yards are daily snapshots, so add a band
   filter / snapshot rule in code, not just map entries. MLB stays "out of season", not silent.
5. Look 2 import check. Tests; merge on green; deploy_truth_read; distance_read. Handoff: per-cell cause, dry-run rows / calls / RSS,
   the flip lines, B1H before / after, what you did NOT verify.
END OF BLOCK W148.5
```
